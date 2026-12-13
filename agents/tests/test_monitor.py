"""Unit tests for the monitor agent with mocked NodeClient."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock, patch

from agents.monitor.monitor_agent import run, NodeClient
from agents.common.logging_utils import clear_events, read_events


def test_monitor_polling_success():
    """Le moniteur journalise des metrics quand tous les nœuds répondent."""
    with patch.object(NodeClient, "block_number", return_value=12345):
        with patch.object(NodeClient, "peer_count", return_value=5):
            with patch("agents.monitor.monitor_agent.time.sleep"):
                run(interval_seconds=1, max_iterations=3)

    events = read_events()
    assert any("monitor.metrics" in e.get("event_type", "") for e in events)


def test_monitor_logs_events():
    """Le moniteur journalise des événements quel que soit le résultat."""
    # Trois premiers appels échouent, puis ça marche
    call_count = [0]

    def side_effect():
        call_count[0] += 1
        if call_count[0] <= 3:
            return None
        return 5678

    with patch.object(NodeClient, "block_number", side_effect=side_effect):
        with patch.object(NodeClient, "peer_count", return_value=5):
            with patch("agents.monitor.monitor_agent.time.sleep"):
                run(interval_seconds=1, max_iterations=10)

    events = read_events()
    # Vérifier que des événements ont été journalisés (metrics ou alert)
    assert len(events) > 0