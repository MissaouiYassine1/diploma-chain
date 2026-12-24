"""LLM-based controller node for the agent graph.

This module provides a controller variant that uses an LLM to decide
the next actor and action, for comparison against rule-based controllers.
"""

from __future__ import annotations

from typing import Literal

from agents.graph.llm import get_llm
from agents.defender.llm_agent import choisir_action
from agents.attacker.llm_agent import demander_scenario


Variant = Literal["rules", "llm"]


def decide_next_actor(
    variant: Variant,
    alerts: str | None = None,
    scenarios: list | None = None,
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

    Returns
    -------
    dict
        {"actor": str, "action": str, "scenario": str | None}
    """
    if variant == "rules":
        return {
            "actor": "defender",
            "action": "enable_rate_limit",
            "scenario": None,
        }

    # variante LLM
    if alerts is None or scenarios is None:
        raise ValueError(
            "Alertes et scénarios requis pour le variant LLM"
        )

    llm = get_llm(temperature=0.0)

    try:
        action = choisir_action(alertes, llm)
    except ValueError:
        # Fallback sécurisé en cas de réponse invalide
        action = "enable_rate_limit"

    try:
        scenario = demander_scenario(llm)
    except ValueError:
        # Scénario par défaut en cas d'erreur
        scenario = scenarios[0] if scenarios else None

    actor = "defender" if action in ("restart_node", "enable_rate_limit") else "attacker"

    return {
        "actor": actor,
        "action": action,
        "scenario": scenario,
    }


if __name__ == "__main__":
    import sys
    import json

    variant_str = sys.argv[1] if len(sys.argv) > 1 else "rules"
    try:
        variant = Variant(variant_str)
    except ValueError:
        print(f"Variante invalide : {variant_str}. Utilisez 'rules' ou 'llm'.", file=sys.stderr)
        sys.exit(1)

    # Simuler des alertes et scénarios pour test
    alertes = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "activité réseau suspecte"
    scenarios = ["RPC flood", "spam de transactions invalides", "émission non autorisée", "isolement de pair"]

    result = decide_next_actor(variant, alerts=alertes, scenarios=scenarios)
    print(json.dumps(result, ensure_ascii=False, indent=2))
