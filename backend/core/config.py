"""Configuration du backend, lue depuis les variables d'environnement au moment de l'appel."""

from __future__ import annotations

import os
from dataclasses import dataclass

NETWORK_HARDHAT = "hardhat"
NETWORK_QUORUM = "quorum"

NETWORK_CHOICES = [NETWORK_HARDHAT, NETWORK_QUORUM]

DEFAULT_NETWORK = NETWORK_HARDHAT

# Premier contrat déployé par le compte n°0 d'un nœud Hardhat vierge (nonce 0).
# Si le nœud a déjà servi, deploy.js affiche une autre adresse : utilisez-la via CONTRACT_ADDRESS.
HARDHAT_FRESH_NODE_CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

# Origines autorisées à appeler l'API depuis un navigateur (frontend Next.js).
DEFAULT_CORS_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"


@dataclass(frozen=True)
class Settings:
    network: str
    rpc_url: str
    contract_address: str
    max_upload_bytes: int
    cors_origins: tuple[str, ...] = ()
    rpc_timeout: int = 10
    rpc_retries: int = 2


def parse_origins(raw: str) -> tuple[str, ...]:
    """Découper une liste d'origines séparées par des virgules, sans espaces ni vides."""
    return tuple(origin.strip() for origin in raw.split(",") if origin.strip())


def get_settings() -> Settings:
    network = os.environ.get("NETWORK", DEFAULT_NETWORK)
    if network not in NETWORK_CHOICES:
        network = DEFAULT_NETWORK
    rpc_url = os.environ.get(
        "RPC_URL",
        "http://127.0.0.1:8545" if network == NETWORK_HARDHAT else "http://127.0.0.1:20000",
    )
    contract_address = os.environ.get(
        "CONTRACT_ADDRESS",
        "" if network == NETWORK_QUORUM else HARDHAT_FRESH_NODE_CONTRACT_ADDRESS,
    )
    max_upload_bytes = int(os.environ.get("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    return Settings(
        network=network,
        rpc_url=rpc_url,
        contract_address=contract_address,
        max_upload_bytes=max_upload_bytes,
        cors_origins=parse_origins(os.environ.get("CORS_ORIGINS", DEFAULT_CORS_ORIGINS)),
    )
