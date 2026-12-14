"""Client LLM local (Ollama) optionnel pour le routage du contrôleur.

Activé seulement si AGENTS_USE_LLM=1. Modèle : AGENTS_LLM_MODEL (défaut llama3.1:8b).
Sans Ollama, le contrôleur utilise ses règles déterministes (aucun appel réseau).
"""

from __future__ import annotations

import os
from typing import Any


def get_llm(temperature: float = 0.0) -> Any:
    """Renvoyer un client ChatOllama configuré (import paresseux de langchain-ollama)."""
    from langchain_ollama import ChatOllama

    model_name = os.getenv("AGENTS_LLM_MODEL", "llama3.1:8b")
    return ChatOllama(model=model_name, temperature=temperature)
