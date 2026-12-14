"""Journal d'événements JSONL partagé par les trois agents.

Chaque ligne : {"timestamp": ISO8601, "agent": ..., "event_type": ..., "payload": {...}}.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.common.config import data_dir


def events_path() -> Path:
    return data_dir() / "events.jsonl"


def log_event(agent: str, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Ajouter un événement au journal et le renvoyer."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "event_type": event_type,
        "payload": payload,
    }
    with events_path().open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
    return entry


def read_events(path: Path | None = None) -> list[dict[str, Any]]:
    """Lire tous les événements ; ignore les lignes corrompues."""
    target = path or events_path()
    if not target.exists():
        return []
    events: list[dict[str, Any]] = []
    with target.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def clear_events() -> None:
    """Vider le journal (au début d'un run)."""
    target = events_path()
    if target.exists():
        target.unlink()
