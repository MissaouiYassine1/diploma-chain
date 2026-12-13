"""Schémas des réponses de l'API (documentés dans la page /docs)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from backend.app.verification import VerificationStatus


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class HashResponse(BaseModel):
    sha256: str = Field(description="Empreinte SHA-256 en hexadécimal (64 caractères)")
    size: int = Field(description="Taille du fichier en octets")


class VerifyResponse(BaseModel):
    status: VerificationStatus = Field(description="Statut : authentique, falsifie, revoque ou inconnu")
    diploma_id: str
    computed_hash: str = Field(description="SHA-256 du PDF fourni (vide si aucun PDF)")
    onchain_hash: str = Field(description="SHA-256 enregistré sur la blockchain (vide si inconnu)")
    issuer: str = Field(description="Adresse de l'université émettrice (vide si inconnu)")
    issued_at: int = Field(description="Date d'émission en timestamp Unix (0 si inconnu)")
    revoked: bool


class ErrorResponse(BaseModel):
    detail: str
