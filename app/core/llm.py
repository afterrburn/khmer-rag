"""LLM provider factory. Supports Gemini, Anthropic, and OpenAI."""

from llama_index.core.llms import LLM

from app.core.config import settings


def get_llm() -> LLM:
    """Get LLM based on LLM_PROVIDER config."""
    provider = settings.LLM_PROVIDER.lower()

    if provider == "gemini":
        from llama_index.llms.google_genai import GoogleGenAI

        return GoogleGenAI(
            model=settings.LLM_MODEL,
            api_key=settings.GOOGLE_API_KEY or None,
            temperature=settings.LLM_TEMPERATURE,
        )
    elif provider == "anthropic":
        from llama_index.llms.anthropic import Anthropic

        return Anthropic(
            model=settings.LLM_MODEL,
            api_key=settings.ANTHROPIC_API_KEY,
            temperature=settings.LLM_TEMPERATURE,
        )
    elif provider == "openai":
        from llama_index.llms.openai import OpenAI

        return OpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=settings.LLM_TEMPERATURE,
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}. Use 'gemini', 'anthropic', or 'openai'")
