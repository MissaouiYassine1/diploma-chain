"""Règles de statut d'un diplôme (ordre de priorité fixe, voir docs/contract.md)."""

from __future__ import annotations

from enum import Enum
from typing import Protocol


class VerificationStatus(str, Enum):
    """Statuts renvoyés par l'API. Les valeurs correspondent aux clés de frontend/lib/status.ts."""

    AUTHENTIQUE = "authentique"
    FALSIFIE = "falsifie"
    REVOQUE = "revoque"
    INCONNU = "inconnu"


class RecordLike(Protocol):
    document_hash: str
    revoked: bool
    exists: bool


def evaluate_status(record: RecordLike, computed_hash: str) -> VerificationStatus:
    """Détermine le statut d'un diplôme.

    1. exists == False  -> INCONNU
    2. revoked == True  -> REVOQUE (prioritaire sur le hash)
    3. hash différent   -> FALSIFIE
    4. sinon            -> AUTHENTIQUE
    """
    if not record.exists:
        return VerificationStatus.INCONNU
    if record.revoked:
        return VerificationStatus.REVOQUE
    if record.document_hash.lower() != computed_hash.lower():
        return VerificationStatus.FALSIFIE
    return VerificationStatus.AUTHENTIQUE
