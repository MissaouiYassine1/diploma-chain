import io
import json
from unittest.mock import patch

from agents.common.chain_client import NodeClient, RpcError


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _fake_urlopen(body):
    def _open(req, timeout=None):
        return _Resp(json.dumps(body).encode())
    return _open


def test_block_number_parses_hex():
    client = NodeClient("http://x")
    with patch("urllib.request.urlopen", _fake_urlopen({"jsonrpc": "2.0", "id": 1, "result": "0x1f"})):
        assert client.block_number() == 31


def test_peer_count_parses_hex():
    client = NodeClient("http://x")
    with patch("urllib.request.urlopen", _fake_urlopen({"result": "0x3"})):
        assert client.peer_count() == 3


def test_rpc_error_field_raises_and_returns_none():
    client = NodeClient("http://x")
    with patch("urllib.request.urlopen", _fake_urlopen({"error": {"code": -32601}})):
        try:
            client.call("eth_nope")
        except RpcError:
            pass
        else:
            raise AssertionError("RpcError attendu")
        assert client.block_number() is None


def test_network_failure_returns_none():
    client = NodeClient("http://127.0.0.1:1", timeout=0.5)
    assert client.block_number() is None
    assert client.is_alive() is False
