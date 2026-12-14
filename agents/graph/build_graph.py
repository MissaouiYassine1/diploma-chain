"""Assemblage du graphe LangGraph : contrôleur au centre, attaquant et défenseur en étoile.

    START -> controller -> attacker   -> controller
                        -> defender   -> controller
                        -> END
"""

from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.attacker.agent import attacker_node
from agents.defender.agent import defender_node
from agents.graph.nodes_controller import controller_node, route_after_controller
from agents.graph.state import GraphState


def build_graph():
    """Compiler le graphe. Le MemorySaver garde l'état entre les passages d'un même thread."""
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
