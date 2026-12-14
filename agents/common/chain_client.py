"""Client JSON-RPC minimal pour les nœuds Quorum (Besu IBFT2).

Seules les méthodes utilisées par la surveillance sont exposées ici.
Les primitives d'attaque utilisent web3.py (voir attacker/scenarios.py).
"""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any


class RpcError(Exception):
    """Erreur renvoyée par le nœud ou erreur réseau."""


class NodeClient:
    def __init__(self, rpc_url: str, timeout: float = 5.0) -> None:
        self.rpc_url = rpc_url
        self.timeout = timeout

    def call(self, method: str, params: list[Any] | None = None) -> Any:
        """Appeler une méthode JSON-RPC et renvoyer son champ `result`."""
        payload = json.dumps(
            {"jsonrpc": "2.0", "method": method, "params": params or [], "id": 1}
        ).encode()
        req = urllib.request.Request(
            self.rpc_url, data=payload, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read())
        except Exception as exc:  # réseau, timeout, JSON invalide
            raise RpcError(str(exc)) from exc
        if "error" in body:
            raise RpcError(str(body["error"]))
        return body.get("result")

    @staticmethod
    def _hex_to_int(value: Any) -> int | None:
        try:
            return int(value, 16)
        except (TypeError, ValueError):
            return None

    def block_number(self) -> int | None:
        """Numéro du dernier bloc, ou None si le nœud ne répond pas."""
        try:
            return self._hex_to_int(self.call("eth_blockNumber"))
        except RpcError:
            return None

    def peer_count(self) -> int | None:
        """Nombre de pairs connectés, ou None si le nœud ne répond pas."""
        try:
            return self._hex_to_int(self.call("net_peerCount"))
        except RpcError:
            return None

    def is_alive(self) -> bool:
        """Vrai si le nœud répond à eth_blockNumber."""
        return self.block_number() is not None

    def timed_block_number(self) -> tuple[int | None, float]:
        """(numéro de bloc, latence en ms) ; le numéro vaut None en cas d'échec."""
        start = time.perf_counter()
        block = self.block_number()
        return block, round((time.perf_counter() - start) * 1000, 2)
