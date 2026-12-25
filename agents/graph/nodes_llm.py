"""Nœuds LangGraph pilotés par un LLM : attaquant et défenseur.

Ils remplacent les nœuds à règles dans le graphe de la variante `llm` (voir build_graph.py).
Le LLM choisit le scénario (attaquant) ou l'action (défenseur). Sa réponse est validée puis
exécutée par les mêmes primitives que les agents à règles, donc le système réel est touché de la
même façon. Une réponse invalide n'interrompt pas le graphe : elle est journalisée dans
l'historique avec success=False, sans aucun effet sur le système.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from agents.attacker.agent import attack_entry, run_scenario
from agents.attacker.llm_agent import (
    PRIMITIVE_BY_SCENARIO,
    SCENARIO_BY_PRIMITIVE,
    SCENARIO_CONTEXTS,
    demander_scenario,
)
from agents.common.config import index_of_url, node_container
from agents.defender import actions
from agents.defender.agent import rule_decision
from agents.defender.llm_agent import choisir_action


def alert_text(alerts: list[dict[str, Any]], last_attack: dict[str, Any] | None) -> str:
    """Texte d'alerte transmis au défenseur LLM, à partir de l'état observé."""
    if alerts:
        alert = alerts[0]
        return f"Alerte : le nœud {alert.get('node_index')} ({alert.get('rpc_url')}) ne répond plus."
    if last_attack is None:
        return "Aucune alerte. Routine de contrôle du contrôle d'accès."
    label = SCENARIO_BY_PRIMITIVE.get(last_attack.get("scenario") or "", "scénario inconnu")
    issue = "réussie" if last_attack.get("success") else "sans effet observé"
    context = SCENARIO_CONTEXTS.get(label, "")
    return f"Attaque détectée : {label}, {issue}. {context}".strip()


def _attacker_context(state: dict[str, Any]) -> str:
    """Résumé de la situation donné à l'attaquant LLM."""
    parts = []
    alerts = state.get("alerts", [])
    if alerts:
        parts.append(f"{len(alerts)} nœud(s) en panne.")
    attacks = state.get("attack_history", [])
    if attacks:
        last = attacks[-1]
        label = SCENARIO_BY_PRIMITIVE.get(last.get("scenario") or "", "inconnue")
        parts.append(f"Dernière attaque : {label}, {'réussie' if last.get('success') else 'sans effet'}.")
    else:
        parts.append("Aucune attaque précédente.")
    return " ".join(parts)


def make_llm_attacker_node(llm: Any) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Nœud attaquant : le LLM choisit le scénario, la primitive l'exécute sur la cible tournante."""

    def llm_attacker_node(state: dict[str, Any]) -> dict[str, Any]:
        iteration = state.get("iteration", 0)
        targets = state["targets"]
        target = targets[iteration % len(targets)]
        execute = bool(state.get("execute", False))
        try:
            label = demander_scenario(llm, contexte=_attacker_context(state))
        except ValueError as exc:
            entry = attack_entry(
                iteration, None, target, execute,
                {"success": False, "end_time": time.time(), "error": str(exc)},
                decided_by="llm",
            )
            return {"attack_history": [entry], "last_actor": "attacker"}
        primitive = PRIMITIVE_BY_SCENARIO[label]
        result = run_scenario(primitive, target, execute)
        entry = attack_entry(iteration, primitive, target, execute, result, decided_by="llm")
        entry["scenario_label"] = label
        return {"attack_history": [entry], "last_actor": "attacker"}

    return llm_attacker_node


def make_llm_defender_node(llm: Any) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Nœud défenseur : le LLM choisit l'action à partir de l'alerte, l'action l'exécute."""

    def llm_defender_node(state: dict[str, Any]) -> dict[str, Any]:
        alerts = state.get("alerts", [])
        attacks = state.get("attack_history", [])
        last_attack = attacks[-1] if attacks else None
        execute = bool(state.get("execute", False))
        dry = not execute
        step = state.get("iteration", 0)
        trigger, _ = rule_decision(alerts, last_attack)

        target = (
            alerts[0]["rpc_url"] if alerts
            else last_attack["target"] if last_attack
            else state["targets"][0]
        )
        text = alert_text(alerts, last_attack)
        try:
            action = choisir_action(text, llm)
        except ValueError as exc:
            entry = {
                "step": step, "trigger": trigger, "action": None, "success": False,
                "detection_latency_ms": 0.0, "mode": "execute" if execute else "dry_run",
                "decided_by": "llm", "error": str(exc),
            }
            return {"defense_history": [entry], "last_actor": "defender"}

        state_out = actions.scenario_start()
        if action == "restart_node":
            node_index = alerts[0]["node_index"] if alerts else index_of_url(target)
            result = actions.restart_node(node_container(node_index), dry_run=dry, state=state_out)
        elif action == "enable_rate_limit":
            result = actions.enable_rate_limit(target, dry_run=dry, state=state_out)
        else:
            result = actions.confirm_access_control(
                {"decided_by": "llm", "alert": text}, dry_run=dry, state=state_out
            )

        latency_ms = 0.0 if alerts or not last_attack else round((time.time() - last_attack["end_time"]) * 1000, 2)
        entry = {
            "step": step,
            "trigger": trigger,
            "action": result["action"],
            "success": result["success"],
            "detection_latency_ms": latency_ms,
            "mode": "execute" if execute else "dry_run",
            "decided_by": "llm",
            "llm_action": action,
        }
        return {"defense_history": [entry], "last_actor": "defender"}

    return llm_defender_node
