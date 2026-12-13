import pytest

from backend.app.chain import DiplomaRecord
from backend.app.verification import VerificationStatus, evaluate_status

HASH = "a" * 64
OTHER = "b" * 64


def record(**overrides):
    values = dict(document_hash=HASH, issuer="0xUni", issued_at=1, revoked=False, exists=True)
    values.update(overrides)
    return DiplomaRecord(**values)


@pytest.mark.parametrize(
    "rec, computed, expected",
    [
        (record(), HASH, VerificationStatus.AUTHENTIQUE),
        (record(), OTHER, VerificationStatus.FALSIFIE),
        (record(revoked=True), HASH, VerificationStatus.REVOQUE),
        (record(exists=False, document_hash=""), HASH, VerificationStatus.INCONNU),
    ],
    ids=["authentique", "falsifie", "revoque", "inconnu"],
)
def test_four_statuses(rec, computed, expected):
    assert evaluate_status(rec, computed) == expected


def test_revocation_has_priority_over_hash_mismatch():
    assert evaluate_status(record(revoked=True), OTHER) == VerificationStatus.REVOQUE


def test_hash_comparison_ignores_case():
    assert evaluate_status(record(document_hash=HASH.upper()), HASH) == VerificationStatus.AUTHENTIQUE


def test_status_values_match_frontend_keys():
    assert {s.value for s in VerificationStatus} == {"authentique", "falsifie", "revoque", "inconnu"}
