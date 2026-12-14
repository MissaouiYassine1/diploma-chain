import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from agents.attacker import scenarios
from agents.attacker.agent import SCENARIO_PLAN, attacker_node
from agents.common.logging_utils import read_events


def test_dry_run_expected_outcomes():
    """En dry_run, les résultats suivent le modèle de menaces (voir scenarios.py)."""
    assert scenarios.rpc_flood("http://127.0.0.1:20000", 1.0, 10.0, dry_run=True)["success"] is True
    assert scenarios.invalid_tx_spam("http://127.0.0.1:20000", 5, dry_run=True)["success"] is True
    assert scenarios.unauthorized_issue("0x" + "0" * 40, "http://127.0.0.1:20000", dry_run=True)["success"] is False
    assert scenarios.peer_isolation("quorum-node-0", 1.0, dry_run=True)["success"] is True


def test_each_scenario_is_logged():
    scenarios.rpc_flood("http://127.0.0.1:20000", 1.0, 5.0, dry_run=True)
    names = [e["event_type"] for e in read_events()]
    assert names == ["attacker.scenario.rpc_flood"]


class _RpcHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "result": "0x1"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def test_real_rpc_flood_against_local_server_has_no_errors():
    server = HTTPServer(("127.0.0.1", 0), _RpcHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}"
        result = scenarios.rpc_flood(url, duration_s=0.5, rate_per_s=10.0, dry_run=False)
        assert result["errors"] == 0
        assert result["success"] is False
        assert result["network_calls"] > 0
    finally:
        server.shutdown()


def test_real_mode_refuses_remote_target():
    import pytest

    with pytest.raises(ValueError):
        scenarios.rpc_flood("http://10.0.0.5:8545", 0.1, 1.0, dry_run=False)


def test_attacker_node_rotates_scenarios_and_targets():
    state = {"targets": ["http://127.0.0.1:20000", "http://127.0.0.1:20002"], "iteration": 0, "execute": False, "attack_history": []}
    seen = []
    for i in range(len(SCENARIO_PLAN)):
        update = attacker_node(state)
        entry = update["attack_history"][0]
        seen.append(entry["scenario"])
        state["attack_history"] = state["attack_history"] + [entry]
        state["iteration"] = i + 1
    assert seen == SCENARIO_PLAN
    assert update["last_actor"] == "attacker"
