"""Groq's OpenAI-compatible chat-completions adapter."""

from __future__ import annotations

import asyncio
import math
import os
from typing import Optional

import httpx

from app.core.errors import ProviderError
from app.modules.ai.interfaces import Completion

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL_LIVE = "llama-3.1-8b-instant"
DEFAULT_MODEL_REPORT = "llama-3.3-70b-versatile"
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def _retry_delay(response: httpx.Response) -> float:
    raw = response.headers.get("retry-after", "")
    try:
        return min(max(float(raw), 0.0), 5.0)
    except ValueError:
        return 1.0


class GroqAdapter:
    name = "groq"
    simulated = False

    def __init__(
        self,
        api_key: str,
        *,
        base_url: Optional[str] = None,
        model_live: Optional[str] = None,
        model_report: Optional[str] = None,
        timeout: float = 30.0,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.model_live = model_live or DEFAULT_MODEL_LIVE
        self.model_report = model_report or DEFAULT_MODEL_REPORT
        self.timeout = timeout
        self._transport = transport

    def model_for(self, purpose: str) -> str:
        return self.model_report if purpose == "report" else self.model_live

    async def complete(
        self,
        *,
        session_id: str,
        system_prompt: str,
        user_content: str,
        max_tokens: int,
        purpose: str = "live",
        temperature: float = 0.4,
    ) -> Completion:
        model = self.model_for(purpose)
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        last_error: Optional[ProviderError] = None

        for attempt in range(2):
            delay = 1.0
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout, transport=self._transport
                ) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        json=payload,
                        headers=headers,
                    )
            except httpx.HTTPError as exc:
                last_error = ProviderError(f"groq network error: {exc}", retryable=True)
            else:
                if response.status_code == 200:
                    try:
                        text = response.json()["choices"][0]["message"]["content"].strip()
                    except (KeyError, IndexError, ValueError) as exc:
                        raise ProviderError("groq returned an unexpected response") from exc
                    completion = Completion(
                        text=text,
                        prompt_tokens=math.ceil((len(system_prompt) + len(user_content)) / 4),
                        completion_tokens=math.ceil(len(text) / 4),
                        provider=self.name,
                        model=model,
                    )
                    return completion

                retryable = response.status_code in RETRYABLE_STATUS
                last_error = ProviderError(
                    f"groq error {response.status_code}",
                    status=response.status_code,
                    retryable=retryable,
                )
                if not retryable:
                    raise last_error
                delay = _retry_delay(response)

            if attempt == 0:
                await asyncio.sleep(delay)

        assert last_error is not None
        raise last_error
