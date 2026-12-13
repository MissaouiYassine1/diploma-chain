"""Configuration du backend, lue depuis les variables d'environnement au moment de l'appel."""

from __future__ import annotations

import os
from dataclasses import dataclass


NETWORK_HARDHAT = "hardhat"
NETWORK_QUORUM = "quorum"

NETWORK_CHOICES = [NETWORK_HARDHAT, NETWORK_QUORUM]

DEFAULT_NETWORK = NETWORK_HARDHAT


@dataclass(frozen=True)
class Settings:
    network: str
    rpc_url: str
    contract_address: str
    max_upload_bytes: int
    rpc_timeout: int = 10
    rpc_retries: int = 2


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
        "" if network == NETWORK_QUORUM else "0x0165878A594ca255338adfa4d48449f69242Eb8F",
    )
    max_upload_bytes = int(os.environ.get("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    return Settings(
        network=network,
        rpc_url=rpc_url,
        contract_address=contract_address,
        max_upload_bytes=max_upload_bytes,
    )
