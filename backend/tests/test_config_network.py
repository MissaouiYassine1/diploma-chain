
from backend.core.config import DEFAULT_NETWORK, NETWORK_HARDHAT, NETWORK_QUORUM, get_settings


def test_default_network_is_hardhat():
    """Défaut : NETWORK=hardhat."""
    settings = get_settings()
    assert settings.network == DEFAULT_NETWORK


def test_default_rpc_url_is_hardhat():
    """Par défaut, l'URL RPC est celle de Hardhat."""
    settings = get_settings()
    assert settings.rpc_url == "http://127.0.0.1:8545"


def test_network_quorum_selects_correct_rpc():
    """Quand NETWORK=quorum, l'URL RPC change."""
    import os
    os.environ["NETWORK"] = NETWORK_QUORUM
    try:
        settings = get_settings()
        assert settings.network == NETWORK_QUORUM
        assert settings.rpc_url == "http://127.0.0.1:20000"
    finally:
        os.environ.pop("NETWORK", None)


def test_network_invalid_falls_back_to_hardhat():
    """NETWORK invalide retombe sur le default (hardhat)."""
    import os
    os.environ["NETWORK"] = "invalid"
    try:
        settings = get_settings()
        assert settings.network == DEFAULT_NETWORK
    finally:
        os.environ.pop("NETWORK", None)


def test_contract_address_quorum():
    """NETWORK=quorum doit avoir une adresse de contrat vide (non déployé en CI)."""
    import os
    os.environ["NETWORK"] = NETWORK_QUORUM
    try:
        settings = get_settings()
        assert settings.contract_address == ""
    finally:
        os.environ.pop("NETWORK", None)


def test_contract_address_hardhat():
    """NETWORK=hardhat doit avoir une adresse de contrat par défaut."""
    import os
    os.environ["NETWORK"] = NETWORK_HARDHAT
    try:
        settings = get_settings()
        # L'adresse par défaut correspond au déploiement local Hardhat
        assert settings.contract_address != ""
    finally:
        os.environ.pop("NETWORK", None)


def test_contract_address_hardhat_is_fresh_node_address(monkeypatch):
    """Nœud Hardhat vierge : le premier contrat du compte n°0 est 0x5FbD…aa3, pas 0x0165…"""
    monkeypatch.delenv("CONTRACT_ADDRESS", raising=False)
    monkeypatch.setenv("NETWORK", NETWORK_HARDHAT)
    assert get_settings().contract_address == "0x5FbDB2315678afecb367f032d93F642f64180aa3"


def test_cors_origins_default_to_local_frontend(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    assert get_settings().cors_origins == ("http://localhost:3000", "http://127.0.0.1:3000")


def test_cors_origins_parsed_from_env(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", " https://a.example , https://b.example,, ")
    assert get_settings().cors_origins == ("https://a.example", "https://b.example")
