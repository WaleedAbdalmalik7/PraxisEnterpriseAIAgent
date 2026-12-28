"""LLM provider package — abstract interface + factory."""
from praxis.llm.base import LLMProvider,LLMResponse,Message
from praxis.llm.providers.openai_compatible import OpenAICompatibleProvider

_provider_instance: LLMProvider | None = None
def get_llm_provider() -> LLMProvider:
    """Factory: returns the configured LLM provider (cached)."""
    global _provider_instance
    if _provider_instance is None:
        from praxis.core.config import get_settings
        provider_name=get_settings().llm_provider
        if provider_name in {"groq","openai","anthropic"}:
            _provider_instance=OpenAICompatibleProvider()
        else:
            raise ValueError(f"Unknown llm provider:{provider_name}")
    return _provider_instance
def reset_llm_provider() -> None:
    """Clears the cached provider — useful in tests."""
    global _provider_instance
    _provider_instance = None

__all__ = ["LLMProvider", "Message", "LLMResponse",
    "get_llm_provider", "reset_llm_provider",]