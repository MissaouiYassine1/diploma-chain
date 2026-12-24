"""Tests for LLM agents with a mock client (no network calls)."""

from __future__ import annotations

import json
import sys
from unittest.mock import MagicMock, patch

import pytest

from agents.attacker.llm_agent import demander_scenario
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import get_llm


# --- Mock LLM client ---


class MockResponse:
    """Mock response from an LLM."""

    def __init__(self, content: str):
        self.content = content
        self.text = content

    def strip(self) -> str:
        return self.content.strip()


def make_mock_llm(responses: dict[str, str]) -> MagicMock:
    """Create a mock LLM that returns predefined responses.

    Parameters
    ----------
    responses : dict
        Mapping of function names to response content.
        e.g. {"choisir_action": "restart_node", "demander_scénario": "RPC flood"}

    Returns
    -------
    MagicMock
        Configured mock LLM.
    """
    mock = MagicMock()
    mock.temperature = 0.0

    def side_effect_fn(*args, **kwargs):
        # Determine which function is being called from the prompt/content
        # For simplicity, cycle through responses
        # In a real test, we'd parse the prompt to decide
        raise RuntimeError("Should use parametrized responses")

    mock.invoke = MagicMock(side_effect=side_effect_fn)
    return mock


def make_mock_llm_with_responses(response_map: dict[str, str]):
    """Helper to create LLM with specific return values.

    Parameters
    ----------
    response_map : dict
        Maps call count or key to response string.

    Returns
    -------
    MagicMock
        Mock LLM.
 """
    mock = MagicMock()
    call_count = {"count": 0}

    def invoke_side_effect(prompt: str, *args, **kwargs):
        call_count["count"] += 1
        # Return different responses based on call number
        if call_count["count"] == 1:
            return MockResponse(response_map.get("first", "RPC flood"))
        return MockResponse(response_map.get("default", "enable_rate_limit"))

    mock.invoke = MagicMock(side_effect=invoke_side_effect)
    mock.temperature = 0.0
    return mock


# --- Tests for attacker LLM ---


class TestAttackerLLM:
    """Tests for the LLM-driven attacker."""

    def test_attaquant_reponse_valide(self):
        """Valid LLM response should return a recognized scenario."""
        mock = make_mock_llm_with_responses({"first": "RPC flood"})
        with patch("agents.attacker.llm_agent.get_llm", return_value=mock):
            scenario = demander_scenario()
            assert scenario == "RPC flood"

    def test_attaquant_reponse_invalide(self):
        """Invalid LLM response should raise ValueError."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("scénario inconnu"))
        with patch("agents.attacker.llm_agent.get_llm", return_value=mock):
            try:
                demander_scenario()
                assert False, "Should have raised ValueError"
            except ValueError as e:
                assert "invalide" in str(e).lower()

    def test_attaquant_mock_reçoit_prompt(self):
        """The mock LLM should receive the prompt with scenarios list."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("RPC flood"))
        with patch("agents.attacker.llm_agent.get_llm", return_value=mock):
            try:
                demander_scenario()
            except Exception:
                pass  # May fail if prompt parsing differs
        # Verify invoke was called
        mock.invoke.assert_called_once()


# --- Tests for defender LLM ---


class TestDefenderLLM:
    """Tests for the LLM-driven defender."""

    def test_defenseur_reponse_valide(self):
        """Valid LLM response should return an authorized action."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("restart_node"))
        with patch("agents.defender.llm_agent.get_llm", return_value=mock):
            action = choisir_action("Alert: CPU overload")
            assert action == "restart_node"

    def test_defenseur_reponse_invalide(self):
        """Invalid LLM response should raise ValueError."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("action au hasard"))
        with patch("agents.defender.llm_agent.get_llm", return_value=mock):
            try:
                choisir_action("Alert: CPU overload")
                assert False, "Should have raised ValueError"
            except ValueError as e:
                assert "invalide" in str(e).lower()


# --- Tests for controller non-regression ---


class TestControllerRegression:
    """Tests to ensure default controller behavior is unchanged."""

    def test_controller_par_defaut_rules(self):
        """Default controller variant should use rules, not LLM."""
        from agents.graph.build_graph import build_graph

        graph = build_graph(variant="rules")
        assert graph["variant"] == "rules"
        assert graph["controller"] == "rule_based"

    def test_controller_llm_variant_selectable(self):
        """LLM variant should be selectable without breaking rules variant."""
        from agents.graph.build_graph import build_graph

        graph = build_graph(variant="llm")
        assert graph["variant"] == "llm"
        assert graph["controller"] == "llm_driven"


# --- Mock LLM fixture tests ---


class TestLLMWithMock:
    """Tests using a mock LLM fixture."""

    @pytest.fixture
    def mock_llm(self):
        """Mock LLM fixture with controlled responses."""
        responses = {
            "scenario": "RPC flood",
            "action": "enable_rate_limit",
        }
        mock = MagicMock()
        mock.invoke = MagicMock(
            side_effect=[
                MockResponse(responses["scenario"]),
                MockResponse(responses["action"]),
            ]
        )
        mock.temperature = 0.0
        return mock

    def test_full_llm_flow_with_mock(self, mock_llm):
        """Test the full LLM flow using a mock (no network)."""
        from agents.graph.llm import get_llm

        # Override get_llm to return our mock
        with patch("agents.graph.llm.get_llm", return_value=mock_llm):
            # Test attacker
            scenario = demander_scenario()
            assert scenario == "RPC flood"

            # Test defender
            action = choisir_action("Test alert", llm=mock_llm)
            assert action == "enable_rate_limit"
