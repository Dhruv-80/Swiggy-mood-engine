"""
LLM Provider Abstraction Layer.

Provides a unified interface for calling different LLM APIs (OpenAI, Gemini).
The active provider is selected via the LLM_PROVIDER environment variable.

Usage:
    from app.services.llm_provider import get_llm_provider
    provider = get_llm_provider()
    response = provider.generate("Your prompt here")
"""

import os
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Send a prompt to the LLM and return the raw text response.

        Args:
            prompt: The full prompt string to send.

        Returns:
            Raw text response from the LLM.

        Raises:
            LLMProviderError: If the API call fails.
        """
        pass


class LLMProviderError(Exception):
    """Raised when an LLM API call fails."""
    pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider (gpt-4o-mini by default)."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise LLMProviderError("OPENAI_API_KEY is not set in environment.")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def generate(self, prompt: str) -> str:
        try:
            import openai

            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a mood classification assistant. Respond ONLY with valid JSON."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=200,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise LLMProviderError(f"OpenAI API error: {e}") from e


class GeminiProvider(LLMProvider):
    """Google Gemini provider (gemini-2.0-flash by default)."""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise LLMProviderError("GEMINI_API_KEY is not set in environment.")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    def generate(self, prompt: str) -> str:
        try:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            raise LLMProviderError(f"Gemini API error: {e}") from e


# ─── Provider registry ───────────────────────────────────────────

_PROVIDERS = {
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
}


def get_llm_provider() -> LLMProvider:
    """Factory: returns the LLM provider specified by LLM_PROVIDER env var.

    Defaults to 'gemini' if not set.

    Returns:
        An instance of the selected LLMProvider.

    Raises:
        LLMProviderError: If the provider name is unrecognised.
    """
    name = os.getenv("LLM_PROVIDER", "gemini").lower()
    provider_cls = _PROVIDERS.get(name)
    if provider_cls is None:
        raise LLMProviderError(
            f"Unknown LLM_PROVIDER '{name}'. Choose from: {list(_PROVIDERS.keys())}"
        )
    return provider_cls()
