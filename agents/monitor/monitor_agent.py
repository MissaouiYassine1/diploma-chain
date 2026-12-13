"""Agent moniteur : polling périodique de la santé des nœuds Quorum.

Responsabilities:
- Interroge chaque nœud Quorum à intervalles réguliers
- Écriture des métriques dans events.jsonl
- Déclenche une alerte si un nœud est down pendant 3 échecs consécutifs
"""

from __future__ import annotations

import argparse
import time
from typing import List, Optional

from agents.common.chain_client import NodeClient
from agents.common.logging_utils import log_event
from agents.common.config import QUORUM_NODES


MAX_ITERATIONS = 100  # Sécurité : arrêt après ce nombre d'itérations


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DiplomaChain monitor agent")
    parser.add_argument(
        "--interval",
        type=int,
        default=5,
        help="Intervalle de polling en secondes (par défaut : 5)",
    )
    return parser.parse_args()


def run(interval_seconds: int = 5, max_iterations: Optional[int] = None) -> None:
    """Boucle principale du moniteur.

    Interroge chaque nœud tous les `interval_seconds` secondes.
    Journale les métriques et déclenche une alerte après 3 échecs consécutifs.
    s'arrête après `max_iterations` itérations (défaut : None = indéfinie).
    """
    clients: List[NodeClient] = [
        NodeClient(rpc_url) for rpc_url in QUORUM_NODES
    ]
    failure_counts: dict[int, int] = {i: 0 for i in range(len(clients))}

    iteration = 0
    max_it = max_iterations or MAX_ITERATIONS

    while iteration < max_it:
        iteration += 1
        for index, client in enumerate(clients):
            block_number = client.block_number()
            peer_count = client.peer_count()

            if block_number is not None:
                failure_counts[index] = 0  # Reset failure counter on success
                metrics = {
                    "node_index": index,
                    "rpc_url": QUORUM_NODES[index],
                    "block_number": block_number,
                    "peer_count": peer_count or 0,
                }
                log_event("monitor", "monitor.metrics", metrics)
            else:
                failure_counts[index] += 1
                if failure_counts[index] >= 3:
                    metrics = {
                        "node_index": index,
                        "rpc_url": QUORUM_NODES[index],
                        "status": "node_down",
                    }
                    log_event("monitor", "monitor.alert", metrics)
        time.sleep(interval_seconds)


def main() -> None:
    args = parse_args()
    run(interval_seconds=args.interval)