"""Fixtures communes : chaque test écrit ses données dans un dossier temporaire."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTS_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.delenv("AGENTS_NODE_URLS", raising=False)
    monkeypatch.delenv("AGENTS_USE_LLM", raising=False)
    return tmp_path / "data"
