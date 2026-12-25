"""API FastAPI de DiplomaChain.

Routes :
- GET  /health
- POST /api/v1/hash      : empreinte SHA-256 d'un PDF
- POST /api/v1/verify    : statut d'un diplôme à partir d'un PDF et d'un identifiant
- GET  /api/v1/diplomas/{diploma_id} : lecture du registre

Documentation interactive : /docs (Swagger) et /openapi.json.
"""

from __future__ import annotations

from fastapi import (
    Depends,
    FastAPI,
    File,
    Form,
    HTTPException,
    Path,
    Request,
    UploadFile,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.chain import ChainReader, ChainUnavailable, Web3ChainReader
from backend.app.hashing import sha256_bytes
from backend.app.schemas import (
    ErrorResponse,
    HashResponse,
    HealthResponse,
    VerifyResponse,
)
from backend.app.verification import evaluate_status
from backend.core.config import get_settings

MAX_DIPLOMA_ID_LENGTH = 100

app = FastAPI(
    title="DiplomaChain Backend API",
    description="Calcul d'empreintes SHA-256 de diplômes PDF et vérification sur Ethereum (Sepolia ou Hardhat local).",
    version="0.1.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)


# Le frontend (autre origine que l'API) doit pouvoir appeler l'API depuis le navigateur.
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.exception_handler(ChainUnavailable)
async def chain_unavailable_handler(request: Request, exc: ChainUnavailable) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": f"Blockchain inaccessible : {exc}"})


def get_chain_reader() -> ChainReader:
    """Fournit le lecteur blockchain. Remplacé par un faux lecteur dans les tests."""
    settings = get_settings()
    return Web3ChainReader(
        rpc_url=settings.rpc_url,
        contract_address=settings.contract_address,
        timeout=settings.rpc_timeout,
        retries=settings.rpc_retries,
    )


async def read_pdf(file: UploadFile) -> bytes:
    """Lit un PDF en mémoire, en vérifiant la taille puis les octets magiques %PDF-."""
    limit = get_settings().max_upload_bytes
    content = await file.read(limit + 1)  # on ne lit jamais plus que la limite + 1 octet
    if len(content) > limit:
        raise HTTPException(
            status_code=413,
            detail=f"Fichier trop volumineux (maximum {limit // (1024 * 1024)} Mo)",
        )
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Fichier non valide : ce n'est pas un PDF")
    return content


@app.get("/health", response_model=HealthResponse, summary="Vérifier l'état du service")
async def health() -> HealthResponse:
    return HealthResponse()


@app.post(
    "/api/v1/hash",
    response_model=HashResponse,
    responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}},
    summary="Calculer l'empreinte SHA-256 d'un PDF",
)
async def compute_hash(file: UploadFile = File(..., description="Fichier PDF")) -> HashResponse:
    content = await read_pdf(file)
    return HashResponse(sha256=sha256_bytes(content), size=len(content))


@app.post(
    "/api/v1/verify",
    response_model=VerifyResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Vérifier l'authenticité d'un diplôme",
)
async def verify_diploma(
    diploma_id: str = Form(..., description="Identifiant pseudonymisé, par exemple DIP-2026-0001"),
    file: UploadFile = File(..., description="Fichier PDF à vérifier"),
    reader: ChainReader = Depends(get_chain_reader),
) -> VerifyResponse:
    diploma_id = diploma_id.strip()
    if not diploma_id or len(diploma_id) > MAX_DIPLOMA_ID_LENGTH:
        raise HTTPException(status_code=400, detail="Identifiant de diplôme invalide")

    content = await read_pdf(file)
    computed_hash = sha256_bytes(content)
    record = reader.get_diploma(diploma_id)  # lève ChainUnavailable -> 503
    status = evaluate_status(record, computed_hash)

    if not record.exists:
        return VerifyResponse(
            status=status, diploma_id=diploma_id, computed_hash=computed_hash,
            onchain_hash="", issuer="", issued_at=0, revoked=False,
        )
    return VerifyResponse(
        status=status, diploma_id=diploma_id, computed_hash=computed_hash,
        onchain_hash=record.document_hash, issuer=record.issuer,
        issued_at=record.issued_at, revoked=record.revoked,
    )


@app.get(
    "/api/v1/diplomas/{diploma_id}",
    response_model=VerifyResponse,
    responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    summary="Lire un diplôme enregistré sur la blockchain",
)
async def get_diploma(
    diploma_id: str = Path(..., description="Identifiant pseudonymisé du diplôme"),
    reader: ChainReader = Depends(get_chain_reader),
) -> VerifyResponse:
    record = reader.get_diploma(diploma_id)  # lève ChainUnavailable -> 503
    if not record.exists:
        raise HTTPException(status_code=404, detail=f"Diplôme inconnu : {diploma_id}")
    # Sans PDF à comparer, le statut ne peut être que AUTHENTIQUE ou REVOQUE.
    status = evaluate_status(record, record.document_hash)
    return VerifyResponse(
        status=status, diploma_id=diploma_id, computed_hash=record.document_hash,
        onchain_hash=record.document_hash, issuer=record.issuer,
        issued_at=record.issued_at, revoked=record.revoked,
    )
