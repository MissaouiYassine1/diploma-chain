"""Tests de routage pour le LangGraph compilé.

LLM de supervision mocké pour forcer des séquences de routage déterministes
et vérifier que le graphe les respecte, y compris l'arrêt à max_iterations.
"""

from __future__ import annotations

import json
import pytest
from unittest.mock import patch, MagicMock

from agents.graph.build_graph import build_graph
from agents.graph.state import GraphState


def test_graph_max_iterations_stop():
    """Vérifier que le graphe s'arrête quand iteration_count >= max_iterations.

    On mock le nœud supervisor pour forcer next_actor = "attacker"
    à chaque fois, et vérifier que le graphe s'arrête après max_iterations.
    """
    graph = build_graph()

    # On mock le LLM dans le supervisor pour always returns "attacker"
    with patch("agents.graph.nodes_supervisor.get_llm") as mock_get_llm:
        # Mock de la réponse LLM qui force "attacker"
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content='{"next_actor": "attacker"}')
        mock_get_llm.return_value = mock_llm

        # État initial
        initial_state = GraphState(
            messages=[],
            latest_monitor_metrics={},
            attack_history=[],
            defense_history=[],
            next_actor="attacker",
            iteration_count=0,
            max_iterations=3,  # S'arrêter après 3 itérations
            next_actor="supervisor",
        )

        # Exécution du graphe
        result = graph.invoke(initial_state, config={"configurable": {"thread_id": "test"}})

        # Vérifier que le graphe s'est arrêté (next_actor = "end")
        # et que iteration_count >= max_iterations
        assert result["next_actor"] == "end", f"Expected 'end', got '{result['next_actor']}'"
        assert result["iteration_count"] >= 3, f"Expected iteration_count >= 3, got {result['iteration_count']}"