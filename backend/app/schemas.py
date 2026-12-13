from __future__ import annotations

from typing import Optional, Literal
from pydantic import BaseModel, Field, validator


# --- Schémas de requête ---

class HashRequest(BaseModel):
    """Requête pour le calcul d'empreinte SHA-256."""
    file: bytes = Field(..., description="Contenu binaire du fichier PDF")
    
    @validator("file")
    def check_pdf_magic_bytes(cls, v: bytes) -> bytes:
        """Vérifier que le fichier commence par les octets magiques %PDF-."""
        if not v.startswith(b"%PDF-"):
            raise ValueError("Fichier non valide : les octets magiques %PDF- sont introuvables")
        return v


class VerifyRequest(BaseModel):
    """Requête pour la vérification d'un diplôme."""
    diploma_id: str = Field(..., description="Identifiant pseudonymisé du diplôme")
    file: bytes = Field(..., description="Contenu binaire du fichier PDF")
    
    @validator("file")
    def check_pdf_magic_bytes(cls, v: bytes) -> bytes:
        """Vérifier que le fichier commence par les octets magiques %PDF-."""
        if not v.startswith(b"%PDF-"):
            raise ValueError("Fichier non valide : les octets magiques %PDF- sont introuvables")
        return v


class DiplomaIdRequest(BaseModel):
    """Requête pour récupérer un diplôme par identifiant."""
    diploma_id: str = Field(..., description="Identifiant pseudonymisé du diplôme")


class HealthCheck(BaseModel):
    """Réponse pour la route de santé."""
    status: Literal["ok"] = "ok"


# --- Schémas de réponse ---

class HashResponse(BaseModel):
    """Réponse du endpoint /hash."""
    sha256: str = Field(description=" empreinte SHA-256 en hexadécimal sur 64 caractères")
    size: int = Field(description="Taille du fichier en octets")


class VerifyResponse(BaseModel):
    """Réponse du endpoint /verify."""
    status: VerificationStatus
    diploma_id: str
    computed_hash: str
    onchain_hash: str
    issuer: str
    issued_at: int
    revoked: bool


class ErrorResponse(BaseModel):
    """Format d'erreur standard."""
    detail: str


# Énumération locale pour les schémas Pydantic
from enum import Enum as PyEnum


class APIVerificationStatus(PyEnum):
    """Statuts de disponibilité dans les schémas API."""
    AUTHENTIQUE = "authentique"
    FALSIFIE = "falsifié"
    REVOQUE = "révoqué"
    INCONNU = "inconnu"