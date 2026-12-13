"""Client Ollama pour les agents LangGraph."""

from __future__ import annotations

import os
from typing import Any

from langchain_ollama import ChatOllama


def get_llm(temperature: float = 0.0) -> ChatOllama:
    """Retourner un client ChatOllima configuré.

    Le modèle est lu depuis la variable d'environnement
    AGENTS_LLM_MODEL, par défaut 'llama3.1:8b'.
    """
    model_name = os.getenv("AGENTS_LLM_MODEL", "llama3.1:8b")
    return ChatOllama(model=model_name, temperature=temperature)