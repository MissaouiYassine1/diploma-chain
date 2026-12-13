"""Primitives d'attaque bas niveau, journaliées, sans LLM.

Chaque fonction journalise `attacker.scenario_start` puis
`attacker.scenario_end` (success: bool, latence, nombre de requêtes).
Par défaut dry_run=True : aucun appel réseau réel sans dry_run=False explicite.
"""

from __future__ import annotations

import json
import os
import time
import typing
from pathlib import Path

# Chemin du journal d'événements
EVENTS_PATH = Path(__file__).parent.parent / "data" / "events.jsonl"


def _ensure_dir() -> None:
    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)


def _log_event(category: str, name: str, payload: dict) -> None:
    """Journaliser un événement structuré dans events.jsonl."""
    _ensure_dir()
    from agents.common.logging_utils import log_event
    log_event(
        agent="attacker",
        event_type=f"{category}.{name}",
        payload={**payload, "success": payload.get("success", False)},
    )


def scenario_start(scenario_name: str) -> dict:
    """Débuter le chronométrage d'un scénario d'attaque.

    Returns un dictionnaire de suivi à passer à scenario_end.
    """
    return {
        "scenario_name": scenario_name,
        "start_time": time.time(),
        "request_count": 0,
    }


def scenario_end(
    state: dict,
    success: bool,
    network_calls: int = 0,
) -> dict:
    """Terminer le chronométrage d'un scénario d'attaque et journaliser.

    Args:
        state: état actuel du suivi
        success: si le scénario a abouti
        network_calls: nombre d'appels réseau effectués

    Returns:
        l'état mis à jour avec les infos de fin
    """
    latency = time.time() - state["start_time"]
    state.update({
        "latency": latency,
        "success": success,
        "network_calls": network_calls,
        "end_time": time.time(),
    })

    _log_event("scenario", state["scenario_name"], {
        "latency": latency,
        "success": success,
        "network_calls": network_calls,
    })

    return state


# --- Scénarios d'attaque réels ---

def rpc_flood(
    node_url: str,
    duration_s: float,
    rate_per_s: float,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Inonder les RPC d'un nœud par un volume élevé de requêtes.

    En dry_run=True, aucune requête n'est envoyée (simulation uniquement).
    En dry_run=False, des requêtes eth_blockNumber réelles sont émises
    (attention : ne pas utiliser sur un réseau de production).
    """
    if state is None:
        state = scenario_start("rpc_flood")

    if dry_run:
        # Simulation : journaliser sans envoyer de requête
        state["request_count"] += int(rate_per_s * duration_s)
        scenario_end(state, success=True, network_calls=0)
        return state

    # Mode réel : émettre des requêtes (usage de test uniquement)
    import urllib.request, json

    end_time = time.time() + duration_s
    call_count = 0
    while time.time() < end_time:
        try:
            payload = json.dumps({
                "jsonrpc": "2.0",
                "method": "eth_blockNumber",
                "params": [],
                "id": 1,
            }).encode()
            req = urllib.request.Request(
                node_url,
                data=payload,
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=2) as resp:
                resp.read()
                call_count += 1
        except Exception:
            # Erreur attendue en cas de surcharge du nœud
            pass

    scenario_end(state, success=(call_count > 0), network_calls=call_count)
    return state


def invalid_tx_spam(
    node_url: str,
    count: int,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Envoyer des transactions invalides en grande quantité.

    En dry_run=True, aucune transaction n'est soumise.
    """
    if state is None:
        state = scenario_start("invalid_tx_spam")

    if dry_run:
        state["request_count"] += count
        scenario_end(state, success=True, network_calls=0)
        return state

    # Mode réel : émission de transactions invalides
    from agents.common.chain_client import NodeClient

    client = NodeClient(node_url)
    success_count = 0
    for _ in range(count):
        try:
            # Une transaction invalide (mauvais format)
            client._post("eth_sendTransaction", [
                {"from": "0x" * 40, "to": "0x" * 40, "value": "0x"}
            ])
            success_count += 1
        except Exception:
            pass

    scenario_end(state, success=(success_count > 0), network_calls=success_count)
    return state


def unauthorized_issue(
    contract_address: str,
    node_url: str,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Tenter d'émettre un diplôme sans autorisation (test de contrôle d'accès)."""
    if state is None:
        state = scenario_start("unauthorized_issue")

    if dry_run:
        # Simulation : journaliser que c'est un test d'autorisation
        state["request_count"] += 1
        scenario_end(state, success=False, network_calls=0)
        return state

    # Mode réel : tentative d'émission sans rôle
    from agents.common.chain_client import NodeClient

    client = NodeClient(node_url)
    try:
        # Tentative d'émission sans avoir le rôle UNIVERSITY_ROLE
        client._post("eth_sendTransaction", [])
        scenario_end(state, success=True, network_calls=1)
    except Exception as e:
        scenario_end(state, success=False, network_calls=1)

    return state


def peer_isolation(
    container_name: str,
    duration_s: float,
    dry_run: bool = True,
    state: dict | None = None,
) -> dict:
    """Simuler l'isolement réseau d'un conteneur (docker restart)."""
    if state is None:
        state = scenario_start("peer_isolation")

    if dry_run:
        # Simulation : journaliser l'action sans l'exécuter
        state["request_count"] += 1
        scenario_end(state, success=True, network_calls=0)
        return state

    # Mode réel : redémarrage du conteneur
    import subprocess

    try:
        subprocess.run(
            ["docker", "restart", container_name],
            capture_output=True,
            timeout=10,
        )
        scenario_end(state, success=True, network_calls=1)
    except Exception as e:
        scenario_end(state, success=False, network_calls=1)

    return state