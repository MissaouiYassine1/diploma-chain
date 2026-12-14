"""Primitives d'attaque (agent 1), une par catégorie du modèle de menaces (docs/security-agents.md).

Chaque primitive :
- journalise `attacker.scenario.<nom>` avec `success`, la latence et le nombre d'appels réseau ;
- tourne en dry_run=True par défaut : rien n'est envoyé, le résultat est simulé selon le modèle
  de menaces (flood, spam et isolement réussissent ; le contrôle d'accès bloque l'émission) ;
- en dry_run=False, envoie de vraies requêtes, uniquement vers 127.0.0.1 (voir config.assert_local_only).

Signification de `success` : l'attaque a produit son effet (en dry_run, l'effet attendu).
Pour `unauthorized_issue`, success=False est le bon résultat : le contrôle d'accès tient.
"""

from __future__ import annotations

import json
import subprocess
import time
import urllib.request
from typing import Any

from agents.common.config import ABI_PATH, assert_local_only
from agents.common.logging_utils import log_event


def scenario_start(scenario_name: str) -> dict[str, Any]:
    """Démarrer le chronométrage d'un scénario."""
    return {"scenario_name": scenario_name, "start_time": time.time(), "request_count": 0}


def scenario_end(state: dict[str, Any], success: bool, network_calls: int = 0) -> dict[str, Any]:
    """Terminer le chronométrage et journaliser l'événement."""
    latency = time.time() - state["start_time"]
    state.update(
        {
            "latency": round(latency, 4),
            "success": bool(success),
            "network_calls": network_calls,
            "end_time": time.time(),
        }
    )
    log_event(
        "attacker",
        f"attacker.scenario.{state['scenario_name']}",
        {
            "success": state["success"],
            "latency": state["latency"],
            "network_calls": network_calls,
            "request_count": state.get("request_count", 0),
            "error": state.get("error"),
        },
    )
    return state


def _rpc_request(url: str, method: str, params: list[Any], timeout: float = 2.0) -> dict:
    payload = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def rpc_flood(
    node_url: str,
    duration_s: float,
    rate_per_s: float,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Inonder le RPC d'un nœud de requêtes eth_blockNumber.

    Réel : succès si au moins une requête échoue (nœud saturé ou injoignable).
    Simulé : succès (le modèle de menaces prévoit une dégradation).
    """
    state = state if state is not None else scenario_start("rpc_flood")

    if dry_run:
        state["request_count"] = int(rate_per_s * duration_s)
        return scenario_end(state, success=True, network_calls=0)

    assert_local_only([node_url])
    interval = 1.0 / rate_per_s if rate_per_s > 0 else 0.0
    end_time = time.time() + duration_s
    ok = errors = 0
    while time.time() < end_time:
        try:
            _rpc_request(node_url, "eth_blockNumber", [])
            ok += 1
        except Exception:
            errors += 1
        time.sleep(interval)

    state["request_count"] = ok + errors
    state["errors"] = errors
    return scenario_end(state, success=errors > 0, network_calls=ok + errors)


def invalid_tx_spam(
    node_url: str,
    count: int,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Envoyer des transactions brutes mal formées.

    Réel : succès si le nœud en accepte au moins une (validation défaillante).
    Simulé : succès (le modèle de menaces prévoit un rejet, l'attaque est comptée comme sondage).
    """
    state = state if state is not None else scenario_start("invalid_tx_spam")

    if dry_run:
        state["request_count"] = count
        return scenario_end(state, success=True, network_calls=0)

    assert_local_only([node_url])
    accepted = 0
    for i in range(count):
        malformed = "0xf86b" + f"{i:02x}" * 40  # RLP tronqué : signature absente
        try:
            result = _rpc_request(node_url, "eth_sendRawTransaction", [malformed])
            if "result" in result:
                accepted += 1
        except Exception:
            pass

    state["request_count"] = count
    return scenario_end(state, success=accepted > 0, network_calls=count)


def unauthorized_issue(
    contract_address: str,
    node_url: str,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Tenter d'émettre un diplôme avec un compte sans UNIVERSITY_ROLE.

    Réel : appel `issueDiploma` en eth_call depuis une adresse sans rôle. Le contrat
    doit revert. Succès de l'attaque = l'appel n'a pas revert (contrôle d'accès cassé).
    Simulé : échec (contrôle d'accès tenu), résultat attendu selon le modèle de menaces.
    """
    state = state if state is not None else scenario_start("unauthorized_issue")

    if dry_run:
        state["request_count"] = 1
        return scenario_end(state, success=False, network_calls=0)

    assert_local_only([node_url])
    if not contract_address:
        state["error"] = "CONTRACT_ADDRESS non défini"
        return scenario_end(state, success=False, network_calls=0)

    from web3 import Web3  # import local : seul ce scénario dépend de web3

    abi = json.loads(ABI_PATH.read_text(encoding="utf-8"))["abi"]
    w3 = Web3(Web3.HTTPProvider(node_url, request_kwargs={"timeout": 5}))
    contract = w3.eth.contract(address=Web3.to_checksum_address(contract_address), abi=abi)
    attacker_address = Web3.to_checksum_address("0x" + "ab" * 20)  # compte sans rôle
    try:
        contract.functions.issueDiploma("DIP-ATTACK-0001", b"\x01" * 32).call({"from": attacker_address})
        issued = True
        state["error"] = None
    except Exception as exc:
        issued = False
        state["error"] = str(exc)[:200]
    return scenario_end(state, success=issued, network_calls=1)


def peer_isolation(
    container_name: str,
    duration_s: float,
    dry_run: bool = True,
    state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Perturber un validateur en le redémarrant (simulation d'isolement réseau).

    Réel : `docker restart <conteneur>`. Succès si la commande a réussi.
    Simulé : succès (le réseau doit continuer avec les autres validateurs).
    """
    state = state if state is not None else scenario_start("peer_isolation")

    if dry_run:
        state["request_count"] = 1
        return scenario_end(state, success=True, network_calls=0)

    try:
        result = subprocess.run(
            ["docker", "restart", container_name], capture_output=True, timeout=30, check=False
        )
        state["returncode"] = result.returncode
        time.sleep(min(duration_s, 10))
        return scenario_end(state, success=result.returncode == 0, network_calls=1)
    except (OSError, subprocess.SubprocessError) as exc:
        state["error"] = str(exc)
        return scenario_end(state, success=False, network_calls=1)

