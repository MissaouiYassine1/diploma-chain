"""LLM-driven attacker choosing among scenarios."""

from __future__ import annotations

from typing import Literal

from langchain_ollama import ChatOllama

from agents.graph.llm import get_llm

Scenario = Literal["RPC flood", "spam de transactions invalides", "émission non autorisée", "isolement de pair"]

SCENARIOS: tuple[Scenario, ...] = (
    "RPC flood",
    "spam de transactions invalides",
    "émission non autorisée",
    "isolement de pair",
)

ACTIONS_AUTHORISEES = ("lancer", "observer", "annuler")


def demander_scénario(llm: ChatOllama | None = None) -> Scenario:
    """Ask the LLM to choose a scenario among the authorized ones.

    Returns
    -------
    Scenario
        The chosen scenario.

    Raises
    ------
    ValueError
        If the LLM response is not a valid scenario.
    """
    if llm is None:
        llm = get_llm()

    prompt = (
        "Tu es un attaquant. Choisis un scénario parmi ceux-ci :\n"
        + "\n".join(f"- {s}" for s in SCENARIOS)
        + "\nRéponds uniquement par le nom du scénario."
    )

    response = llm.invoke(prompt)
    choice = response.strip() if hasattr(response, "strip") else str(response).strip()

    if choice not in SCENARIOS:
        raise ValueError(
            f"Réponse invalide du LLM : '{choice}'. "
            f"Scénarios autorisés : {', '.join(SCENARIOS)}"
        )

    return choice


if __name__ == "__main__":
    import sys

    try:
        scenario = demander_scénario()
        print(f"Scénario choisi : {scenario}")
        sys.exit(0)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)
