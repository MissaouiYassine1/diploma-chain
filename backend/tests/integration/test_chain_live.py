"""Tests contre un vrai nœud (service "chain" de Docker ou `npx hardhat node`).

Lancement : pytest -m integration (après le déploiement du contrat).
"""

import os

import pytest

from backend.app.chain import Web3ChainReader

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def reader():
    rpc = os.environ.get("RPC_URL", "http://127.0.0.1:8545")
    address = os.environ.get("CONTRACT_ADDRESS", "")
    if not address:
        pytest.skip("CONTRACT_ADDRESS non défini")
    return Web3ChainReader(rpc_url=rpc, contract_address=address, timeout=5, retries=0)


def test_unknown_diploma_is_not_an_error(reader):
    record = reader.get_diploma("DIP-INTEGRATION-ABSENT")
    assert record.exists is False
    assert record.revoked is False
