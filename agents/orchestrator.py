"""Scheduler / orchestrateur bout-en-bout.

Responsabilities :
- Lance monitor_agent.run() dans un processus séparé.
- Boucle principale : toutes les N secondes (ou après un monitor.alert),
  lit read_latest_monitor_snapshot(), construit/complète le GraphState,
  invoque le graphe compilé jusqu'à END.
- À la fin d'un run complet, écrit run_summary.json.
- Gère l'arrêt propre (SIGTERM) du moniteur et du scheduler.
"""

from __future__ import annotations

import json
import os
import signal
import sys
import time
from typing import Optional

from agents.monitor.monitor_agent import run as monitor_run
from agents.common.logging_utils import read_latest_monitor_snapshot, clear_events
from agents.graph.build_graph import build_graph
from agents.graph.state import GraphState


class Orchestrator:
    """Orchestrateur bout-en-bout combinant monitor agent et LangGraph."""

    def __init__(self, max_iterations: int = 6, execute: bool = False) -> None:
        self.max_iterations = max_iterations
        self.execute = execute
        self.graph = build_graph()
        self.monitor_process: Optional[object] = None
        self.running = False

    def _setup_monitor(self) -> None:
        """Démarrer le moniteur dans un processus séparé."""
        import subprocess

        self.monitor_process = subprocess.Popen(
            [sys.executable, "-m", "agents.monitor.monitor_agent", "--interval", "5"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def _shutdown_monitor(self) -> None:
        """Arrêter proprement le moniteur."""
        if self.monitor_process and self.monitor_process.poll() is None:
            self.monitor_process.terminate()
            try:
                self.monitor_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.monitor_process.kill()
                self.monitor_process.wait()

    def _build_state(self) -> GraphState:
        """Construire l'état GraphState à partir des métriques monitor."""
        snapshot = read_latest_monitor_snapshot()
        state = GraphState(
            latest_monitor_metrics=snapshot,
            attack_history=snapshot.get("attack_history", []),
            defense_history=snapshot.get("defense_history", []),
            max_iterations=self.max_iterations,
            next_actor="supervisor",
            iteration_count=0,
        )
        return state

    def run(self) -> dict:
        """Exécuter un cycle complet orchestrator → monitor → graph → END.

        Returns:
        dictionnaire de résumé de l'exécution.
        """
        self.running = True
        try:
            # Démarrage du moniteur
            self._setup_monitor()
            time.sleep(3)  # Laisser le moniteur le temps de démarrer et de collecter des données

            # Construction de l'état initial
            initial_state = self._build_state()

            # Exécution du graphe
            final_state = self.graph.invoke(initial_state, config={"configurable": {"thread_id": "main"}})

            # Rassemblage du résumé d'exécution
            summary = {
                "max_iterations": self.max_iterations,
                "final_next_actor": final_state.get("next_actor", "unknown"),
                "iteration_count": final_state.get("iteration_count", 0),
                "monitor_events": len(read_latest_monitor_snapshot()),
                "success": final_state.get("next_actor") == "end",
            }

            # Écriture du résumé d'exécution
            summary_path = os.path.join(os.path.dirname(__file__), "..", "data", "run_summary.json")
            os.makedirs(os.path.dirname(summary_path), exist_ok=True)
            with open(summary_path, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)

            return summary

        except Exception as e:
            logger.error("Orchestrator: erreur pendant l'exécution : %s", e, exc_info=True)
            return {
                "error": str(e),
                "max_iterations": self.max_iterations,
                "success": False,
            }
        finally:
            self.running = False
            self._shutdown_monitor()


def main() -> None:
    """Point d'entrée CLI de l'orchestrateur."""
    import argparse

    parser = argparse.ArgumentParser(description="DiplomaChain orchestrator")
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=6,
        help="Nombre maximal d'itérations pour le graphe (par défaut: 6)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Lever les dry_run par défaut des primitives sous-jacentes",
    )
    args = parser.parse_args()

    orchestrator = Orchestrator(max_iterations=args.max_iterations, execute=args.execute)
    summary = orchestrator.run()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()