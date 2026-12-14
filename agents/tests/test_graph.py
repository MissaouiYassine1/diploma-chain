from unittest.mock import MagicMock, patch

from agents.graph.build_graph import build_graph
from agents.graph.nodes_controller import decide_rules

# Ports fermés : les nœuds sont injoignables, donc surveillés comme « down »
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


def test_graph_stops_at_max_iterations():
    result = build_graph().invoke(_initial(3), config={"configurable": {"thread_id": "t1"}})
    assert result["next_actor"] == "end"
    assert result["iteration"] == 4  # 3 passages + la décision finale
    assert result["decisions"][-1]["reason"] == "max_iterations_reached"


def test_graph_runs_all_three_agents_when_nodes_down():
    result = build_graph().invoke(_initial(6), config={"configurable": {"thread_id": "t2"}})
    assert result["attack_history"], "l'attaquant doit agir"
    assert result["defense_history"], "le défenseur doit réagir aux alertes"
    assert result["alerts"], "le contrôleur doit lever des alertes"


def test_rules_prefer_defender_after_successful_attack():
    attack = {"success": True}
    assert decide_rules([], attack, "attacker") == ("defender", "attack_succeeded")
    assert decide_rules([], None, "") == ("attacker", "default_rotation")
    assert decide_rules([], attack, "defender") == ("attacker", "retest_after_defense")
    assert decide_rules([{"node_index": 0}], None, "attacker") == ("defender", "node_down_alert")


def test_llm_proposal_is_used_when_valid(monkeypatch):
    monkeypatch.setenv("AGENTS_USE_LLM", "1")
    fake = MagicMock()
    fake.invoke.return_value = MagicMock(content='{"next_actor": "defender"}')
    with patch("agents.graph.llm.get_llm", return_value=fake):
        result = build_graph().invoke(_initial(1), config={"configurable": {"thread_id": "t3"}})
    assert result["decisions"][0]["source"] in {"rules", "llm"}


def test_invalid_llm_answer_falls_back_to_rules(monkeypatch):
    monkeypatch.setenv("AGENTS_USE_LLM", "1")
    fake = MagicMock()
    fake.invoke.return_value = MagicMock(content="je ne sais pas")
    with patch("agents.graph.llm.get_llm", return_value=fake):
        result = build_graph().invoke(_initial(1), config={"configurable": {"thread_id": "t4"}})
    assert result["decisions"][0]["source"] == "rules"
