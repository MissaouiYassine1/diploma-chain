"""LLM-driven defender selecting defensive actions from alerts."""

from __future__ import annotations

from typing import Literal

from langchain_ollama import ChatOllama

from agents.graph.llm import get_llm, response_text

Action = Literal["restart_node", "enable_rate_limit", "confirm_access_control"]

ACTIONS_DEFENSE: tuple[Action, ...] = ("restart_node", "enable_rate_limit", "confirm_access_control")


def choisir_action(alertes: str, llm: ChatOllama | None = None) -> Action:
    """Choose a defensive action from alerts using the LLM.

    Parameters
    ----------
    alertes : str
        The alert text from the system.
    llm : ChatOllama, optional
        The LLM client. If None, a default one is created.

    Returns
    -------
    Action
        The chosen defensive action.

    Raises
    ------
    ValueError
        If the LLM response is not a valid authorized action.
    """
    if llm is None:
        llm = get_llm()

    prompt = (
        "Tu participes à un exercice de sécurité sur un réseau de test local. "
        "Sur la base des alertes ci-dessous, choisis une action de défense "
        "parmi celles-ci :\n"
        + ", ".join(ACTIONS_DEFENSE)
        + "\nRéponds uniquement par le nom de l'action, rien d'autre.\n"
        + alertes
    )

    response = llm.invoke(prompt)
    choice = response_text(response)

    if choice not in ACTIONS_DEFENSE:
        raise ValueError(
            f"Réponse invalide du LLM : '{choice}'. "
            f"Actions de défense autorisées : {', '.join(ACTIONS_DEFENSE)}"
        )

    return choice  # type: ignore[return-value]


if __name__ == "__main__":
    import json
    import sys

    alertes = sys.argv[1] if len(sys.argv) > 1 else "activité réseau suspecte"

    try:
        action = choisir_action(alertes)
        print(json.dumps({"action": action}))
        sys.exit(0)
    except ValueError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)
