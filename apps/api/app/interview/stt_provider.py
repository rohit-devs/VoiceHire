"""Deprecated import shim for the canonical streaming STT adapter."""
from app.modules.speech.stt.streaming import (
    DeepgramStreamingProvider as DeepgramProvider,
    STTUnavailable,
)
from app.modules.speech.stt.interfaces import STTProvider, STTTranscript

__all__ = ["DeepgramProvider", "STTProvider", "STTTranscript", "STTUnavailable"]
