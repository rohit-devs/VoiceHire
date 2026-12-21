import asyncio
import json

import httpx
import pytest

from app.core import ProviderError
from app.modules.ai.adapters.groq import GroqAdapter


@pytest.mark.asyncio
async def test_groq_adapter_returns_normalized_completion_metadata():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "A specific question?"}}]},
        )

    provider = GroqAdapter(
        "test-key",
        model_live="live-model",
        model_report="report-model",
        transport=httpx.MockTransport(handler),
    )

    result = await provider.complete(
        session_id="session-1",
        system_prompt="System",
        user_content="User",
        max_tokens=200,
        purpose="report",
    )

    assert result.text == "A specific question?"
    assert result.provider == "groq"
    assert result.model == "report-model"
    assert result.prompt_tokens == 3
    assert result.completion_tokens == 5
    assert seen["model"] == "report-model"
    assert seen["max_tokens"] == 200


@pytest.mark.asyncio
async def test_groq_adapter_retries_quota_once_then_raises_provider_error(monkeypatch):
    calls = []
    delays = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(429, headers={"retry-after": "0"})

    async def sleep(delay: float) -> None:
        delays.append(delay)

    monkeypatch.setattr("app.modules.ai.adapters.groq.asyncio.sleep", sleep)
    provider = GroqAdapter("test-key", transport=httpx.MockTransport(handler))

    with pytest.raises(ProviderError, match="groq error 429") as error:
        await provider.complete(
            session_id="session-2",
            system_prompt="System",
            user_content="User",
            max_tokens=100,
        )

    assert len(calls) == 2
    assert delays == [0.0]
    assert error.value.status == 429
    assert "free-tier" in error.value.user_message
