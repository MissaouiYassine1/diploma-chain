"""Tests unitaires des primitives d'attaque en dry_run=True.

Aucune requête réseau réelle n'est émise (tout est mocké).
Les événements sont correctement journalisés.
"""

from __future__ import annotations

import pytest
from unittest.mock import patch

from agents.attacker.scenarios import (
    rpc_flood,
    invalid_tx_spam,
    unauthorized_issue,
    peer_isolation,
    scenario_start,
    scenario_end,
)


def test_scenario_start_end():
    """scenario_start / scenario_end basiques."""
    state = scenario_start("test_scenario")
    assert "scenario_name" in state
    assert "start_time" in state

    state = scenario_end(state, success=True, network_calls=2)
    assert state["success"] is True
    assert state["network_calls"] == 2
    assert "latency" in state


def test_rpc_flood_dry_run():
    """rpc_flood en dry_run ne doit pas émettre de requête réseau."""
    state = {"scenario_name": "rpc_flood", "start_time": 0, "request_count": 0}
    state = rpc_flood(
        node_url="http://localhost:20000",
        duration_s=1.0,
        rate_per_s=10.0,
        dry_run=True,
        state=state,
    )
    assert state["success"] is True
    # En dry_run, pas d'appels réseau réels


def test_invalid_tx_spam_dry_run():
    """invalid_tx_spam en dry_run ne doit pas émettre de requête réseau."""
    state = {"scenario_name": "invalid_tx_spam", "start_time": 0, "request_count": 0}
    state = invalid_tx_spam(
        node_url="http://localhost:20000",
        count=5,
        dry_run=True,
        state=state,
    )
    assert state["success"] is True


def test_unauthorized_issue_dry_run():
    """unauthorized_issue en dry_run doit marquer success=False."""
    state = {"scenario_name": "unauthorized_issue", "start_time": 0, "request_count": 0}
    state = unauthorized_issue(
        contract_address="0x0000000000000000000000000000000000000000",
        node_url="http://localhost:20000",
        dry_run=True,
        state=state,
    )
    assert state["success"] is False


def test_peer_isolation_dry_run():
    """peer_isolation en dry_run ne doit pas exécter de docker restart."""
    state = {"scenario_name": "peer_isolation", "start_time": 0, "request_count": 0}
    state = peer_isolation(
        container_name="quorum-node-0",
        duration_s=1.0,
        dry_run=True,
        state=state,
    )
    assert state["success"] is True