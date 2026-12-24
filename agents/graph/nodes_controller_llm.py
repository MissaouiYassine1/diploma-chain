"""LLM-based controller node for the agent graph.

This module provides a controller variant that uses an LLM to decide
the next actor and action, for comparison against rule-based controllers.
"""

from __future__ import annotations

from typing import Literal

from langchain_ollama import ChatOllama

from agents.attacker.llm_agent import demander_scenario
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import get_llm

Variant = Literal["rules", "llm"]


def decide_next_actor(
    variant: Variant,
    alerts: str | None = None,
    scenarios: list | None = None,
    llm: ChatOllama | None = None,
) -> dict:
    """Decide the next actor and action based on the controller variant.

    Parameters
    ----------
    variant : {"rules", "llm"}
        Controller variant. Defaults to "rules".
    alerts : str, optional
        System alerts. Required for LLM variant.
    scenarios : list, optional
        Available scenarios. Required for LLM variant.
    llm : ChatOllama, optional
        LLM client (used by LLM variant, mainly for tests).

    Returns
    -------
    dict
        {"actor": str, "action": str, "scenario": str | None}

    Raises
    ------
    ValueError
        If required inputs are missing or the LLM response is invalid.
    """
    if variant == "rules":
        return {
            "actor": "defender",
            "action": "enable_rate_limit",
            "scenario": None,
        }

    if variant != "llm":
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")
    if alerts is None or scenarios is None:
        raise ValueError("Alertes et scénarios requis pour le variant LLM")

    client = llm or get_llm(temperature=0.0)
    action = choisir_action(alerts, client)
    scenario = demander_scenario(client, contexte=alerts)

    if scenario not in scenarios:
        raise ValueError(
            f"Scénario hors liste autorisée : '{scenario}'."
        )

    return {
        "actor": "defender",
        "action": action,
        "scenario": scenario,
    }


if __name__ == "__main__":
    import json
    import sys

    variant_str = sys.argv[1] if len(sys.argv) > 1 else "rules"
    try:
        variant = Variant(variant_str)
    except ValueError:
        print(
            f"Variante invalide : {variant_str}. Utilisez 'rules' ou 'llm'.",
            file=sys.stderr,
        )
        sys.exit(1)

    alertes = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "activité réseau suspecte"
    scenarios = [
        "RPC flood",
        "spam de transactions invalides",
        "émission non autorisée",
        "isolement de pair",
    ]

    result = decide_next_actor(variant, alerts=alertes, scenarios=scenarios)
    print(json.dumps(result, ensure_ascii=False, indent=2))
