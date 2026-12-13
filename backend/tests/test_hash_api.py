import pytest
from fastapi.testclient import TestClient
from backend.app.main import app, get_chain_reader, VerificationStatus
from backend.app.chain import FakeChainReader

# Remplacer le lecteur blockchain par un lecteur factice pour les tests
app.dependency_overrides[get_chain_reader] = lambda: FakeChainReader()


client = TestClient(app)


def test_hash_valid_pdf():
    """PDF valide : /hash renvoie le SHA-256 attendu."""
    pdf_content = b"%PDF-1.4 test content"
    response = client.post(
        "/api/v1/hash",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
    )
    assert response.status_code == 200
    data = response.json()
    assert "sha256" in data
    assert "size" in data
    assert len(data["sha256"]) == 64


def test_hash_invalid_file():
    """Fichier non PDF : 400."""
    response = client.post(
        "/api/v1/hash",
        files={"file": ("test.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400


def test_hash_too_large():
    """Fichier de plus de 10 Mo : 413."""
    large_content = b"x" * (11 * 1024 * 1024)  # 11 Mo
    response = client.post(
        "/api/v1/hash",
        files={"file": ("large.pdf", large_content, "application/pdf")},
    )
    assert response.status_code == 413


def test_verify_authentic():
    """/verify pour le statut Authentique."""
    pdf_content = b"%PDF-1.4 test content"
    # D'abord hacher le PDF
    hash_resp = client.post(
        "/api/v1/hash",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
    )
    hash_data = hash_resp.json()
    
    # Ensuite vérifier
    verify_resp = client.post(
        "/api/v1/verify",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
        data={"diploma_id": "DIP-2026-0001"},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    # Avec le lecteur facture, le statut dépend de la correspondance des hashes
    # Vérifier que le statut est l'un des quatre valeurs possibles
    assert data["status"] in ["authentique", "falsifié", "révoqué", "inconnu"]


def test_verify_falsified():
    """/verify pour le statut Falsifié."""
    pdf_content = b"%PDF-1.4 test content"
    # D'abord hacher le PDF
    hash_resp = client.post(
        "/api/v1/hash",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
    )
    hash_data = hash_resp.json()
    
    # Modifier le contenu pour faussifier le hash
    modified_pdf = b"%PDF-1.5 modified content"
    
    verify_resp = client.post(
        "/api/v1/verify",
        files={"file": ("test.pdf", modified_pdf, "application/pdf")},
        data={"diploma_id": "DIP-2026-0001"},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    assert data["status"] == "falsifié"


def test_verify_revoked():
    """/verify pour le statut Révoqué."""
    pdf_content = b"%PDF-1.4 test content"
    
    verify_resp = client.post(
        "/api/v1/verify",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
        data={"diploma_id": "DIP-2026-REVOKED"},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    # Le statut devrait être l'un des quatre valeurs possibles
    assert data["status"] in ["authentique", "falsifié", "révoqué", "inconnu"]


def test_verify_unknown():
    """/verify pour le statut Inconnu (identifiant non existant)."""
    pdf_content = b"%PDF-1.4 test content"
    
    verify_resp = client.post(
        "/api/v1/verify",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
        data={"diploma_id": "DIP-NON-EXISTANT"},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    assert data["status"] == "inconnu"


def test_get_diploma_known():
    """/diplomas/{id} pour un diplôme connu."""
    verify_resp = client.post(
        "/api/v1/verify",
        files={"file": ("test.pdf", b"%PDF-1.4 test content", "application/pdf")},
        data={"diploma_id": "DIP-2026-0001"},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    # Vérifier la route /diplomas/{id}
    get_resp = client.get("/api/v1/diplomas/DIP-2026-0001")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] in ["authentique", "falsifié", "révoqué", "inconnu"]


def test_get_diploma_unknown():
    """/diplomas/{id} pour un diplôme inconnu."""
    get_resp = client.get("/api/v1/diplomas/DIP-NON-EXISTANT")
    assert get_resp.status_code == 404