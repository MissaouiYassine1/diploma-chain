"""Agent 2 : le défenseur. Réagit aux succès d'attaque et aux alertes de nœud."""

from __future__ import annotations

import time
from typing import Any

from agents.common.config import index_of_url, node_container
from agents.defender import actions


def defender_node(state: dict[str, Any]) -> dict[str, Any]:
    """Nœud LangGraph : choisir et exécuter une défense selon le dernier événement."""
    attacks = state.get("attack_history", [])
    last_attack = attacks[-1] if attacks else None
    alerts = state.get("alerts", [])
    execute = bool(state.get("execute", False))
    dry = not execute

    if alerts:
        # Nœud down : redémarrage (action de dernier recours), latence depuis l'alerte
        alert = alerts[0]
        state_out = actions.scenario_start()
        result = actions.restart_node(node_container(alert["node_index"]), dry_run=dry, state=state_out)
        trigger = "node_down"
    elif last_attack and last_attack["success"] and last_attack["scenario"] in {"rpc_flood", "invalid_tx_spam"}:
        state_out = actions.scenario_start()
        result = actions.enable_rate_limit(last_attack["target"], dry_run=dry, state=state_out)
        trigger = last_attack["scenario"]
    elif last_attack and last_attack["success"] and last_attack["scenario"] == "peer_isolation":
        state_out = actions.scenario_start()
        result = actions.restart_node(
            node_container(index_of_url(last_attack["target"])), dry_run=dry, state=state_out
        )
        trigger = "peer_isolation"
    elif last_attack and last_attack["success"] and last_attack["scenario"] == "unauthorized_issue":
        # Contrôle d'accès cassé : constat immédiat (l'alerte est remontée dans le journal)
        state_out = actions.scenario_start()
        result = actions.confirm_access_control(
            {"scenario": "unauthorized_issue", "severity": "critical"}, dry_run=dry, state=state_out
        )
        trigger = "unauthorized_issue"
    else:
        # Pas de menace active : constat de routine du contrôle d'accès
        state_out = actions.scenario_start()
        result = actions.confirm_access_control({"reason": "routine_check"}, dry_run=dry, state=state_out)
        trigger = "routine"

    # Délai entre la fin de l'attaque et le début de la défense ; 0 si la défense répond à une alerte
    latency_ms = 0.0 if alerts or not last_attack else round((time.time() - last_attack["end_time"]) * 1000, 2)
    entry = {
        "step": state.get("iteration", 0),
        "trigger": trigger,
        "action": result["action"],
        "success": result["success"],
        "detection_latency_ms": latency_ms,
        "mode": "execute" if execute else "dry_run",
    }
    return {"defense_history": [entry], "last_actor": "defender"}
