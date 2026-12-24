"""Tests for LLM agents with a mock client (no network calls)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from agents.attacker.llm_agent import demander_scenario
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import response_text

# --- Mock LLM client ---


class MockResponse:
    """Mock response from an LLM."""

    def __init__(self, content: str):
        self.content = content
        self.text = content

    def strip(self) -> str:
        return self.content.strip()


class BigMessage:
    """Mimic a LangChain AIMessage: content only, no strip method."""

    def __init__(self, content: str):
        self.content = content


def make_mock_llm_with_responses(response_map: dict[str, str]):
    """Create a mock LLM returning responses based on call order."""
    mock = MagicMock()
    call_count = {"count": 0}

    def invoke_side_effect(prompt: str, *args, **kwargs):
        call_count["count"] += 1
        if call_count["count"] == 1:
            return MockResponse(response_map.get("first", "RPC flood"))
        return MockResponse(response_map.get("default", "enable_rate_limit"))

    mock.invoke = MagicMock(side_effect=invoke_side_effect)
    mock.temperature = 0.0
    return mock


# --- Tests for response parsing ---


class TestResponseText:
    """Tests for the shared LLM response parser."""

    def test_extrait_contenu_objet_langchain(self):
        assert response_text(BigMessage("  RPC flood  ")) == "RPC flood"

    def test_extrait_chaine_simple(self):
        assert response_text("enable_rate_limit") == "enable_rate_limit"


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
        with (
            patch("agents.attacker.llm_agent.get_llm", return_value=mock),
            pytest.raises(ValueError, match="invalide"),
        ):
            demander_scenario()

    def test_attaquant_mock_recoit_prompt(self):
        """The mock LLM should receive the prompt with scenarios list."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=BigMessage("RPC flood"))
        with patch("agents.attacker.llm_agent.get_llm", return_value=mock):
            demander_scenario()
        mock.invoke.assert_called_once()
        prompt = mock.invoke.call_args.args[0]
        assert "RPC flood" in prompt
        assert "exercice de sécurité" in prompt

    def test_attaquant_contexte_injecte_dans_prompt(self):
        """The optional context should be included in the prompt."""
        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("isolement de pair"))
        scenario = demander_scenario(llm=mock, contexte="Un validateur est isolé.")
        assert scenario == "isolement de pair"
        assert "Un validateur est isolé." in mock.invoke.call_args.args[0]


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
        with (
            patch("agents.defender.llm_agent.get_llm", return_value=mock),
            pytest.raises(ValueError, match="invalide"),
        ):
            choisir_action("Alert: CPU overload")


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

    def test_controller_rules_sans_appel_llm(self):
        """Rules variant must not call the LLM."""
        from agents.graph.build_graph import get_controller_action

        result = get_controller_action("rules")
        assert result == {"actor": "defender", "action": "enable_rate_limit"}

    def test_controller_llm_reponse_invalide_leve_erreur(self):
        """LLM variant must not silently fall back to rules."""
        from agents.graph.build_graph import get_controller_action
        from agents.graph.nodes_controller_llm import decide_next_actor

        mock = MagicMock()
        mock.invoke = MagicMock(return_value=MockResponse("inconnu"))

        with pytest.raises(ValueError):
            decide_next_actor(
                "llm",
                alerts="alerte",
                scenarios=["RPC flood"],
                llm=mock,
            )
        with pytest.raises(ValueError):
            get_controller_action(
                "llm",
                alerts="alerte",
                scenarios=["RPC flood"],
                llm=mock,
            )

    def test_controller_llm_flux_complet_avec_mock(self):
        """LLM controller asks the defender then the attacker with a mock."""
        from agents.graph.build_graph import get_controller_action

        mock = MagicMock()
        mock.invoke = MagicMock(
            side_effect=[
                MockResponse("restart_node"),
                MockResponse("isolement de pair"),
            ]
        )
        result = get_controller_action(
            "llm",
            alerts="Un validateur est isolé.",
            scenarios=["isolement de pair"],
            llm=mock,
        )
        assert result == {
            "actor": "defender",
            "action": "restart_node",
            "scenario": "isolement de pair",
        }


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
        scenario = demander_scenario(llm=mock_llm)
        assert scenario == "RPC flood"
        action = choisir_action("Test alert", llm=mock_llm)
        assert action == "enable_rate_limit"
