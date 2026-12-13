"""Faux lecteur blockchain pour les tests unitaires (aucun réseau)."""

from __future__ import annotations

from backend.app.chain import ChainUnavailable, DiplomaRecord


class FakeChainReader:
    def __init__(self, records: dict[str, DiplomaRecord] | None = None, unavailable: bool = False):
        self.records = records or {}
        self.unavailable = unavailable

    def get_diploma(self, diploma_id: str) -> DiplomaRecord:
        if self.unavailable:
            raise ChainUnavailable("nœud simulé injoignable")
        return self.records.get(
            diploma_id,
            DiplomaRecord(document_hash="", issuer="", issued_at=0, revoked=False, exists=False),
        )
