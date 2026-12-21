"""Select the configured AI provider without silently switching real requests to demo."""

from __future__ import annotations

import os

from app.core import env_flag, settings
from app.core.errors import ProviderError
from app.modules.ai.adapters.demo import DemoAdapter
from app.modules.ai.adapters.groq import GroqAdapter
from app.modules.ai.interfaces import AIProvider


def get_ai_provider(*, force_demo: bool = False) -> AIProvider:
    if force_demo:
        return DemoAdapter()

    choice = os.getenv("LLM_PROVIDER", "auto").strip().lower()
    key = os.getenv("GROQ_API_KEY", "").strip()

    if choice == "demo" or (choice == "auto" and (env_flag("DEMO_MODE") or not key)):
        return DemoAdapter()
    if not key:
        raise ProviderError("LLM_PROVIDER=groq but GROQ_API_KEY is not set")

    return GroqAdapter(
        key,
        base_url=os.getenv("GROQ_BASE_URL") or settings.GROQ_BASE_URL or None,
        model_live=settings.GROQ_FAST_MODEL or None,
        model_report=settings.GROQ_STRONG_MODEL or None,
    )
