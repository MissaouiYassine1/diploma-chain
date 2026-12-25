"""Tests for the LLM vs rules benchmark script (offline dry_run only)."""

from __future__ import annotations

import pytest

from agents.attacker.llm_agent import PRIMITIVE_BY_SCENARIO, SCENARIOS
from agents.benchmark.compare_llm import (
    compare,
    ensure_local_target,
    run_attack,
    run_decision,
)
from agents.defender.agent import rule_decision


def _decisions(result):
    return [(r["variant"], r["target_scenario"], r["decision"], r["success"]) for r in result["runs_detail"]]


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

        # Les durées mesurées varient d'un run à l'autre : on compare les décisions et les taux.
        second = compare(runs=2, dry_run=True)
        assert _decisions(second) == _decisions(result)
        for variant in ("rules", "llm"):
            for key in ("success_rate", "valid_response_rate", "reproducibility"):
                assert second["results"][variant]["aggregate"][key] == result["results"][variant]["aggregate"][key]

    def test_runs_invalide(self):
        with pytest.raises(ValueError):
            compare(runs=0, dry_run=True)


class TestMemesAttaques:
    """Le banc évalue les deux variantes sur la même attaque, réellement décidée par les règles."""

    def test_reference_est_la_decision_du_vrai_defenseur(self):
        """La référence de chaque scénario est celle de rule_decision, pas une table écrite à la main."""
        expected = {
            "RPC flood": "enable_rate_limit",
            "spam de transactions invalides": "enable_rate_limit",
            "émission non autorisée": "confirm_access_control",
            "isolement de pair": "restart_node",
        }
        for label in SCENARIOS:
            attack = run_attack(label, "http://127.0.0.1:20000", execute=False)
            record = run_decision(label, "rules", attack)
            assert record["reference_action"] == expected[label]
            assert record["reference_action"] == rule_decision([], attack)[1]
            assert record["success"] is True

    def test_attaque_partagee_entre_les_variantes(self):
        result = compare(runs=2, dry_run=True)
        by_run = {}
        for record in result["runs_detail"]:
            by_run.setdefault((record["target_scenario"]), set()).add(record["attack"]["scenario"])
        for label, primitives in by_run.items():
            assert primitives == {PRIMITIVE_BY_SCENARIO[label]}

    def test_attaques_simulees_par_defaut(self):
        result = compare(runs=1, dry_run=True)
        assert result["attack_mode"] == "dry_run"
        assert all(r["attack"]["mode"] == "dry_run" for r in result["runs_detail"])

    def test_cible_distante_refusee(self):
        with pytest.raises(ValueError, match="Cible refusée"):
            compare(runs=1, dry_run=True, target="http://10.0.0.5:8545")

    def test_llm_invalide_compte_comme_echec_sans_exception(self):
        from unittest.mock import MagicMock

        bad = MagicMock()
        bad.invoke = MagicMock(return_value=MagicMock(content="n'importe quoi"))
        attack = run_attack("RPC flood", "http://127.0.0.1:20000", execute=False)
        record = run_decision("RPC flood", "llm", attack, llm=bad)
        assert record["valid_response"] is False
        assert record["success"] is False
        assert record["error"]
