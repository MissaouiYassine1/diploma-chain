"""LLM client for agent use, reused by LLM attackers and defenders."""

from __future__ import annotations

from langchain_ollama import ChatOllama


def get_llm(temperature: float = 0.0) -> ChatOllama:
    """Return a ChatOllama instance configured for the project.

    The model is pulled from Ollama: `llama3.1:8b`.
    Temperature is fixed to 0 for deterministic (reproducible) decisions.

    Returns
    -------
    ChatOllama
        Configured LLM client.
    """
    return ChatOllama(
        model="llama3.1:8b",
        temperature=temperature,
        format="json",
    )
