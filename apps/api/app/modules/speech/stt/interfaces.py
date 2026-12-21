"""Contracts for prerecorded and streaming speech-to-text providers."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from typing import Protocol


class AudioSTTProvider(Protocol):
    name: str
    simulated: bool

    async def transcribe(self, audio: bytes, content_type: str = "audio/webm") -> str: ...


@dataclass(frozen=True)
class STTTranscript:
    text: str
    is_final: bool
    speech_final: bool


class StreamingSTTProvider(Protocol):
    async def transcribe(
        self,
        audio_chunks: AsyncIterator[bytes],
        on_transcript: Callable[[STTTranscript], Awaitable[None]],
    ) -> None: ...


STTProvider = StreamingSTTProvider
