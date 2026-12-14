"""Nœud superviseur (routage) pour le pattern supervisor de LangGraph.

Pattern *supervisor* : décide quel acteur (attaquant/défenseur/end)
va s'exécuter ensuite en se basant sur l'historique des actions
et le compteur d'itérations.
"""

from __future__ import annotations

import logging
from typing import Literal

from langchain_core.outputs generations import Generation
from langchain_core.tools import tool

from agents.graph.llm import get_llm
from agents.graph.state import GraphState

logger = logging.getLogger(__name__)


def supervisor_node(state: GraphState) -> GraphState:
    """Pattern supervisor LangGraph.

    Règles :
    - Si iteration_count >= max_iterations → next_actor = "end"
    - Sinon, invoker le LLM avec un prompt de routage et une sortie structurée
      contrainte (next_actor parmi attacker/defender/end)
    - Incrémente iteration_count
    """
    from agents.graph.state import GraphState as GS  # avoid circular

    # Arrêt si on a atteint le nombre maximal d'itérations
    if state.iteration_count >= state.max_iterations:
        logger.info("Supervisor: atteinte de max_iterations=%s, arrêt", state.max_iterations)
        return state.model_copy(
            update={"next_actor": "end", "iteration_count": state.iteration_count}
        )

    # Prompt de routage vers le prochain acteur
    prompt = f"""
    Tu es un agent de sécurité testant un grape multi-agents LangGraph.
    État actuel :
    - next_actor actuel : {state.next_actor}
    - iteration_count : {state.iteration_count}/{state.max_iterations}
    - attack_history (derniers scénarios) : {state.attack_history[-3:] if state.attack_history else []}
    - defense_history (actions de défense) : {state.defense_history[-2:] if state.defense_history else []}
    - latest_monitor_metrics : {state.latest_monitor_metrics}

    Sur la base de l'historique ci-dessus, quel est le prochain acteur à invoquer ?
    Réponds UNIQUEMENT par un JSON valide contenant la clé "next_actor" dont la valeur
    est l'une des suivantes : "attacker", "defender", "end".

    Ne dépasse jamais max_iterations. Si une attaque récente a échoué (taux d'échec élevé),
    préférer invoquer le défenseur. Si le défenseur a agi récemment, considérer une nouvelle attaque.
    """

    try:
        llm = get_llm(temperature=0.0)
        response = llm.invoke(prompt)

        # Extraire le JSON de la réponse
        import json as _json

        response_text = response.content if hasattr(response, "content") else str(response)
        # Chercher le JSON dans la réponse
        start_idx = response_text.find("{")
        end_idx = response_text.rfind("}")
        if start_idx >= 0 and end_idx > start_idx:
            json_str = response_text[start_idx : end_idx + 1]
            parsed = _json.loads(json_str)
            next_actor = parsed.get("next_actor", "attacker")
        else:
            next_actor = "attacker"

        # Valider la valeur
        if next_actor not in ("attacker", "defender", "end"):
            next_actor = "attacker"

        logger.info(
            "Supervisor: routage → next_actor=%s (itération %s/%s)",
            next_actor,
            state.iteration_count + 1,
            state.max_iterations,
        )

        return state.model_copy(
            update={
                "next_actor": next_actor,
                "iteration_count": state.iteration_count + 1,
            }

        )
    except Exception as e:
        logger.error("Supervisor: erreur lors du routage : %s", e, exc_info=True)
        # En cas d'erreur, privilégier le défenseur pour la résilience
        return state.model_copy(
            update={
                "next_actor": "defender",
                "iteration_count": state.iteration_count + 1,
            }
        )