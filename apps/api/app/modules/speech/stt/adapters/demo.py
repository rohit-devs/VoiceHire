"""Explicit simulated transcription adapter."""


class DemoSTT:
    name = "demo"
    simulated = True

    async def transcribe(self, audio: bytes, content_type: str = "audio/webm") -> str:
        return "[Simulated transcript] I led a project and delivered it on time."
