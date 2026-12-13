from __future__ import annotations

from enum import Enum
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Path, Form
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette import status

from backend.app.schemas import (
    HashRequest,
    HashResponse,
    VerifyResponse,
    ErrorResponse,
    HealthCheck,
)
from backend.app.hashing import sha256_bytes
from backend.app.chain import get_chain_reader, ChainReader
from backend.core.config import settings


# Création de l'application FastAPI
app = FastAPI(
    title="DiplomaChain Backend API",
    description="API backend pour DiplomaChain - enregistrement et vérification de diplômes sur Ethereum Sepolia",
    version="0.1.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)


class VerificationStatus(str, Enum):
    """Statut de vérification d'un diplôme."""
    AUTHENTIQUE = "authentique"
    FALSIFIE = "falsifié"
    REVOQUE = "révoqué"
    INCONNU = "inconnu"


# Reconstruction du modèle VerifyResponse après définition de VerificationStatus
VerifyResponse.model_rebuild()


@app.get("/health", response_model=HealthCheck, summary="Vérifier l'état du service")
async def health_check() -> HealthCheck:
    """Route de santé basique.
    
    Returns:
        Statut "ok" si le service répond.
    """
    return HealthCheck(status="ok")


@app.post(
    "/api/v1/hash",
    response_model=HashResponse,
    responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}},
    summary="Calculer l'empreinte SHA-256 d'un PDF",
)
async def compute_hash(
    file: UploadFile = File(..., description="Fichier PDF à hacher"),
) -> HashResponse:
    """Calculer le hash SHA-256 d'un fichier PDF téléchargé.
    
    Valide le type de fichier (doit commencer par %PDF-) et la taille (max 10 Mo).
    
    Args:
        file: Fichier PDF uploadé.
        
    Returns:
        L'empreinte SHA-256 et la taille du fichier.
        
    Raises:
        HTTP 400: Si le fichier n'est pas un PDF valide.
        HTTP 413: Si le fichier dépasse 10 Mo.
    """
    # Lire le contenu du fichier
    content = await file.read()
    
    # Vérifier la taille (10 Mo maximum)
    max_size = 10 * 1024 * 1024  # 10 Mo
    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Fichier trop volumineux : {len(content)} octets (maximum 10 Mo)",
        )
    
    # Vérifier les octets magiques %PDF-
    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Fichier non valide : les octets magiques %PDF- sont introuvables",
        )
    
    # Calculer le hash SHA-256
    sha256_hash = sha256_bytes(content)
    size = len(content)
    
    return HashResponse(sha256=sha256_hash, size=size)


@app.post(
    "/api/v1/verify",
    response_model=VerifyResponse,
    responses={
        400: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Vérifier l'authenticité d'un diplôme",
)
async def verify_diploma(
    diploma_id: str = Form(..., description="Identifiant pseudonymisé du diplôme"),
    file: UploadFile = File(..., description="Fichier PDF à vérifier"),
    chain_reader_chain: ChainReader = Depends(get_chain_reader),
) -> VerifyResponse:
    """Vérifier l'authenticité d'un diplôme.
    
    Valide le fichier PDF, calcule son hash, le compare avec le hash stocké
    sur la blockchain, et détermine le statut du diplôme.
    
    Args:
        diploma_id: Identifiant pseudonymisé du diplôme.
        file: Fichier PDF à vérifier.
        chain_reader_chain: Lecteur blockchain (injecté dépendance).
        
    Returns:
        Le statut de vérification et les détails du diplôme.
        
    Raises:
        HTTP 400: Si les entrées sont invalides.
        HTTP 503: Si la blockchain est inaccessible.
    """
    # Lire le contenu du fichier
    content = await file.read()
    
    # Vérifier la taille
    max_size = 10 * 1024 * 1024  # 10 Mo
    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Fichier trop volumineux : {len(content)} octets (maximum 10 Mo)",
        )
    
    # Calculer le hash du fichier téléchargé
    computed_hash = sha256_bytes(content)
    
    # Récupérer le diplôme depuis la blockchain
    try:
        record = chain_reader_chain.get_diploma(diploma_id)
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Blockchain inaccessible : {str(e)}",
        )
    
    if record is None:
        # Diplôme inconnu sur la blockchain
        return VerifyResponse(
            status=VerificationStatus.INCONNU,
            diploma_id=diploma_id,
            computed_hash=computed_hash,
            onchain_hash="",
            issuer="",
            issued_at=0,
            revoked=False,
        )
    
    # Appliquer les règles de vérification
    status = verify(record, computed_hash)
    
    return VerifyResponse(
        status=status,
        diploma_id=diploma_id,
        computed_hash=computed_hash,
        onchain_hash=record.document_hash,
        issuer=record.issuer,
        issued_at=record.issued_at,
        revoked=record.revoked,
    )


@app.get(
    "/api/v1/diplomas/{diploma_id}",
    responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    summary="Récupérer les informations d'un diplôme",
)
async def get_diploma(
    diploma_id: str = Path(..., description="Identifiant pseudonymisé du diplôme"),
    chain_reader_chain: ChainReader = Depends(get_chain_reader),
) -> VerifyResponse:
    """Récupérer les informations d'un diplôme depuis la blockchain.
    
    Args:
        diploma_id: Identifiant pseudonymisé du diplôme.
        chain_reader_chain: Lecteur blockchain (injecté dépendance).
        
    Returns:
        Les informations du diplôme ou une erreur 404 si inconnu.
        
    Raises:
        HTTP 404: Si le diplôme n'existe pas sur la blockchain.
        HTTP 503: Si la blockchain est inaccessible.
    """
    try:
        record = chain_reader_chain.get_diploma(diploma_id)
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Blockchain inaccessible : {str(e)}",
        )
    
    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"Diplôme inconnu : {diploma_id}",
        )
    
    # Retourner un statut par défaut "authentique" pour la lecture seule
    # (sans fichier PDF à vérifier, on considère que le hash est identique)
    return VerifyResponse(
        status=VerificationStatus.AUTHENTIQUE,
        diploma_id=diploma_id,
        computed_hash=record.document_hash,
        onchain_hash=record.document_hash,
        issuer=record.issuer,
        issued_at=record.issued_at,
        revoked=record.revoked,
    )


def verify(record: object, computed_hash: str) -> VerificationStatus:
    """Déterminer le statut de vérification d'un diplôme.
    
    Applique les règles de statut suivantes (ordre de priorité) :
    
    1. Si `record.exists == False` → **INCONNU** (diplôme jamais enregistré)
    2. Si `record.revoked == True` → **REVOQUÉ** (prioritaire sur le reste)
    3. Si le hash calculé ≠ hash stocké sur chaîne → **FALSIFIÉ**
    4. Sinon → **AUTHENTIQUE**
    
    Args:
        record: Objet DiplomaRecord contenant les informations de la blockchain.
        computed_hash: SHA-256 du PDF calculé par le backend.
    
    Returns:
        Statut de vérification enuméré.
    """
    # Règle 1 : diplôme inconnu
    if not record.exists:
        return VerificationStatus.INCONNU
    
    # Règle 2 : diplôme révoqué (prioritaire)
    if record.revoked:
        return VerificationStatus.REVOQUE
    
    # Règle 3 : hash différent = falsifié
    if record.document_hash != computed_hash:
        return VerificationStatus.FALSIFIE
    
    # Règle 4 : correspondance = authentique
    return VerificationStatus.AUTHENTIQUE