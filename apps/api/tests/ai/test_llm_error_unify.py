from app.modules.ai import LLMUnavailable
from app.core import ProviderError

def test_legacy_llm_unavailable_is_provider_error():
    assert issubclass(LLMUnavailable, ProviderError)
    err = LLMUnavailable("Groq is temporarily unavailable.")
    assert isinstance(err, ProviderError)