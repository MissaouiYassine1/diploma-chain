"""Agent 3 : le contrôleur (surveillance et contrôle du système).

À chaque passage il :
1. surveille les nœuds (monitor.poll_cycle) et lève des alertes ;
2. décide qui agit ensuite (attaquant, défenseur, ou fin) ;
3. journalise la décision avec sa raison.

Le routage est déterministe par défaut. Si AGENTS_USE_LLM=1, un LLM local propose le
prochain acteur ; sa réponse est validée et, en cas d'échec, on retombe sur les règles.
"""

from __future__ import annotations

import json
from typing import Any

from agents.common.config import FAILURE_THRESHOLD, llm_enabled
from agents.common.logging_utils import log_event
from agents.graph.state import GraphState
from agents.monitor.monitor_agent import poll_cycle

VALID_ACTORS = {"attacker", "defender"}


def decide_rules(
    alerts: list[dict[str, Any]],
    last_attack: dict[str, Any] | None,
    last_actor: str,
) -> tuple[str, str]:
    """Règles de routage. Renvoie (prochain acteur, raison)."""
    if alerts and last_actor != "defender":
        return "defender", "node_down_alert"
    if last_attack and last_attack["success"] and last_actor == "attacker":
        return "defender", "attack_succeeded"
    if last_actor == "defender":
        return "attacker", "retest_after_defense"
    return "attacker", "default_rotation"


def _ask_llm(state: GraphState, alerts: list[dict[str, Any]]) -> str | None:
    """Demander un prochain acteur au LLM. None si indisponible ou réponse invalide."""
    try:
        from agents.graph.llm import get_llm

        prompt = (
            "Tu es le contrôleur d'un test de sécurité sur un réseau Quorum. "
            f"Passage {state.get('iteration', 0)}/{state.get('max_iterations', 0)}. "
            f"Alertes actives : {json.dumps(alerts, ensure_ascii=False, default=str)}. "
            f"Dernière attaque : {json.dumps((state.get('attack_history') or [None])[-1], default=str)}. "
            f"Dernier acteur : {state.get('last_actor', '')}. "
            'Réponds uniquement par un JSON : {"next_actor": "attacker"} ou {"next_actor": "defender"}.'
        )
        response = get_llm().invoke(prompt)
        text = response.content if hasattr(response, "content") else str(response)
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            return None
        actor = json.loads(text[start : end + 1]).get("next_actor")
        return actor if actor in VALID_ACTORS else None
    except Exception:  # Ollama absent, modèle manquant, JSON invalide
        return None


def controller_node(state: GraphState) -> dict[str, Any]:
    """Nœud LangGraph du contrôleur."""
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 0)

    # 1. Surveillance
    failure_counts, metrics = poll_cycle(state["targets"], state.get("failure_counts", {}))
    alerts = [
        m for m in metrics if m["status"] == "down" and m["consecutive_failures"] >= FAILURE_THRESHOLD
    ]

    # 2. Contrôle : arrêt à max_iterations, sinon routage
    attacks = state.get("attack_history", [])
    last_attack = attacks[-1] if attacks else None
    last_actor = state.get("last_actor", "")

    if iteration >= max_iterations:
        next_actor, reason, source = "end", "max_iterations_reached", "rules"
    else:
        next_actor, reason = decide_rules(alerts, last_attack, last_actor)
        source = "rules"
        if llm_enabled():
            proposed = _ask_llm(state, alerts)
            if proposed and proposed != next_actor:
                next_actor, reason, source = proposed, "llm_proposal", "llm"

    decision = {
        "step": iteration,
        "next_actor": next_actor,
        "reason": reason,
        "source": source,
        "alerts": len(alerts),
    }
    log_event("controller", "controller.decision", decision)

    return {
        "iteration": iteration + 1,
        "failure_counts": failure_counts,
        "latest_metrics": metrics,
        "alerts": alerts,
        "decisions": [decision],
        "next_actor": next_actor,
    }


def route_after_controller(state: GraphState) -> str:
    """Arête conditionnelle : suivre la décision du contrôleur."""
    return state["next_actor"]
