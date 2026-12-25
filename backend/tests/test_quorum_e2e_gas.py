"""Mesure du gas dans le scénario Quorum : chaque transaction doit rapporter son gas consommé."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "quorum_e2e.py"


@pytest.fixture(scope="module")
def e2e():
    sys.path.insert(0, str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("quorum_e2e", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _fake_w3(gas_used: int, price: int = 1_000_000_000):
    w3 = MagicMock()
    w3.eth.get_transaction_count.return_value = 0
    w3.eth.get_block.return_value = {"baseFeePerGas": 1_000_000_000}
    w3.eth.send_raw_transaction.return_value = bytes.fromhex("ab" * 32)
    w3.eth.wait_for_transaction_receipt.return_value = {
        "status": 1,
        "gasUsed": gas_used,
        "effectiveGasPrice": price,
    }
    return w3


def test_send_renvoie_le_gas_consomme(e2e):
    account = MagicMock()
    contract = MagicMock()
    result = e2e.send(_fake_w3(gas_used=84_321), contract, account, "issueDiploma", "DIP-1", b"\x01" * 32)
    assert result["gas_used"] == 84_321
    assert result["gas_limit"] == e2e.GAS_LIMIT
    assert result["cost_wei"] == 84_321 * 1_000_000_000
    assert result["tx_hash"] == "ab" * 32
    assert {"send_ms", "mined_ms"} <= result.keys()


def test_send_echoue_si_transaction_revert(e2e):
    w3 = _fake_w3(gas_used=21_000)
    w3.eth.wait_for_transaction_receipt.return_value = {"status": 0, "gasUsed": 21_000}
    with pytest.raises(RuntimeError):
        e2e.send(w3, MagicMock(), MagicMock(), "revokeDiploma", "DIP-1")


def test_gas_summary(e2e):
    stats = e2e.gas_summary([{"gas_used": 100}, {"gas_used": 300}])
    assert stats == {"count": 2, "min": 100, "mean": 200.0, "max": 300}
    assert e2e.gas_summary([]) == {"count": 0, "min": 0, "mean": 0.0, "max": 0}
