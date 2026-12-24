"""Client LLM local (Ollama) optionnel pour le routage et les agents LLM.

Activé pour le contrôleur seulement si AGENTS_USE_LLM=1. Modèle : AGENTS_LLM_MODEL
(défaut llama3.1:8b). Sans Ollama, le contrôleur utilise ses règles déterministes
(aucun appel réseau).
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
