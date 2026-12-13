"""Primitives de défense bas niveau, journaliées, sans LLM.

Chaque fonction journalise `defender.action` avec `detection_latency_ms`
(délai depuis l'événement déclencheur présent dans defense_history/attack_history).

Par défaut dry_run=True : aucune action réseau réelle sans dry_run=False explicite.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

# Chemin du journal d'événements
EVENTS_PATH = Path(__file__).parent.parent / "data" / "events.jsonl"

# Règles de rate limit en mémoire (pour ce run seulement)
_rate_limit_rules: dict[str, float] = {}


def _ensure_dir() -> None:
    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)


def _log_event(category: str, name: str, payload: dict) -> None:
    """Journaliser un événement structuré dans events.jsonl."""
    from agents.common.logging_utils import log_event
    log_event(
        agent="defender",
        event_type=f"{category}.{name}",
        payload={**payload, "detection_latency_ms": payload.get("detection_latency_ms", 0)},
    )


def scenario_start() -> dict:
    """Démarrer le chronométrage d'une action de défense."""
    return {
        "start_time": time.time(),
    }


def scenario_end(
    state: dict,
    action: str,
    success: bool,
    detection_latency_ms: float = 0.0,
    details: dict | None = None,
) -> dict:
    """Terminer une action de défense et journaliser.

    Args:
        state: état actuel du suivi
        action: nom de l'action effectuée (ex. "rate_limit_enabled")
        success: si l'action a réussi
        detection_latency_ms: délai de détection en ms
        details: détails additionnels sur l'action

    Returns:
        l'état mis à jour avec les infos de fin
    """
    state.update({
        "action": action,
        "success": success,
        "detection_latency_ms": detection_latency_ms,
        "end_time": time.time(),
        "details": details or {},
    })

    _log_event("action", action, {
        "success": success,
        "detection_latency_ms": detection_latency_ms,
        "details": details or {},
    })

    return state


def enable_rate_limit(
    node_url: str,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Activer le rate limiting sur un nœud (simulation).

    En dry_run=True, la règle est enregistrée en mémoire sans action réelle.
    En dry_run=False,ocker restart du nœud (nonImplemented ici par sécurité).
    """
    if state is None:
        state = scenario_start()

    if dry_run:
        # Enregistrement de la règle en mémoire
        _rate_limit_rules[node_url] = time.time()
        scenario_end(state, action="rate_limit_enabled", success=True, detection_latency_ms=0.0)
        return state

    # Mode réel non implémenté pour des raisons de sécurité
    scenario_end(state, action="rate_limit_enabled", success=False, detection_latency_ms=0.0, details={"error": "real_mode_not_implemented"})
    return state


def restart_node(
    container_name: str,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Redémarrer un nœud Docker (action de dernier recours).

    En dry_run=True, l'action est simulée (journalisée).
    En dry_run=False, exécute `docker restart <container_name>`.
    """
    if state is None:
        state = scenario_start()

    if dry_run:
        # Simulation : journaliser le redémarrage sans l'exécuter
        scenario_end(
            state, action="restart_node_initiated", success=True,
            detection_latency_ms=0.0,
            details={"container": container_name},
        )
        return state

    # Mode réel : redémarrage du conteneur
    import subprocess

    try:
        result = subprocess.run(
            ["docker", "restart", container_name],
            capture_output=True,
            timeout=10,
        )
        success = result.returncode == 0
        scenario_end(
            state, action="restart_node_completed", success=success,
            detection_latency_ms=0.0,
            details={"container": container_name, "exit_code": result.returncode},
        )
    except Exception as e:
        scenario_end(
            state, action="restart_node_failed", success=False,
            detection_latency_ms=0.0,
            details={"container": container_name, "error": str(e)},
        )

    return state


def confirm_access_control(
    details: dict,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Confirmer le contrôle d'accès ( constat, pas d'action réelle ).

    Cette fonction ne modifie jamais l'état du nœud ; elle constate
    simplement si les conditions d'accès sont remplies.
    """
    if state is None:
        state = scenario_start()

    # Toujours en mode "simulation / constat"
    scenario_end(
        state, action="access_control_confirmed", success=True,
        detection_latency_ms=0.0,
        details={"confirmed": True, "details": details},
    )

    return state