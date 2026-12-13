import pytest

from backend.core.config import get_settings, NETWORK_HARDHAT, NETWORK_QUORUM, DEFAULT_NETWORK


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