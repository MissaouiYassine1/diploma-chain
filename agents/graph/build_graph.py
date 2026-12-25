"""Assemblage du graphe LangGraph : contrôleur au centre, attaquant et défenseur en étoile.

    START -> controller -> attacker   -> controller
                        -> defender   -> controller
                        -> END

Deux variantes d'acteurs sont branchées dans ce même graphe :
- ``rules`` : attaquant et défenseur à règles (comportement par défaut) ;
- ``llm``   : attaquant et défenseur pilotés par un LLM (nodes_llm.py), qui agissent sur le
  système avec les mêmes primitives que les règles.

Le contrôleur reste à règles, sauf si AGENTS_USE_LLM=1 (voir nodes_controller.py).
"""

from __future__ import annotations

import os
from typing import Any, Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.attacker.agent import attacker_node
from agents.defender.agent import defender_node
from agents.graph.llm import get_llm
from agents.graph.nodes_controller import controller_node, route_after_controller
from agents.graph.nodes_llm import make_llm_attacker_node, make_llm_defender_node
from agents.graph.state import GraphState

Variant = Literal["rules", "llm"]


def build_agent_graph(actors: Variant = "rules", llm: Any | None = None) -> Any:
    """Compiler le graphe LangGraph avec les acteurs de la variante demandée.

    ``llm`` n'est utilisé que pour la variante ``llm`` ; s'il est absent, un client Ollama est créé.
    """
    if actors not in ("rules", "llm"):
        raise ValueError(f"Variante invalide : {actors}. Utilisez 'rules' ou 'llm'.")

    attacker: Any = attacker_node
    defender: Any = defender_node
    if actors == "llm":
        client = llm or get_llm(temperature=0.0)
        attacker = make_llm_attacker_node(client)
        defender = make_llm_defender_node(client)

    graph = StateGraph(GraphState)
    graph.add_node("controller", controller_node)
    graph.add_node("attacker", attacker)
    graph.add_node("defender", defender)

    graph.add_edge(START, "controller")
    graph.add_conditional_edges(
        "controller",
        route_after_controller,
        {"attacker": "attacker", "defender": "defender", "end": END},
    )
    graph.add_edge("attacker", "controller")
    graph.add_edge("defender", "controller")

    # Le MemorySaver garde l'état entre les passages d'un même thread.
    return graph.compile(checkpointer=MemorySaver())


def build_graph(variant: Variant | None = None) -> Any:
    """Compiler le graphe par défaut, ou décrire une variante.

    Sans argument, renvoie le graphe LangGraph compilé (variante ``rules``).
    Avec ``variant``, renvoie un dictionnaire : la description de la variante et le graphe
    compilé correspondant sous la clé ``graph``.
    """
    if variant is None:
        return build_agent_graph("rules")
    if variant not in ("rules", "llm"):
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")
    if variant == "rules":
        return {
            "variant": "rules",
            "attacker": "rule_based",
            "defender": "rule_based",
            "controller": "rule_based",
            "graph": build_agent_graph("rules"),
        }
    llm = get_llm(temperature=0.0)
    return {
        "variant": "llm",
        "attacker": "llm_driven",
        "defender": "llm_driven",
        "controller": "llm_driven",
        "llm": llm,
        "graph": build_agent_graph("llm", llm=llm),
    }


def get_controller_action(
    variant: Variant,
    alerts: str | None = None,
    scenarios: list | None = None,
    llm: Any | None = None,
) -> dict:
    """Get the next action based on the controller variant."""
    from agents.attacker.llm_agent import demander_scenario
    from agents.defender.llm_agent import choisir_action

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
