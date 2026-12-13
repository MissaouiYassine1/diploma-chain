import pytest

from backend.app.chain import ChainUnavailable, Web3ChainReader


def test_unreachable_node_raises_chain_unavailable():
    reader = Web3ChainReader(
        rpc_url="http://127.0.0.1:1",  # port fermé : connexion refusée
        contract_address="0x" + "1" * 40,
        timeout=1,
        retries=0,
    )
    with pytest.raises(ChainUnavailable):
        reader.get_diploma("DIP-1")


def test_missing_contract_address_raises_chain_unavailable():
    with pytest.raises(ChainUnavailable):
        Web3ChainReader(rpc_url="http://127.0.0.1:8545", contract_address="")


def test_invalid_contract_address_raises_chain_unavailable():
    with pytest.raises(ChainUnavailable):
        Web3ChainReader(rpc_url="http://127.0.0.1:8545", contract_address="pas-une-adresse")
