"""Agent 1 : l'attaquant. Exécute un scénario par itération, en rotation sur le modèle de menaces."""

from __future__ import annotations

from typing import Any

from agents.attacker import scenarios
from agents.common.config import contract_address, index_of_url, node_container

# Ordre de rotation des scénarios (docs/security-agents.md)
SCENARIO_PLAN = ["rpc_flood", "invalid_tx_spam", "unauthorized_issue", "peer_isolation"]


def run_scenario(name: str, target: str, execute: bool) -> dict[str, Any]:
    """Lancer une primitive d'attaque et renvoyer son état final."""
    dry = not execute
    if name == "rpc_flood":
        return scenarios.rpc_flood(target, duration_s=2.0, rate_per_s=20.0, dry_run=dry)
    if name == "invalid_tx_spam":
        return scenarios.invalid_tx_spam(target, count=5, dry_run=dry)
    if name == "unauthorized_issue":
        return scenarios.unauthorized_issue(contract_address(), target, dry_run=dry)
    if name == "peer_isolation":
        container = node_container(index_of_url(target))
        return scenarios.peer_isolation(container, duration_s=1.0, dry_run=dry)
    raise ValueError(f"scénario inconnu : {name}")


def attack_entry(
    step: int,
    scenario: str | None,
    target: str,
    execute: bool,
    result: dict[str, Any],
    decided_by: str = "rules",
) -> dict[str, Any]:
    """Entrée d'historique d'attaque, au même format pour toutes les variantes d'attaquant."""
    return {
        "step": step,
        "scenario": scenario,
        "target": target,
        "success": bool(result["success"]),
        "latency": result.get("latency", 0.0),
        "network_calls": result.get("network_calls", 0),
        "request_count": result.get("request_count", 0),
        "end_time": result["end_time"],
        "mode": "execute" if execute else "dry_run",
        "error": result.get("error"),
        "decided_by": decided_by,
    }


def attacker_node(state: dict[str, Any]) -> dict[str, Any]:
    """Nœud LangGraph : choisir le scénario et la cible, puis l'exécuter."""
    history = state.get("attack_history", [])
    scenario = SCENARIO_PLAN[len(history) % len(SCENARIO_PLAN)]
    targets = state["targets"]
    target = targets[state.get("iteration", 0) % len(targets)]
    execute = bool(state.get("execute", False))

    result = run_scenario(scenario, target, execute)
    entry = attack_entry(state.get("iteration", 0), scenario, target, execute, result)
    return {"attack_history": [entry], "last_actor": "attacker"}
