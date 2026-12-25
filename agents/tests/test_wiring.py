"""Les variantes d'acteurs LLM sont branchées dans le graphe, et les règles sont exposées."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from agents.defender import actions
from agents.defender.agent import rule_decision
from agents.graph.build_graph import build_agent_graph, build_graph
from agents.graph.llm import DryRunLLM
from agents.orchestrator import Orchestrator

DEAD = ["http://127.0.0.1:1", "http://127.0.0.1:2"]


def _initial(max_iterations, targets=DEAD):
    return {
        "iteration": 0,
        "max_iterations": max_iterations,
        "targets": targets,
        "execute": False,
        "failure_counts": {},
        "attack_history": [],
        "defense_history": [],
        "decisions": [],
        "alerts": [],
        "latest_metrics": [],
        "last_actor": "",
        "next_actor": "attacker",
    }


def _invoke(graph, max_iterations, thread):
    return graph.invoke(_initial(max_iterations), config={"configurable": {"thread_id": thread}})


class TestAttaquantLLMDansLeGraphe:
    def test_variante_llm_agit_via_le_llm(self):
        result = _invoke(build_agent_graph("llm", llm=DryRunLLM()), 4, "llm-1")
        attacks = result["attack_history"]
        assert attacks, "l'attaquant LLM doit agir"
        assert all(a["decided_by"] == "llm" for a in attacks)
        assert {a["scenario"] for a in attacks} <= {
            "rpc_flood", "invalid_tx_spam", "unauthorized_issue", "peer_isolation"
        }

    def test_variante_llm_defenseur_decide_via_le_llm(self):
        result = _invoke(build_agent_graph("llm", llm=DryRunLLM()), 6, "llm-2")
        defenses = result["defense_history"]
        assert defenses, "le défenseur LLM doit réagir aux alertes"
        assert all(d["decided_by"] == "llm" for d in defenses)
        assert all(d["llm_action"] in actions.AUTHORIZED_ACTIONS for d in defenses)

    def test_variante_rules_reste_sans_llm(self):
        result = _invoke(build_agent_graph("rules"), 4, "rules-1")
        assert all(a.get("decided_by", "rules") == "rules" for a in result["attack_history"])
        assert all(d.get("decided_by", "rules") == "rules" for d in result["defense_history"])

    def test_reponse_llm_invalide_ne_fait_pas_planter_le_graphe(self):
        bad = MagicMock()
        bad.invoke = MagicMock(return_value=MagicMock(content="pas un scénario"))
        result = _invoke(build_agent_graph("llm", llm=bad), 4, "llm-bad")
        assert result["next_actor"] == "end"
        assert result["attack_history"]
        assert all(a["success"] is False and a["error"] for a in result["attack_history"])

    def test_build_graph_variante_llm_expose_le_graphe(self, monkeypatch):
        monkeypatch.setattr("agents.graph.build_graph.get_llm", lambda **_: DryRunLLM())
        description = build_graph(variant="llm")
        assert description["controller"] == "llm_driven"
        result = _invoke(description["graph"], 3, "llm-desc")
        assert all(a["decided_by"] == "llm" for a in result["attack_history"])

    def test_build_graph_sans_argument_reste_compile(self):
        result = _invoke(build_graph(), 2, "default")
        assert result["next_actor"] == "end"

    def test_variante_invalide(self):
        with pytest.raises(ValueError):
            build_agent_graph("autre")


class TestOrchestrateurVariante:
    def test_orchestrateur_archive_la_variante(self, monkeypatch):
        monkeypatch.setattr("agents.graph.build_graph.get_llm", lambda **_: DryRunLLM())
        summary = Orchestrator(
            max_iterations=3, execute=False, urls=DEAD, run_id="llm-run", variant="llm"
        ).run()
        assert summary["variant"] == "llm"
        assert summary["success"] is True
        assert summary["attacks"] > 0


class TestReglesDefenseur:
    @pytest.mark.parametrize(
        ("alerts", "attack", "expected"),
        [
            ([{"node_index": 0}], None, ("node_down", "restart_node")),
            ([], {"scenario": "rpc_flood", "success": True}, ("rpc_flood", "enable_rate_limit")),
            ([], {"scenario": "invalid_tx_spam", "success": True}, ("invalid_tx_spam", "enable_rate_limit")),
            ([], {"scenario": "peer_isolation", "success": True}, ("peer_isolation", "restart_node")),
            ([], {"scenario": "unauthorized_issue", "success": True}, ("unauthorized_issue", "confirm_access_control")),
            ([], {"scenario": "rpc_flood", "success": False}, ("routine", "confirm_access_control")),
            ([], None, ("routine", "confirm_access_control")),
        ],
    )
    def test_table_de_decision(self, alerts, attack, expected):
        assert rule_decision(alerts, attack) == expected

    def test_limitation_debit_declaree_dans_le_journal(self):
        state = actions.enable_rate_limit("http://127.0.0.1:20000", dry_run=True)
        assert "limitation" in state["details"]
        assert "simulée" in actions.RATE_LIMIT_LIMITATION or "enregistrée" in actions.RATE_LIMIT_LIMITATION
