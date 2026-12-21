from app.interview.llm_provider import LLMUnavailable
from app.providers import ProviderError

def test_legacy_llm_unavailable_is_provider_error():
    assert issubclass(LLMUnavailable, ProviderError)
    err = LLMUnavailable("Groq is temporarily unavailable.")
    assert isinstance(err, ProviderError)