from agents.common.logging_utils import read_events
from agents.defender import actions
from agents.defender.agent import defender_node


def test_action_functions_dry_run():
    state = actions.restart_node("quorum-node-0", dry_run=True)
    assert state["action"] == "restart_node_initiated" and state["success"] is True
    state = actions.enable_rate_limit("http://127.0.0.1:20000", dry_run=True)
    assert state["action"] == "rate_limit_enabled" and state["success"] is True
    state = actions.confirm_access_control({"x": 1})
    assert state["action"] == "access_control_confirmed"


def test_real_rate_limit_is_declared_unimplemented():
    state = actions.enable_rate_limit("http://127.0.0.1:20000", dry_run=False)
    assert state["success"] is False
    assert state["details"]["error"] == "real_mode_not_implemented"


def test_defender_responds_to_successful_flood():
    attack = {"scenario": "rpc_flood", "success": True, "target": "http://127.0.0.1:20000", "end_time": 0, "iteration": 0}
    update = defender_node({"attack_history": [attack], "alerts": [], "iteration": 1, "execute": False})
    entry = update["defense_history"][0]
    assert entry["trigger"] == "rpc_flood"
    assert entry["action"] == "rate_limit_enabled"
    assert entry["detection_latency_ms"] > 0
    assert update["last_actor"] == "defender"


def test_defender_restarts_node_on_alert():
    alert = {"node_index": 2, "rpc_url": "http://127.0.0.1:20004", "status": "down"}
    update = defender_node({"attack_history": [], "alerts": [alert], "iteration": 1, "execute": False})
    entry = update["defense_history"][0]
    assert entry["trigger"] == "node_down"
    assert entry["action"] == "restart_node_initiated"
    assert entry["detection_latency_ms"] == 0.0


def test_defender_logs_actions():
    defender_node({"attack_history": [], "alerts": [], "iteration": 0, "execute": False})
    assert any(e["event_type"].startswith("defender.action") for e in read_events())
