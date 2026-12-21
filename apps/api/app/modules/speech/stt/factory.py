"""Select the prerecorded STT adapter from existing runtime configuration."""

from __future__ import annotations

import os

from app.core import env_flag
from app.core.errors import ProviderError
from app.modules.speech.stt.adapters.browser import BrowserSTT
from app.modules.speech.stt.adapters.deepgram import DeepgramProvider
from app.modules.speech.stt.adapters.demo import DemoSTT
from app.modules.speech.stt.interfaces import AudioSTTProvider


def get_stt_provider() -> AudioSTTProvider:
    choice = os.getenv("STT_PROVIDER", "auto").strip().lower()
    key = os.getenv("DEEPGRAM_API_KEY", "").strip()

    if choice == "demo" or (choice == "auto" and env_flag("DEMO_MODE")):
        return DemoSTT()
    if choice == "browser" or (choice == "auto" and not key):
        return BrowserSTT()
    if not key:
        raise ProviderError("STT_PROVIDER=deepgram but DEEPGRAM_API_KEY is not set")
    return DeepgramProvider(key, model=os.getenv("DEEPGRAM_MODEL") or None)
