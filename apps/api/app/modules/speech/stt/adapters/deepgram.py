"""Deepgram prerecorded audio transcription adapter."""

from __future__ import annotations

from typing import Optional

import httpx

from app.core.errors import ProviderError

DEEPGRAM_URL = "https://api.deepgram.com/v1/listen"
DEFAULT_MODEL = "nova-3"


class DeepgramProvider:
    name = "deepgram"
    simulated = False

    def __init__(
        self,
        api_key: str,
        *,
        model: Optional[str] = None,
        timeout: float = 30.0,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self.api_key = api_key
        self.model = model or DEFAULT_MODEL
        self.timeout = timeout
        self._transport = transport

    async def transcribe(self, audio: bytes, content_type: str = "audio/webm") -> str:
        if not audio:
            return ""
        params = {"model": self.model, "smart_format": "true", "language": "en"}
        headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": content_type,
        }
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout, transport=self._transport
            ) as client:
                response = await client.post(
                    DEEPGRAM_URL, params=params, headers=headers, content=audio
                )
        except httpx.HTTPError as exc:
            raise ProviderError(f"deepgram network error: {exc}", retryable=True) from exc

        if response.status_code != 200:
            raise ProviderError(
                f"deepgram error {response.status_code}",
                status=response.status_code,
                retryable=response.status_code in {429, 500, 502, 503, 504},
            )
        try:
            data = response.json()
            return data["results"]["channels"][0]["alternatives"][0]["transcript"].strip()
        except (KeyError, IndexError, ValueError) as exc:
            raise ProviderError("deepgram returned an unexpected response") from exc
