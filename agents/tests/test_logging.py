import json

from agents.common.logging_utils import clear_events, events_path, log_event, read_events


def test_log_and_read_roundtrip():
    log_event("attacker", "attacker.scenario.rpc_flood", {"success": True})
    events = read_events()
    assert len(events) == 1
    assert events[0]["agent"] == "attacker"
    assert events[0]["payload"] == {"success": True}
    assert "timestamp" in events[0]


def test_read_ignores_corrupt_lines():
    path = events_path()
    path.write_text('{"event_type": "ok"}\nnot-json\n\n', encoding="utf-8")
    assert [e["event_type"] for e in read_events()] == ["ok"]


def test_clear_events_removes_file():
    log_event("monitor", "monitor.metrics", {})
    clear_events()
    assert read_events() == []
    assert not events_path().exists()


def test_events_are_jsonl():
    log_event("controller", "controller.decision", {"next_actor": "defender"})
    line = events_path().read_text(encoding="utf-8").strip()
    assert json.loads(line)["payload"]["next_actor"] == "defender"
