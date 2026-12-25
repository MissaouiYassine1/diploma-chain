"""Orchestrateur : lance le graphe des trois agents et archive le run.

Pour chaque run, les événements sont copiés dans data/runs/<run_id>/events.jsonl et le
résumé dans data/runs/<run_id>/summary.json. Le notebook d'analyse lit ces dossiers.

Usage :
    python -m agents.orchestrator --max-iterations 6                 # dry_run (défaut)
    python -m agents.orchestrator --max-iterations 6 --execute       # actions réelles, local seulement
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from agents.common.config import assert_local_only, data_dir, node_urls
from agents.common.logging_utils import clear_events, events_path, read_events
from agents.graph.build_graph import Variant


class Orchestrator:
    def __init__(
        self,
        max_iterations: int = 6,
        execute: bool = False,
        urls: list[str] | None = None,
        run_id: str | None = None,
        variant: Variant = "rules",
        llm: Any | None = None,
    ) -> None:
        self.max_iterations = max_iterations
        self.execute = execute
        self.urls = urls or node_urls()
        self.run_id = run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
        self.variant = variant
        self.llm = llm

    def run(self) -> dict[str, Any]:
        """Exécuter le graphe jusqu'à END et renvoyer le résumé du run."""
        if self.execute:
            assert_local_only(self.urls)

        from agents.graph.build_graph import build_agent_graph  # import tardif : LangGraph chargé seulement ici

        graph = build_agent_graph(self.variant, llm=self.llm)
        clear_events()
        started = time.time()
        initial_state = {
            "iteration": 0,
            "max_iterations": self.max_iterations,
            "targets": self.urls,
            "execute": self.execute,
            "failure_counts": {},
            "attack_history": [],
            "defense_history": [],
            "decisions": [],
            "alerts": [],
            "latest_metrics": [],
            "last_actor": "",
            "next_actor": "attacker",
        }
        error = None
        final: dict[str, Any] = {}
        try:
            final = graph.invoke(initial_state, config={"configurable": {"thread_id": self.run_id}})
        except Exception as exc:  # le run est archivé même en cas d'échec
            error = str(exc)

        summary = self._summary(final, time.time() - started, error)
        self._archive(summary)
        return summary

    def _summary(self, final: dict[str, Any], duration_s: float, error: str | None) -> dict[str, Any]:
        attacks = final.get("attack_history", [])
        defenses = final.get("defense_history", [])
        events = read_events(events_path())
        return {
            "run_id": self.run_id,
            "variant": self.variant,
            "mode": "execute" if self.execute else "dry_run",
            "targets": self.urls,
            "max_iterations": self.max_iterations,
            "iterations": final.get("iteration", 0),
            "attacks": len(attacks),
            "attacks_successful": sum(1 for a in attacks if a["success"]),
            "defenses": len(defenses),
            "defenses_successful": sum(1 for d in defenses if d["success"]),
            "alerts_last_step": len(final.get("alerts", [])),
            "events_logged": len(events),
            "duration_s": round(duration_s, 3),
            "success": error is None and final.get("next_actor") == "end",
            "error": error,
        }

    def _archive(self, summary: dict[str, Any]) -> None:
        run_dir = data_dir() / "runs" / self.run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        if events_path().exists():
            shutil.copy(events_path(), run_dir / "events.jsonl")
        (run_dir / "summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (data_dir() / "run_summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="DiplomaChain : orchestrateur des trois agents")
    parser.add_argument("--max-iterations", type=int, default=6, help="nombre de passages du contrôleur")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="exécuter de vraies actions (uniquement sur 127.0.0.1 / localhost)",
    )
    parser.add_argument("--urls", default=None, help="URLs RPC séparées par des virgules (sinon AGENTS_NODE_URLS)")
    parser.add_argument("--run-id", default=None, help="identifiant du run (sinon horodaté)")
    parser.add_argument(
        "--variant",
        choices=["rules", "llm"],
        default="rules",
        help="acteurs du graphe : règles (défaut) ou attaquant et défenseur LLM (Ollama local)",
    )
    args = parser.parse_args()
    urls = [u.strip() for u in args.urls.split(",")] if args.urls else None
    summary = Orchestrator(
        args.max_iterations, args.execute, urls, args.run_id, variant=args.variant
    ).run()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
