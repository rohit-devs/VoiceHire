"""Errors shared by external provider adapters."""

from typing import Optional


class ProviderError(Exception):
    """Raised when a provider fails; ``user_message`` is safe to show to clients."""

    def __init__(
        self,
        message: str,
        *,
        status: Optional[int] = None,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.retryable = retryable

    @property
    def user_message(self) -> str:
        if self.status == 429:
            return (
                "The AI service is at its free-tier limit right now. "
                "Please wait a minute, switch to text answers, or use demo mode."
            )
        if self.retryable:
            return "The AI service is temporarily unavailable. Please try again."
        return "The AI service could not complete this request."
