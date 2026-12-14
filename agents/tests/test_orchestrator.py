import json

import pytest

from agents.orchestrator import Orchestrator


def test_dry_run_archives_run(tmp_path, isolated_data_dir):
    summary = Orchestrator(max_iterations=3, execute=False, urls=["http://127.0.0.1:1"], run_id="test-run").run()
    assert summary["success"] is True
    assert summary["mode"] == "dry_run"
    run_dir = isolated_data_dir / "runs" / "test-run"
    assert (run_dir / "events.jsonl").exists()
    saved = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    assert saved["run_id"] == "test-run"


def test_execute_refuses_remote_nodes():
    with pytest.raises(ValueError):
        Orchestrator(max_iterations=1, execute=True, urls=["http://10.0.0.5:8545"]).run()
