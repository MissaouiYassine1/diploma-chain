"""JSONL event logger shared across agents."""

from __future__ import annotations
import json
import os
from datetime import datetime, timezone


EVENTS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "events.jsonl")


def _ensure_dir() -> None:
    import os
    directory = os.path.dirname(EVENTS_PATH)
    os.makedirs(directory, exist_ok=True)


def read_events() -> list[dict]:
    """Read all events from the events.jsonl file."""
    import json, os
    events_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.jsonl")
    if not os.path.exists(events_path):
        return []
    with open(events_path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def read_latest_monitor_snapshot() -> dict:
    """Lire le dernier snapshot monitor.metrics depuis events.jsonl.

    Retourne le dernier dictionnaire dont la clé 'event_type' est
    'monitor.metrics', ou un dictionnaire vide si aucun événement
    n'a encore été enregistré.
    """
    import json, os
    events_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.jsonl")
    if not os.path.exists(events_path):
        return {}
    snapshot: dict = {}
    with open(events_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("event_type") == "monitor.metrics":
                # On garde le dernier occurrences
                snapshot = event.get("payload", {})
            elif event.get("event_type") == "monitor.alert" and not snapshot:
                # Garde aussi une alerte si pas encore de metrics
                snapshot = {"alert": event.get("payload", {})}
    return snapshot


def clear_events() -> None:
    """Remove the events.jsonl file to reset the state between tests."""
    import os
    events_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.jsonl")
    if os.path.exists(events_path):
        os.remove(events_path)


def log_event(agent: str, event_type: str, payload: dict) -> None:
    """Append a JSON line event to the shared events file.

    Format: {"timestamp": "ISO8601", "agent":..., "event_type":..., "payload":{}}
    """
    _ensure_dir()
    timestamp = datetime.now(timezone.utc).isoformat()
    entry = {"timestamp": timestamp, "agent": agent, "event_type": event_type, "payload": payload}
    line = json.dumps(entry, ensure_ascii=False)
    with open(EVENTS_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")