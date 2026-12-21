"""Provider contract and normalized completion metadata for AI workflows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.core.errors import ProviderError


class LLMUnavailable(ProviderError):
    """Compatibility error for unavailable language-model providers."""


@dataclass(frozen=True)
class Completion:
    text: str
    prompt_tokens: int
    completion_tokens: int
    provider: str = ""
    model: str = ""


class AIProvider(Protocol):
    name: str
    simulated: bool
    model_live: str
    model_report: str

    def model_for(self, purpose: str) -> str: ...

    async def complete(
        self,
        *,
        session_id: str,
        system_prompt: str,
        user_content: str,
        max_tokens: int,
        purpose: str = "live",
        temperature: float = 0.4,
    ) -> Completion: ...


LLMProvider = AIProvider
