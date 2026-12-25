#!/usr/bin/env python3
"""Scénario de bout en bout de DiplomaChain sur le réseau Quorum (Besu IBFT2).

Émet des diplômes sur DiplomaRegistry, puis les vérifie avec la même logique que l'API
(backend/app/chain.py, hashing.py, verification.py). Mesure les latences et écrit un JSON.

Cas testés :
  - 4 diplômes authentiques          -> authentique
  - 1 diplôme révoqué                -> revoque
  - 1 PDF falsifié (un caractère)    -> falsifie
  - 1 identifiant jamais émis        -> inconnu

Variables : QUORUM_RPC_URL (défaut http://127.0.0.1:20000), CONTRACT_ADDRESS,
QUORUM_DEPLOYER_PRIVATE_KEY (compte avec UNIVERSITY_ROLE). Les clés sont des clés de dev publiques.

Usage (depuis la racine) : python backend/scripts/quorum_e2e.py --out agents/data/quorum_e2e.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # rend `app` importable
sys.path.insert(0, str(HERE))  # rend generate_samples importable

from generate_samples import authentic_pdf  # noqa: E402
from web3 import Web3  # noqa: E402
from web3.middleware import ExtraDataToPOAMiddleware  # noqa: E402

from app.chain import ABI_PATH, Web3ChainReader  # noqa: E402
from app.hashing import sha256_bytes  # noqa: E402
from app.verification import evaluate_status  # noqa: E402

EXPECTED_CHAIN_ID = 1337


GAS_LIMIT = 1_000_000


def send(w3: Web3, contract, account, fn_name: str, *args) -> dict:
    """Envoyer une transaction signée et mesurer ses coûts.

    Renvoie un dictionnaire : hash, latences (envoi et minage en ms), gas réellement consommé
    (``gasUsed`` du reçu), gas limite demandé et coût en wei (gasUsed x prix effectif).
    """
    nonce = w3.eth.get_transaction_count(account.address)
    # EIP-1559 : le genesis London fixe un base fee (1 gwei au départ) ; les frais doivent le couvrir.
    base_fee = w3.eth.get_block("latest")["baseFeePerGas"]
    tx = getattr(contract.functions, fn_name)(*args).build_transaction(
        {
            "from": account.address,
            "nonce": nonce,
            "gas": GAS_LIMIT,
            "maxFeePerGas": 2 * base_fee + 1,
            "maxPriorityFeePerGas": 1,
            "type": 2,
            "chainId": EXPECTED_CHAIN_ID,
        }
    )
    signed = account.sign_transaction(tx)
    start = time.perf_counter()
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    sent = (time.perf_counter() - start) * 1000
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)
    mined = (time.perf_counter() - start) * 1000
    if receipt["status"] != 1:
        raise RuntimeError(f"transaction {fn_name} échouée : {tx_hash.hex()}")
    gas_used = int(receipt["gasUsed"])
    effective_price = int(receipt.get("effectiveGasPrice", 0))
    return {
        "tx_hash": tx_hash.hex(),
        "send_ms": round(sent, 1),
        "mined_ms": round(mined, 1),
        "gas_used": gas_used,
        "gas_limit": GAS_LIMIT,
        "effective_gas_price_wei": effective_price,
        "cost_wei": gas_used * effective_price,
    }


def gas_summary(transactions: list[dict]) -> dict:
    """Statistiques de gas (min, moyenne, max) pour un ensemble de transactions."""
    values = [t["gas_used"] for t in transactions]
    if not values:
        return {"count": 0, "min": 0, "mean": 0.0, "max": 0}
    return {
        "count": len(values),
        "min": min(values),
        "mean": round(sum(values) / len(values), 1),
        "max": max(values),
    }


def verify(reader: Web3ChainReader, diploma_id: str, pdf: bytes) -> dict:
    """Vérifier un PDF comme le fait POST /api/v1/verify."""
    start = time.perf_counter()
    record = reader.get_diploma(diploma_id)
    computed = sha256_bytes(pdf)
    status = evaluate_status(record, computed)
    return {
        "diploma_id": diploma_id,
        "status": status.value,
        "computed_hash": computed,
        "onchain_hash": record.document_hash,
        "issuer": record.issuer if record.exists else None,
        "revoked": record.revoked,
        "verify_latency_ms": round((time.perf_counter() - start) * 1000, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scénario DiplomaChain sur Quorum")
    parser.add_argument("--out", default=None, help="fichier JSON de sortie")
    args = parser.parse_args()

    rpc_url = os.environ.get("QUORUM_RPC_URL", "http://127.0.0.1:20000")
    contract_address = os.environ.get("CONTRACT_ADDRESS", "")
    private_key = os.environ.get("QUORUM_DEPLOYER_PRIVATE_KEY", "")
    if not contract_address or not private_key:
        raise SystemExit("CONTRACT_ADDRESS et QUORUM_DEPLOYER_PRIVATE_KEY doivent être définis")

    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 15}))
    # extraData IBFT2 (RLP, 331 octets) : on désactive la vérification de longueur PoA de web3
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    chain_id = w3.eth.chain_id
    if chain_id != EXPECTED_CHAIN_ID:
        raise SystemExit(f"Mauvaise chaîne : {chain_id}, attendue {EXPECTED_CHAIN_ID}")

    abi = json.loads(ABI_PATH.read_text(encoding="utf-8"))["abi"]
    contract = w3.eth.contract(address=Web3.to_checksum_address(contract_address), abi=abi)
    account = w3.eth.account.from_key(private_key)
    reader = Web3ChainReader(rpc_url, contract_address)

    # Le registre garde l'historique : le scénario exige un contrat neuf (identifiants libres).
    if contract.functions.getDiploma("DIP-2026-0001").call()[4]:
        raise SystemExit(
            "DIP-2026-0001 existe déjà sur ce contrat : déployez un nouveau DiplomaRegistry "
            "(voir contracts/scripts/deploy.js) et mettez à jour CONTRACT_ADDRESS."
        )

    issued = []
    for i in range(1, 5):
        diploma_id = f"DIP-2026-{i:04d}"
        pdf = authentic_pdf(i)
        digest = bytes.fromhex(sha256_bytes(pdf))
        tx = send(w3, contract, account, "issueDiploma", diploma_id, digest)
        issued.append({"diploma_id": diploma_id, **tx})

    # Diplôme 5 : émis puis révoqué par son émetteur
    revoked_id = "DIP-2026-0005"
    pdf5 = authentic_pdf(5)
    issue5 = send(w3, contract, account, "issueDiploma", revoked_id, bytes.fromhex(sha256_bytes(pdf5)))
    issued.append({"diploma_id": revoked_id, **issue5})
    revocation = send(w3, contract, account, "revokeDiploma", revoked_id)

    checks = []
    for i in range(1, 5):
        checks.append(verify(reader, f"DIP-2026-{i:04d}", authentic_pdf(i)))
    tampered = authentic_pdf(1).replace("Mention : Bien".encode(), "Mention : Bien ".encode())
    checks.append(verify(reader, "DIP-2026-0001", tampered))  # falsification d'un seul caractère
    checks.append(verify(reader, revoked_id, pdf5))
    checks.append(verify(reader, "DIP-2026-9999", authentic_pdf(9)))  # jamais émis

    report = {
        "network": {"rpc_url": rpc_url, "chain_id": chain_id, "contract_address": contract_address},
        "issuer": account.address,
        "issuances": issued,
        "revocation": {"diploma_id": revoked_id, **revocation},
        "gas": {
            "issueDiploma": gas_summary(issued),
            "revokeDiploma": gas_summary([revocation]),
        },
        "checks": checks,
        "expected": {
            "DIP-2026-0001": "authentique",
            "DIP-2026-0002": "authentique",
            "DIP-2026-0003": "authentique",
            "DIP-2026-0004": "authentique",
            "DIP-2026-0005": "revoque",
            "DIP-2026-9999": "inconnu",
        },
    }
    # Le 5e contrôle est le PDF falsifié : il doit être « falsifie ». Les autres suivent le tableau attendu.
    expected_statuses = [report["expected"][c["diploma_id"]] for c in checks]
    expected_statuses[4] = "falsifie"
    report["all_as_expected"] = [c["status"] for c in checks] == expected_statuses

    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
