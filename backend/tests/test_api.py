import hashlib

import pytest
from fastapi.testclient import TestClient

from backend.app.chain import DiplomaRecord
from backend.app.main import app, get_chain_reader
from backend.tests.fakes import FakeChainReader

PDF = b"%PDF-1.4\n% contenu de test\n%%EOF"
PDF_HASH = hashlib.sha256(PDF).hexdigest()
MODIFIED_PDF = PDF.replace(b"contenu", b"contenv")

RECORDS = {
    "DIP-OK": DiplomaRecord(PDF_HASH, "0xUniA", 1700000000, False, True),
    "DIP-REVOKED": DiplomaRecord(PDF_HASH, "0xUniA", 1700000000, True, True),
    "DIP-OTHER": DiplomaRecord("c" * 64, "0xUniA", 1700000000, False, True),
}


@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()


def use_chain(reader):
    app.dependency_overrides[get_chain_reader] = lambda: reader


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_hash_of_valid_pdf(client):
    r = client.post("/api/v1/hash", files={"file": ("d.pdf", PDF, "application/pdf")})
    assert r.status_code == 200
    assert r.json() == {"sha256": PDF_HASH, "size": len(PDF)}


def test_hash_rejects_non_pdf(client):
    r = client.post("/api/v1/hash", files={"file": ("d.pdf", b"ceci n'est pas un pdf", "application/pdf")})
    assert r.status_code == 400
    assert "detail" in r.json()


def test_hash_rejects_file_over_limit(client):
    big = b"%PDF-" + b"0" * (10 * 1024 * 1024)
    r = client.post("/api/v1/hash", files={"file": ("big.pdf", big, "application/pdf")})
    assert r.status_code == 413


def test_verify_authentique(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.post("/api/v1/verify", data={"diploma_id": "DIP-OK"}, files={"file": ("d.pdf", PDF, "application/pdf")})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "authentique"
    assert body["computed_hash"] == body["onchain_hash"] == PDF_HASH


def test_verify_falsifie(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.post("/api/v1/verify", data={"diploma_id": "DIP-OK"}, files={"file": ("d.pdf", MODIFIED_PDF, "application/pdf")})
    assert r.json()["status"] == "falsifie"


def test_verify_revoque(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.post("/api/v1/verify", data={"diploma_id": "DIP-REVOKED"}, files={"file": ("d.pdf", PDF, "application/pdf")})
    assert r.json()["status"] == "revoque"
    assert r.json()["revoked"] is True


def test_verify_inconnu(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.post("/api/v1/verify", data={"diploma_id": "DIP-ABSENT"}, files={"file": ("d.pdf", PDF, "application/pdf")})
    body = r.json()
    assert body["status"] == "inconnu"
    assert body["onchain_hash"] == "" and body["issued_at"] == 0


def test_verify_rejects_empty_identifier(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.post("/api/v1/verify", data={"diploma_id": "   "}, files={"file": ("d.pdf", PDF, "application/pdf")})
    assert r.status_code == 400


def test_verify_returns_503_when_chain_unavailable(client):
    use_chain(FakeChainReader(unavailable=True))
    r = client.post("/api/v1/verify", data={"diploma_id": "DIP-OK"}, files={"file": ("d.pdf", PDF, "application/pdf")})
    assert r.status_code == 503
    assert "Blockchain inaccessible" in r.json()["detail"]


def test_get_diploma_known(client):
    use_chain(FakeChainReader(RECORDS))
    r = client.get("/api/v1/diplomas/DIP-OK")
    assert r.status_code == 200
    assert r.json()["status"] == "authentique"


def test_get_diploma_unknown_returns_404(client):
    use_chain(FakeChainReader(RECORDS))
    assert client.get("/api/v1/diplomas/DIP-ABSENT").status_code == 404


def test_get_diploma_returns_503_when_chain_unavailable(client):
    use_chain(FakeChainReader(unavailable=True))
    assert client.get("/api/v1/diplomas/DIP-OK").status_code == 503


def test_openapi_documents_routes(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/health", "/api/v1/hash", "/api/v1/verify", "/api/v1/diplomas/{diploma_id}"} <= set(paths)


def test_cors_autorise_le_frontend_local(client):
    """Le navigateur (frontend sur :3000) doit recevoir l'en-tête CORS pour appeler l'API."""
    r = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_cors_refuse_une_origine_inconnue(client):
    r = client.get("/health", headers={"Origin": "https://attaquant.example"})
    assert "access-control-allow-origin" not in r.headers


def test_cors_preflight_pour_verify(client):
    r = client.options(
        "/api/v1/verify",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"
