"""Marker adapter for speech recognition performed by the browser."""

from app.core.errors import ProviderError


class BrowserSTT:
    name = "browser"
    simulated = False

    async def transcribe(self, audio: bytes, content_type: str = "audio/webm") -> str:
        raise ProviderError("STT runs in the browser; send text instead of audio")
