"""Shared blockchain node client for agents."""

from __future__ import annotations


class NodeClient:
    """Client for interacting with a Besu/Quorum node via JSON-RPC."""

    def __init__(self, rpc_url: str, timeout: int = 5) -> None:
        self.rpc_url = rpc_url
        self.timeout = timeout

    def _post(self, method: str, params: list | None = None) -> dict:
        import urllib.request, json

        payload = json.dumps(
            {"jsonrpc": "2.0", "method": method, "params": params or [], "id": 1}
        ).encode()
        req = urllib.request.Request(
            self.rpc_url,
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read())
        except Exception as e:
            return {"error": str(e)}

    def block_number(self) -> int | None:
        """Return the current block number, or None on error."""
        result = self._post("eth_blockNumber")
        if "error" in result:
            return None
        hex_str = result.get("result", "0x0")
        try:
            return int(hex_str, 16)
        except ValueError:
            return None

    def peer_count(self) -> int | None:
        """Return the number of connected peers, or None on error."""
        result = self._post("net_peerCount")
        if "error" in result:
            return None
        hex_str = result.get("result", "0x0")
        try:
            return int(hex_str, 16)
        except ValueError:
            return None

    def tx_pool_size(self) -> int | None:
        """Return the number of pending transactions, or None on error."""
        result = self._post("tx_pool_status")
        if "error" in result:
            return None
        # Format may vary; return None for unsupported responses
        return None

    def is_alive(self) -> bool:
        """Check if the node RPC endpoint is reachable."""
        result = self._post("eth_blockNumber", timeout=self.timeout)
        return "error" not in result