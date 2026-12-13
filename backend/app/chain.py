"""Lecture seule du registre DiplomaRegistry via web3.py.

Distinction importante :
- diplôme absent du registre  -> DiplomaRecord(exists=False), pas d'erreur ;
- nœud injoignable ou réponse invalide -> ChainUnavailable (l'API répond 503).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from web3 import Web3

ABI_PATH = Path(__file__).resolve().parent / "abi" / "DiplomaRegistry.json"


class ChainUnavailable(Exception):
    """La blockchain ne peut pas être lue (réseau, configuration, réponse invalide)."""


@dataclass(frozen=True)
class DiplomaRecord:
    document_hash: str  # SHA-256 en hexadécimal minuscule, 64 caractères, sans 0x
    issuer: str
    issued_at: int
    revoked: bool
    exists: bool


class ChainReader(Protocol):
    def get_diploma(self, diploma_id: str) -> DiplomaRecord: ...


class Web3ChainReader:
    """Lecteur réel : appelle getDiploma() sur le contrat, sans signer de transaction."""

    def __init__(
        self,
        rpc_url: str,
        contract_address: str,
        timeout: int = 10,
        retries: int = 2,
        abi_path: Path = ABI_PATH,
    ) -> None:
        if not contract_address:
            raise ChainUnavailable("CONTRACT_ADDRESS n'est pas défini")
        try:
            abi = json.loads(Path(abi_path).read_text(encoding="utf-8"))["abi"]
            self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": timeout}))
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(contract_address), abi=abi
            )
        except Exception as exc:  # adresse invalide, ABI absente, URL invalide
            raise ChainUnavailable(f"configuration blockchain invalide : {exc}") from exc
        self.retries = retries

    def get_diploma(self, diploma_id: str) -> DiplomaRecord:
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                doc_hash, issuer, issued_at, revoked, exists = (
                    self.contract.functions.getDiploma(diploma_id).call()
                )
                return DiplomaRecord(
                    document_hash=doc_hash.hex(),
                    issuer=issuer,
                    issued_at=int(issued_at),
                    revoked=bool(revoked),
                    exists=bool(exists),
                )
            except Exception as exc:
                last_error = exc
                if attempt < self.retries:
                    time.sleep(0.5 * (attempt + 1))
        raise ChainUnavailable(f"appel getDiploma en échec : {last_error}")
