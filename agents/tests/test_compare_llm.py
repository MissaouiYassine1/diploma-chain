"""Tests for the LLM vs rules benchmark script (offline dry_run only)."""

from __future__ import annotations

import pytest

from agents.benchmark.compare_llm import compare, ensure_local_target


class TestLocalTargetGuard:
    """The benchmark must refuse any non-local target."""

    def test_refuse_cible_distante(self):
        with pytest.raises(ValueError, match="Cible refusée"):
            ensure_local_target("http://192.168.1.10:11434")
        with pytest.raises(ValueError, match="Cible refusée"):
            ensure_local_target("https://example.com")

    def test_accepte_cible_locale(self):
        assert ensure_local_target("http://127.0.0.1:11434") == (
            "http://127.0.0.1:11434"
        )
        assert ensure_local_target("http://localhost:11434") == (
            "http://localhost:11434"
        )


class TestDryRunCompare:
    """Dry-run comparison runs offline and is deterministic."""

    def test_dry_run_structure_et_determinisme(self):
        result = compare(runs=2, dry_run=True)
        assert result["dry_run"] is True
        assert result["mode"] == "dry_run"
        assert result["runs"] == 2
        assert result["results"]["rules"]["aggregate"]["success_rate"] == 1.0
        assert result["results"]["llm"]["aggregate"]["valid_response_rate"] == 1.0
        assert len(result["runs_detail"]) == 2 * len(result["scenarios"]) * 2

        second = compare(runs=2, dry_run=True)
        assert second["results"] == result["results"]

    def test_runs_invalide(self):
        with pytest.raises(ValueError):
            compare(runs=0, dry_run=True)
