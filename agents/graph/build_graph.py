"""Graph builder with controller variant selection."""

from __future__ import annotations

import os
from typing import Literal

from agents.graph.llm import get_llm
from agents.defender.llm_agent import choisir_action
from agents.attacker.llm_agent import demander_scenario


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
        # (implémentation simplifiée pour la comparaison)
        return {
            "variant": "rules",
            "attacker": "rule_based",
            "defender": "rule_based",
            "controller": "rule_based",
        }
    else:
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

    Returns
    -------
    dict
        Dictionary with the actor and action to take.
    """
    if variant == "rules":
        return {
            "actor": "defender",
            "action": "enable_rate_limit",
        }
    else:  # "llm"
        if alerts is None:
            raise ValueError("Alertes requises pour le variant LLM")
        if scenarios is None:
            raise ValueError("Scénarios requis pour le variant LLM")

        llm = get_llm(temperature=0.0)
        action = choisir_action(alertes, llm)
        scenario = demander_scenario(llm)

        return {
            "actor": "defender" if action in ("restart_node", "enable_rate_limit") else "attacker",
            "action": action,
            "scenario": scenario,
        }


if __name__ == "__main__":
    # Support option via environment variable AGENTS_VARIANT
    variant = os.getenv("AGENTS_VARIANT", "rules")
    graph = build_graph(variant=variant)
    print(f"Graph built with variant: {graph['variant']}")
