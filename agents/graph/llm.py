"""LLM client for agent use, reused by LLM attackers and defenders."""

from __future__ import annotations

import os

from langchain_ollama import ChatOllama

DEFAULT_MODEL = "llama3.1:8b"
DEFAULT_BASE_URL = "http://127.0.0.1:11434"


def get_llm(
    temperature: float = 0.0,
    model: str = DEFAULT_MODEL,
    base_url: str | None = None,
) -> ChatOllama:
    """Return a ChatOllama instance configured for the project.

    The model is pulled from Ollama: `llama3.1:8b`.
    Temperature is fixed to 0 for deterministic (reproducible) decisions.

    Parameters
    ----------
    temperature : float
        Sampling temperature, defaults to 0.0.
    model : str
        Ollama model name, defaults to ``llama3.1:8b``.
    base_url : str, optional
        Ollama URL, defaults to ``OLLAMA_BASE_URL`` or ``127.0.0.1:11434``.

    Returns
    -------
    ChatOllama
        Configured LLM client.
    """
    return ChatOllama(
        model=model,
        temperature=temperature,
        base_url=base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL),
    )


def response_text(response: object) -> str:
    """Extract the text content from an LLM response.

    Handles LangChain ``AIMessage`` objects (``content`` attribute) as well as
    plain strings and simple mock objects used in tests.

    Parameters
    ----------
    response : object
        The value returned by ``llm.invoke``.

    Returns
    -------
    str
        Stripped text content.
    """
    content = getattr(response, "content", None)
    if isinstance(content, str):
        return content.strip()
    if content is not None:
        return str(content).strip()
    if hasattr(response, "strip"):
        return str(response.strip())
    return str(response).strip()
