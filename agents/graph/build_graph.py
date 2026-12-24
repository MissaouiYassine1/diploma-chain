"""Graph builder with controller variant selection."""

from __future__ import annotations

import os
from typing import Literal

from langchain_ollama import ChatOllama

from agents.attacker.llm_agent import demander_scenario
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import get_llm

Variant = Literal["rules", "llm"]


def build_graph(variant: Variant = "rules") -> dict:
    """Build the agent graph with the specified variant.

    Parameters
    ----------
    variant : {"rules", "llm"}
        Controller variant. Defaults to "rules" to not change existing behavior.

    Returns
    -------
    dict
        Graph configuration dictionary.
    """
    if variant not in ("rules", "llm"):
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")

    if variant == "rules":
        # Comportement par défaut : contrôleur basé sur des règles
        return {
            "variant": "rules",
            "attacker": "rule_based",
            "defender": "rule_based",
            "controller": "rule_based",
        }

    # Variante LLM seule
    llm = get_llm(temperature=0.0)
    return {
        "variant": "llm",
        "attacker": "llm_driven",
        "defender": "llm_driven",
        "controller": "llm_driven",
        "llm": llm,
    }


def get_controller_action(
    variant: Variant,
    alerts: str | None = None,
    scenarios: list | None = None,
    llm: ChatOllama | None = None,
) -> dict:
    """Get the next action based on the controller variant.

    Parameters
    ----------
    variant : {"rules", "llm"}
        Controller variant.
    alerts : str, optional
        Alerts from the system (used by LLM variant).
    scenarios : list, optional
        Available scenarios (used by LLM variant).
    llm : ChatOllama, optional
        LLM client (used by LLM variant, mainly for tests).

    Returns
    -------
    dict
        Dictionary with the actor and action to take.

    Raises
    ------
    ValueError
        If required inputs are missing or the LLM response is invalid.
    """
    if variant == "rules":
        return {
            "actor": "defender",
            "action": "enable_rate_limit",
        }

    if variant != "llm":
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")
    if alerts is None:
        raise ValueError("Alertes requises pour le variant LLM")
    if scenarios is None:
        raise ValueError("Scénarios requis pour le variant LLM")

    client = llm or get_llm(temperature=0.0)
    action = choisir_action(alerts, client)
    scenario = demander_scenario(client, contexte=alerts)

    return {
        "actor": "defender",
        "action": action,
        "scenario": scenario,
    }


if __name__ == "__main__":
    # Support option via environment variable AGENTS_VARIANT
    variant = os.getenv("AGENTS_VARIANT", "rules")
    graph = build_graph(variant=variant)  # type: ignore[arg-type]
    print(f"Graph built with variant: {graph['variant']}")
