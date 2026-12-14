from agents.common.config import FAILURE_THRESHOLD
from agents.common.logging_utils import read_events
from agents.monitor.monitor_agent import STATUS_DOWN, STATUS_OK, poll_cycle


class FakeClient:
    """Faux nœud : bloc et pairs fixes, ou injoignable si `up` est faux."""

    def __init__(self, up: bool):
        self.up = up

    def timed_block_number(self):
        return (42, 1.5) if self.up else (None, 1.5)

    def peer_count(self):
        return 3


def _factory(states):
    return lambda url: FakeClient(states[url])


def test_healthy_nodes_log_metrics_only():
    urls = ["http://a", "http://b"]
    counts, metrics = poll_cycle(urls, {}, _factory({"http://a": True, "http://b": True}))
    assert counts == {"http://a": 0, "http://b": 0}
    assert all(m["status"] == STATUS_OK for m in metrics)
    assert all(e["event_type"] == "monitor.metrics" for e in read_events())


def test_alert_after_threshold_consecutive_failures():
    urls = ["http://a"]
    factory = _factory({"http://a": False})
    counts: dict = {}
    for _ in range(FAILURE_THRESHOLD):
        counts, metrics = poll_cycle(urls, counts, factory)
    assert counts["http://a"] == FAILURE_THRESHOLD
    assert metrics[0]["status"] == STATUS_DOWN
    alerts = [e for e in read_events() if e["event_type"] == "monitor.alert"]
    assert len(alerts) == 1


def test_recovery_is_logged():
    urls = ["http://a"]
    counts: dict = {}
    for _ in range(FAILURE_THRESHOLD):
        counts, _ = poll_cycle(urls, counts, _factory({"http://a": False}))
    counts, metrics = poll_cycle(urls, counts, _factory({"http://a": True}))
    assert counts["http://a"] == 0
    assert metrics[0]["status"] == STATUS_OK
    assert any(e["event_type"] == "monitor.recovered" for e in read_events())
