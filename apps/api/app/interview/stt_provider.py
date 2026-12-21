"""Deprecated shim - canonical location: app.realtime.stt.streaming."""
from app.realtime.stt.streaming import (
    DeepgramProvider,
    STTProvider,
    STTTranscript,
    STTUnavailable,
)

__all__ = ["DeepgramProvider", "STTProvider", "STTTranscript", "STTUnavailable"]
