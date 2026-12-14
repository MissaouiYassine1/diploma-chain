"""Assemblage du StateGraph LangGraph avec supervisor, attacker et defender.

Ce module compile le graphe d'états et l'expose via une fonction
`build_graph() -> CompiledGraph` utilisable par l'orchestrateur.

Le graphe utilise un MemorySaver (checkpointer) pour permettre la
reprise d'état entre deux invocations successives du scheduler.
"""

from __future__ import annotations

from typing import Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END

from agents.graph.nodes_attacker import attacker_node
from agents.graph.nodes_defender import defender_node
from agents.graph.nodes_supervisor import supervisor_node
from agents.graph.state import GraphState
from agents.graph.llm import get_llm


def build_graph() -> Any:
    """Assembler et compiler le LangGraph StateGraph.

    Structure du graphe :
    - Nœuds : supervisor, attacker, defender
    - Point d'entrée : "supervisor"
    - Arêtes conditionnelles depuis supervisor selon next_actor
    - Arêtes attacker → supervisor et defender → supervisor (retour au routeur)
    - Checkpointer MemorySaver pour persistence d'état

    Returns:
        Un graphe compilé prêt à être invoqué via graph.invoke(state).
    """
    # GraphState doit être défini; on s'assure que les outils LLM sont liés
    graph = StateGraph(GraphState)

    # Ajout des nœuds
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("attacker", attacker_node)
    graph.add_node("defender", defender_node)

    # Arête depuis le nœud supervisor vers les prochains acteurs
    # Le supervisseur définit next_actor, puis le graphe y réagit
    graph.add_conditional_edges(
        "supervisor",
        lambda state: state.next_actor,
        {
            "attacker": "attacker",
            "defender": "defender",
            "end": END,
        },
    )

    # Après l'attaquant, retour au superviseur
    graph.add_edge("attacker", "supervisor")

    # Après le défenseur, retour au superviseur
    graph.add_edge("defender", "supervisor")

    # Point d'entrée
    graph.set_entry_point("supervisor")

    # Checkpointer pour persistence d'état entre deux invocations
    memory = MemorySaver()
    compiled_graph = graph.compile(checkpointer=memory)

    return compiled_graph