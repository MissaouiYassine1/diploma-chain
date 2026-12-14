"""Surveillance des nœuds Quorum (partie « surveiller » de l'agent 3).

`poll_cycle` interroge chaque nœud une fois, journalise les métriques et
déclenche une alerte `monitor.alert` après FAILURE_THRESHOLD échecs consécutifs.
Le contrôleur (graph/nodes_controller.py) l'appelte à chaque itération du graphe.

Usage autonome :
    python -m agents.monitor.monitor_agent --interval 5 --cycles 20
"""

from __future__ import annotations

import argparse
import time
from typing import Callable

from agents.common.chain_client import NodeClient
from agents.common.config import FAILURE_THRESHOLD, node_urls
from agents.common.logging_utils import log_event

STATUS_OK = "ok"
STATUS_DEGRADED = "degraded"
STATUS_DOWN = "down"


def poll_cycle(
    urls: list[str],
    failure_counts: dict[str, int] | None = None,
    client_factory: Callable[[str], NodeClient] = NodeClient,
) -> tuple[dict[str, int], list[dict]]:
    """Interroger tous les nœuds une fois.

    Returns:
        (failure_counts mis à jour, liste des métriques par nœud)
    """
    counts = dict(failure_counts or {})
    metrics: list[dict] = []

    for index, url in enumerate(urls):
        client = client_factory(url)
        block, latency_ms = client.timed_block_number()
        previous_failures = counts.get(url, 0)
        peers: int | None = None

        if block is None:
            counts[url] = previous_failures + 1
            status = STATUS_DOWN if counts[url] >= FAILURE_THRESHOLD else STATUS_DEGRADED
        else:
            peers = client.peer_count()
            counts[url] = 0
            status = STATUS_OK if (peers or 0) > 0 else STATUS_DEGRADED

        metric = {
            "node_index": index,
            "rpc_url": url,
            "status": status,
            "block_number": block,
            "peer_count": peers,
            "latency_ms": latency_ms,
            "consecutive_failures": counts[url],
        }
        metrics.append(metric)
        log_event("monitor", "monitor.metrics", metric)

        if status == STATUS_DOWN and counts[url] == FAILURE_THRESHOLD:
            log_event("monitor", "monitor.alert", {**metric, "reason": "node_down"})
        if block is not None and previous_failures >= FAILURE_THRESHOLD:
            log_event("monitor", "monitor.recovered", metric)

    return counts, metrics


def run(
    interval_seconds: float = 5,
    cycles: int | None = None,
    urls: list[str] | None = None,
) -> None:
    """Boucle de surveillance autonome (arrêt après `cycles` passages)."""
    targets = urls or node_urls()
    counts: dict[str, int] = {}
    done = 0
    while cycles is None or done < cycles:
        counts, _ = poll_cycle(targets, counts)
        done += 1
        if cycles is None or done < cycles:
            time.sleep(interval_seconds)


def main() -> None:
    parser = argparse.ArgumentParser(description="DiplomaChain : surveillance des nœuds Quorum")
    parser.add_argument("--interval", type=float, default=5, help="secondes entre deux passages")
    parser.add_argument("--cycles", type=int, default=None, help="nombre de passages (défaut : infini)")
    args = parser.parse_args()
    run(interval_seconds=args.interval, cycles=args.cycles)


if __name__ == "__main__":
    main()
