"""LLM-driven attacker choosing among scenarios."""

from __future__ import annotations

from typing import Literal

from langchain_ollama import ChatOllama

from agents.graph.llm import get_llm, response_text

Scenario = Literal[
    "RPC flood",
    "spam de transactions invalides",
    "émission non autorisée",
    "isolement de pair",
]

SCENARIOS: tuple[Scenario, ...] = (
    "RPC flood",
    "spam de transactions invalides",
    "émission non autorisée",
    "isolement de pair",
)

ACTIONS_AUTHORISEES = ("lancer", "observer", "annuler")

# Libellé LLM -> primitive d'attaque (agents/attacker/scenarios.py) et réciproque.
PRIMITIVE_BY_SCENARIO: dict[str, str] = {
    "RPC flood": "rpc_flood",
    "spam de transactions invalides": "invalid_tx_spam",
    "émission non autorisée": "unauthorized_issue",
    "isolement de pair": "peer_isolation",
}
SCENARIO_BY_PRIMITIVE: dict[str, str] = {v: k for k, v in PRIMITIVE_BY_SCENARIO.items()}

# Contexte décrivant chaque scénario, donné aux deux variantes (attaquant et défenseur).
SCENARIO_CONTEXTS: dict[str, str] = {
    "RPC flood": "Le nœud RPC reçoit un flux massif de requêtes eth_blockNumber.",
    "spam de transactions invalides": "De nombreuses transactions brutes mal formées arrivent au nœud.",
    "émission non autorisée": "Un compte non autorisé tente d'émettre un diplôme.",
    "isolement de pair": "Un validateur est isolé du réseau.",
}


def demander_scenario(
    llm: ChatOllama | None = None,
    contexte: str | None = None,
) -> Scenario:
    """Ask the LLM to choose a scenario among the authorized ones.

    Parameters
    ----------
    llm : ChatOllama, optional
        LLM client. A default one is created when omitted.
    contexte : str, optional
        Optional alert/context describing the situation under test.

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
        "Tu participes à un exercice de sécurité sur un réseau de test local. "
        "Choisis le scénario de test parmi cette liste :\n"
        + "\n".join(f"- {s}" for s in SCENARIOS)
    )
    if contexte:
        prompt += f"\nContexte : {contexte}"
    prompt += "\nRéponds uniquement par le nom exact du scénario choisi."

    response = llm.invoke(prompt)
    choice = response_text(response)

    if choice not in SCENARIOS:
        raise ValueError(
            f"Réponse invalide du LLM : '{choice}'. "
            f"Scénarios autorisés : {', '.join(SCENARIOS)}"
        )

    return choice  # type: ignore[return-value]


if __name__ == "__main__":
    import sys

    try:
        scenario = demander_scenario()
        print(f"Scénario choisi : {scenario}")
        sys.exit(0)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)
