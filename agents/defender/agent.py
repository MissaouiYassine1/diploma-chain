"""Agent 2 : le défenseur. Réagit aux succès d'attaque et aux alertes de nœud.

La décision est séparée de l'exécution : `rule_decision` dit quelle réponse les règles
choisissent pour un état donné. Le nœud LangGraph l'exécute, et le banc de comparaison
(`agents/benchmark/compare_llm.py`) s'en sert comme référence, sans rien exécuter.
"""

from __future__ import annotations

import time
from typing import Any

from agents.common.config import index_of_url, node_container
from agents.defender import actions

# Déclencheurs et actions des règles. Les actions sont des noms de `agents.defender.actions`.
TRIGGER_NODE_DOWN = "node_down"
TRIGGER_ROUTINE = "routine"


def rule_decision(alerts: list[dict[str, Any]], last_attack: dict[str, Any] | None) -> tuple[str, str]:
    """Décision des règles : renvoie (déclencheur, action) à partir des alertes et de la dernière attaque.

    Ordre de priorité : alerte de nœud down, puis succès d'attaque, puis routine de contrôle.
    """
    if alerts:
        return TRIGGER_NODE_DOWN, "restart_node"
    if last_attack and last_attack["success"]:
        scenario = last_attack["scenario"]
        if scenario in {"rpc_flood", "invalid_tx_spam"}:
            return scenario, "enable_rate_limit"
        if scenario == "peer_isolation":
            return scenario, "restart_node"
        if scenario == "unauthorized_issue":
            # Contrôle d'accès cassé : constat immédiat, sans action sur le nœud
            return scenario, "confirm_access_control"
    return TRIGGER_ROUTINE, "confirm_access_control"


def defender_node(state: dict[str, Any]) -> dict[str, Any]:
    """Nœud LangGraph : choisir et exécuter une défense selon le dernier événement."""
    attacks = state.get("attack_history", [])
    last_attack = attacks[-1] if attacks else None
    alerts = state.get("alerts", [])
    execute = bool(state.get("execute", False))
    dry = not execute

    trigger, action = rule_decision(alerts, last_attack)
    state_out = actions.scenario_start()
    if action == "restart_node":
        # Nœud down : redémarrage (dernier recours). Sinon, isolement de pair : même primitive.
        if alerts:
            container = node_container(alerts[0]["node_index"])
        else:
            container = node_container(index_of_url(last_attack["target"]))
        result = actions.restart_node(container, dry_run=dry, state=state_out)
    elif action == "enable_rate_limit":
        result = actions.enable_rate_limit(last_attack["target"], dry_run=dry, state=state_out)
    else:
        details = {"scenario": last_attack["scenario"], "severity": "critical"} if trigger != TRIGGER_ROUTINE else {"reason": "routine_check"}
        result = actions.confirm_access_control(details, dry_run=dry, state=state_out)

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
