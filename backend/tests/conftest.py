"""Fixtures communes aux tests backend.

Docker Compose injecte RPC_URL, CONTRACT_ADDRESS, etc. dans le conteneur de test. Sans
isolation, ces valeurs fuient dans les tests unitaires, qui supposent un environnement vide.
Les tests d'intégration (marqueur `integration`) gardent au contraire l'environnement tel quel.
"""

from __future__ import annotations

import pytest

CONFIG_VARIABLES = (
    "NETWORK",
    "RPC_URL",
    "CONTRACT_ADDRESS",
    "CORS_ORIGINS",
    "MAX_UPLOAD_MB",
)


@pytest.fixture(autouse=True)
def isolated_config_env(request, monkeypatch):
    if request.node.get_closest_marker("integration"):
        return
    for name in CONFIG_VARIABLES:
        monkeypatch.delenv(name, raising=False)
