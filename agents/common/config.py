"""Configuration des agents, lue depuis l'environnement au moment de l'appel.

Variables :
- AGENTS_NODE_URLS    : URLs JSON-RPC des nœuds Quorum, séparées par des virgules.
- AGENTS_DATA_DIR     : dossier de sortie (events.jsonl, runs/). Défaut : agents/data.
- AGENTS_USE_LLM      : 1 pour laisser un LLM local (Ollama) proposer le routage.
- CONTRACT_ADDRESS    : adresse de DiplomaRegistry sur Quorum (scénario d'émission non autorisée).
"""

from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

AGENTS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = AGENTS_DIR.parent
ABI_PATH = REPO_ROOT / "backend" / "app" / "abi" / "DiplomaRegistry.json"

# Ports RPC publiés par infra/quorum/docker-compose.quorum.yml
DEFAULT_NODE_URLS = [
    "http://127.0.0.1:20000",
    "http://127.0.0.1:20002",
    "http://127.0.0.1:20004",
    "http://127.0.0.1:20006",
]

# Nombre d'échecs consécutifs avant qu'un nœud soit considéré comme down
FAILURE_THRESHOLD = 3

LOCAL_HOSTS = {"127.0.0.1", "localhost"}


def node_urls() -> list[str]:
    """URLs des nœuds ciblés : AGENTS_NODE_URLS, sinon les 4 nœuds locaux."""
    raw = os.environ.get("AGENTS_NODE_URLS", "")
    urls = [u.strip() for u in raw.split(",") if u.strip()]
    return urls or list(DEFAULT_NODE_URLS)


def data_dir() -> Path:
    """Dossier de données des agents (créé à la demande)."""
    path = Path(os.environ.get("AGENTS_DATA_DIR", AGENTS_DIR / "data"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def contract_address() -> str:
    return os.environ.get("CONTRACT_ADDRESS", "")


def llm_enabled() -> bool:
    return os.environ.get("AGENTS_USE_LLM", "0").lower() in {"1", "true", "yes"}


def assert_local_only(urls: list[str]) -> None:
    """Refuse toute cible hors de la machine : les attaques réelles ne visent que le réseau local."""
    for url in urls:
        host = urlparse(url).hostname or ""
        if host not in LOCAL_HOSTS:
            raise ValueError(
                f"Mode exécutoire refusé : la cible {url} n'est pas locale. "
                "Les attaques réelles ne sont autorisées que sur 127.0.0.1 / localhost."
            )


@lru_cache(maxsize=None)
def node_container(index: int) -> str:
    """Nom du conteneur Docker d'un nœud (voir docker-compose.quorum.yml).

    Docker Compose préfixe le nom du projet (ex. `quorum-quorum-node-3-1`). On retrouve donc le
    conteneur d'après le label du service `quorum-node-<index>`. Sans Docker, ou si le service est
    introuvable, on retombe sur le nom simple `quorum-node-<index>`.
    """
    service = f"quorum-node-{index}"
    try:
        result = subprocess.run(
            ["docker", "ps", "-a", "--filter", f"label=com.docker.compose.service={service}",
             "--format", "{{.Names}}"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        names = [n.strip() for n in result.stdout.splitlines() if n.strip()]
        if result.returncode == 0 and names:
            return names[0]
    except (OSError, subprocess.SubprocessError):
        pass
    return service


def index_of_url(url: str) -> int:
    """Indice du nœud d'après son port RPC : 20000 -> 0, 20002 -> 1, etc."""
    port = int(url.rsplit(":", 1)[1])
    return max(0, (port - 20000) // 2)
