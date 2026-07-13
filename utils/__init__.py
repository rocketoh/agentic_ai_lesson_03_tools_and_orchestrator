from typing import Optional
from config import Settings
from .llm import OllamaClient


def get_llm_client(provider: Optional[str] = None):
    """
    Fábrica que devuelve el cliente LLM según el proveedor configurado.

    Args:
        provider: 'ollama' o 'claude'. Si es None, usa Settings.LLM_PROVIDER.

    Returns:
        Una instancia de OllamaClient o ClaudeClient (ambas comparten la
        misma interfaz .chat(messages, tools)).
    """
    provider = (provider or Settings.LLM_PROVIDER).lower()

    if provider == 'claude':
        # Import diferido: solo se necesita 'anthropic' si se usa Claude
        from .claude_client import ClaudeClient
        return ClaudeClient()

    if provider == 'ollama':
        return OllamaClient()

    raise ValueError(
        f"Proveedor desconocido: '{provider}'. Usa 'ollama' o 'claude' en .env"
    )


__all__ = ['OllamaClient', 'get_llm_client']
