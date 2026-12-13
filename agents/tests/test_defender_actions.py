"""Tests unitaires des primitives de défense en dry_run=True.

Aucune action réseau réelle n'est exécutée.
Les événements sont correctement journalisés.
"""

from __future__ import annotations

import pytest

from agents.defender.actions import (
    enable_rate_limit,
    restart_node,
    confirm_access_control,
    scenario_start,
    scenario_end,
)


def test_scenario_start_end():
    """scenario_start / scenario_end basiques."""
    state = scenario_start()
    assert "start_time" in state

    state = scenario_end(state, action="test_action", success=True, detection_latency_ms=50.0)
    assert state["action"] == "test_action"
    assert state["success"] is True
    assert state["detection_latency_ms"] == 50.0


def test_enable_rate_limit_dry_run():
    """enable_rate_limit en dry_run doit réussir sans exécuter de docker."""
    state = {}
    state = enable_rate_limit(
        node_url="http://localhost:20000",
        dry_run=True,
        state=state,
    )
    assert state["action"] == "rate_limit_enabled"
    assert state["success"] is True


def test_restart_node_dry_run():
    """restart_node en dry_run doit réussir sans exécuter de docker."""
    state = {}
    state = restart_node(
        container_name="quorum-node-0",
        dry_run=True,
        state=state,
    )
    assert state["action"] in ("restart_node_initiated", "restart_node_completed")
    assert state["success"] is True


def test_confirm_access_control():
    """confirm_access_control doit toujours réussir (pas d'action réelle)."""
    state = {}
    state = confirm_access_control(details={"checked": "role-based"})
    assert state["action"] == "access_control_confirmed"
    assert state["success"] is True