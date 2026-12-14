import subprocess

import pytest

from agents.common import config
from agents.common.config import assert_local_only, index_of_url, node_urls, DEFAULT_NODE_URLS


def test_default_node_urls_match_compose_ports():
    assert node_urls() == DEFAULT_NODE_URLS
    assert [u.rsplit(":", 1)[1] for u in DEFAULT_NODE_URLS] == ["20000", "20002", "20004", "20006"]


def test_node_urls_from_env(monkeypatch):
    monkeypatch.setenv("AGENTS_NODE_URLS", "http://127.0.0.1:1, http://localhost:2")
    assert node_urls() == ["http://127.0.0.1:1", "http://localhost:2"]


def test_assert_local_only_accepts_loopback():
    assert_local_only(["http://127.0.0.1:20000", "http://localhost:20002"])


def test_assert_local_only_refuses_remote_host():
    with pytest.raises(ValueError, match="pas locale"):
        assert_local_only(["http://10.0.0.5:8545"])


@pytest.mark.parametrize("url,index", [("http://127.0.0.1:20000", 0), ("http://127.0.0.1:20006", 3)])
def test_index_of_url(url, index):
    assert index_of_url(url) == index


def test_node_container_resolves_compose_prefixed_name(monkeypatch):
    config.node_container.cache_clear()
    fake = subprocess.CompletedProcess([], 0, stdout="quorum-quorum-node-3-1\n", stderr="")
    monkeypatch.setattr(config.subprocess, "run", lambda *a, **k: fake)
    assert config.node_container(3) == "quorum-quorum-node-3-1"
    config.node_container.cache_clear()


def test_node_container_falls_back_without_docker(monkeypatch):
    config.node_container.cache_clear()

    def no_docker(*a, **k):
        raise FileNotFoundError("docker")

    monkeypatch.setattr(config.subprocess, "run", no_docker)
    assert config.node_container(2) == "quorum-node-2"
    config.node_container.cache_clear()
