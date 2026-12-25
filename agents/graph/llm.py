"""Client LLM local (Ollama) optionnel pour le routage et les agents LLM.

Activé pour le contrôleur seulement si AGENTS_USE_LLM=1. Modèle : AGENTS_LLM_MODEL
(défaut llama3.1:8b). Sans Ollama, le contrôleur utilise ses règles déterministes
(aucun appel réseau).

`DryRunLLM` est un substitut hors ligne et déterministe : il permet de faire tourner le
graphe et le banc sans Ollama. Ses réponses sont codées en dur, donc ses résultats valident le
harnais, pas la qualité d'un vrai LLM.
"""

from __future__ import annotations

import os
from typing import Any

DEFAULT_MODEL = "llama3.1:8b"
DEFAULT_BASE_URL = "http://127.0.0.1:11434"


def get_llm(
    temperature: float = 0.0,
    model: str | None = None,
    base_url: str | None = None,
) -> Any:
    """Renvoyer un client ChatOllama configuré (import paresseux de langchain-ollama)."""
    from langchain_ollama import ChatOllama

    model_name = model or os.getenv("AGENTS_LLM_MODEL", DEFAULT_MODEL)
    return ChatOllama(
        model=model_name,
        temperature=temperature,
        base_url=base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL),
    )


def response_text(response: object) -> str:
    """Extraire le texte d'une réponse LLM (AIMessage, chaîne ou objet de test)."""
    content = getattr(response, "content", None)
    if isinstance(content, str):
        return content.strip()
    if content is not None:
        return str(content).strip()
    if hasattr(response, "strip"):
        return str(response.strip())
    return str(response).strip()


class _StubResponse:
    """Réponse minimale, au même format qu'un message LangChain (attribut `content`)."""

    def __init__(self, content: str):
        self.content = content


class DryRunLLM:
    """Substitut déterministe hors ligne, utilisé en dry_run.

    Il lit seulement la partie utile du prompt (le contexte pour l'attaquant, l'alerte pour le
    défenseur), jamais la liste des choix : sinon chaque mot de la liste fausserait la réponse.
    """

    temperature = 0.0

    def invoke(self, prompt: str) -> _StubResponse:
        if "action de défense" in prompt:
            return _StubResponse(self._defender_choice(self._after_marker(prompt, "rien d'autre.\n")))
        if "Contexte : " not in prompt:
            return _StubResponse("RPC flood")
        context = prompt.split("Contexte : ", 1)[1].split("\nRéponds", 1)[0]
        return _StubResponse(self._attacker_choice(context))

    @staticmethod
    def _after_marker(prompt: str, marker: str) -> str:
        return prompt.split(marker, 1)[1] if marker in prompt else prompt

    @staticmethod
    def _defender_choice(alert: str) -> str:
        lower = alert.lower()
        if "flux massif" in lower or "transactions" in lower:
            return "enable_rate_limit"
        if "émettre" in lower or "non autorisé" in lower:
            return "confirm_access_control"
        return "restart_node"

    @staticmethod
    def _attacker_choice(context: str) -> str:
        lower = context.lower()
        if "flux massif" in lower:
            return "RPC flood"
        if "transactions" in lower:
            return "spam de transactions invalides"
        if "émettre" in lower:
            return "émission non autorisée"
        if "validateur" in lower or "isolé" in lower:
            return "isolement de pair"
        return "RPC flood"
