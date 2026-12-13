"""Configuration du backend, lue depuis les variables d'environnement au moment de l'appel."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    rpc_url: str
    contract_address: str
    max_upload_bytes: int
    rpc_timeout: int = 10
    rpc_retries: int = 2


def get_settings() -> Settings:
    return Settings(
        rpc_url=os.environ.get("RPC_URL", "http://127.0.0.1:8545"),
        contract_address=os.environ.get("CONTRACT_ADDRESS", ""),
        max_upload_bytes=int(os.environ.get("MAX_UPLOAD_MB", "10")) * 1024 * 1024,
    )
