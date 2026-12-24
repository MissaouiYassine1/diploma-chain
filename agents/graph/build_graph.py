"""Assemblage du graphe LangGraph : contrôleur au centre, attaquant et défenseur en étoile.

    START -> controller -> attacker   -> controller
                        -> defender   -> controller
                        -> END

Le paramètre optionnel ``variant`` permet aussi de sélectionner la configuration
LLM/règles utilisée par le banc de comparaison (``agents/benchmark/compare_llm.py``).
"""

from __future__ import annotations

import os
from typing import Any, Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.attacker.agent import attacker_node
from agents.attacker.llm_agent import demander_scenario
from agents.defender.agent import defender_node
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import get_llm
from agents.graph.nodes_controller import controller_node, route_after_controller
from agents.graph.state import GraphState

Variant = Literal["rules", "llm"]


def build_graph(variant: Variant | None = None) -> Any:
    """Compiler le graphe LangGraph, ou renvoyer une configuration de variante.

    Sans argument, le comportement historique est conservé : le graphe LangGraph
    compilé est renvoyé. Avec ``variant="rules"`` ou ``"llm"``, un dictionnaire de
    configuration décrit la variante demandée.
    """
    if variant is not None:
        if variant not in ("rules", "llm"):
            raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")
        if variant == "rules":
            return {
                "variant": "rules",
                "attacker": "rule_based",
                "defender": "rule_based",
                "controller": "rule_based",
            }
        llm = get_llm(temperature=0.0)
        return {
            "variant": "llm",
            "attacker": "llm_driven",
            "defender": "llm_driven",
            "controller": "llm_driven",
            "llm": llm,
        }

    # Compiler le graphe. Le MemorySaver garde l'état entre les passages d'un même thread.
    graph = StateGraph(GraphState)
    graph.add_node("controller", controller_node)
    graph.add_node("attacker", attacker_node)
    graph.add_node("defender", defender_node)

    graph.add_edge(START, "controller")
    graph.add_conditional_edges(
        "controller",
        route_after_controller,
        {"attacker": "attacker", "defender": "defender", "end": END},
    )
    graph.add_edge("attacker", "controller")
    graph.add_edge("defender", "controller")

    return graph.compile(checkpointer=MemorySaver())


def get_controller_action(
    variant: Variant,
    alerts: str | None = None,
    scenarios: list | None = None,
    llm: Any | None = None,
) -> dict:
    """Get the next action based on the controller variant."""
    if variant == "rules":
        return {
            "actor": "defender",
            "action": "enable_rate_limit",
        }

    if variant != "llm":
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")
    if alerts is None:
        raise ValueError("Alertes requises pour le variant LLM")
    if scenarios is None:
        raise ValueError("Scénarios requis pour le variant LLM")

    client = llm or get_llm(temperature=0.0)
    action = choisir_action(alerts, client)
    scenario = demander_scenario(client, contexte=alerts)

    return {
        "actor": "defender",
        "action": action,
        "scenario": scenario,
    }


if __name__ == "__main__":
    variant = os.getenv("AGENTS_VARIANT", "rules")
    graph = build_graph(variant=variant)  # type: ignore[arg-type]
    print(f"Graph built with variant: {graph['variant']}")
