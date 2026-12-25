"""Primitives de défense (agent 2), une par type de réponse.

Chaque action journalise `defender.action.<nom>` avec `success` et `detection_latency_ms`
(délai entre la fin de l'attaque ou l'alerte qui l'a déclenchée et le début de la défense).

Par défaut dry_run=True : aucune action réelle n'est exécutée.
"""

from __future__ import annotations

import subprocess
import time
from typing import Any

from agents.common.logging_utils import log_event

# Règles de limitation de débit enregistrées pendant le run (simulation)
_rate_limit_rules: dict[str, float] = {}


def scenario_start() -> dict[str, Any]:
    """Démarrer le chronométrage d'une action de défense."""
    return {"start_time": time.time()}


def scenario_end(
    state: dict[str, Any],
    action: str,
    success: bool,
    detection_latency_ms: float = 0.0,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Terminer l'action et journaliser l'événement."""
    state.update(
        {
            "action": action,
            "success": bool(success),
            "detection_latency_ms": round(detection_latency_ms, 2),
            "end_time": time.time(),
            "details": details or {},
        }
    )
    log_event(
        "defender",
        f"defender.action.{action}",
        {
            "success": state["success"],
            "detection_latency_ms": state["detection_latency_ms"],
            "details": state["details"],
        },
    )
    return state


# Limite déclarée dans le rapport : la limitation de débit est simulée, pas appliquée.
RATE_LIMIT_LIMITATION = (
    "Besu n'expose pas de limitation de débit native : en dry_run la règle est seulement "
    "enregistrée (simulation) ; le mode réel n'est pas implémenté (il faudrait un proxy RPC)."
)


def enable_rate_limit(
    node_url: str,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Limiter le débit des requêtes RPC vers un nœud.

    Limite connue (voir RATE_LIMIT_LIMITATION) : en dry_run, la règle est seulement enregistrée
    et l'effet n'est pas mesuré. En mode réel, l'action n'est pas implémentée et échoue.
    """
    state = state if state is not None else scenario_start()
    if dry_run:
        _rate_limit_rules[node_url] = time.time()
        return scenario_end(
            state,
            "rate_limit_enabled",
            True,
            details={"node": node_url, "mode": "dry_run", "limitation": RATE_LIMIT_LIMITATION},
        )
    return scenario_end(
        state,
        "rate_limit_enabled",
        False,
        details={"node": node_url, "error": "real_mode_not_implemented", "limitation": RATE_LIMIT_LIMITATION},
    )


def restart_node(
    container_name: str,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Redémarrer un nœud Docker (action de dernier recours)."""
    state = state if state is not None else scenario_start()
    if dry_run:
        return scenario_end(
            state, "restart_node_initiated", True, details={"container": container_name, "mode": "dry_run"}
        )
    try:
        result = subprocess.run(
            ["docker", "restart", container_name], capture_output=True, timeout=30, check=False
        )
        ok = result.returncode == 0
        return scenario_end(
            state,
            "restart_node_completed" if ok else "restart_node_failed",
            ok,
            details={"container": container_name, "exit_code": result.returncode},
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return scenario_end(
            state, "restart_node_failed", False, details={"container": container_name, "error": str(exc)}
        )


def confirm_access_control(
    details: dict[str, Any],
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Constater que le contrôle d'accès tient (lecture seule, jamais d'action sur le nœud)."""
    state = state if state is not None else scenario_start()
    return scenario_end(
        state, "access_control_confirmed", True, details={"confirmed": True, "checked": details}
    )


# Actions de défense autorisées pour les agents LLM et le banc de comparaison.
ActionDefense = str

RESTART_NODE = "restart_node"
ENABLE_RATE_LIMIT = "enable_rate_limit"

CONFIRM_ACCESS_CONTROL = "confirm_access_control"

AUTHORIZED_ACTIONS = [
    RESTART_NODE,
    ENABLE_RATE_LIMIT,
    CONFIRM_ACCESS_CONTROL,
]
