from app.core import settings
from app.modules.ai import get_ai_provider

def test_factory_respects_fast_strong_model_names(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "x" * 30)
    monkeypatch.setenv("DEMO_MODE", "")
    monkeypatch.setattr(settings, "GROQ_FAST_MODEL", "my-fast-model")
    monkeypatch.setattr(settings, "GROQ_STRONG_MODEL", "my-strong-model")
    monkeypatch.setenv("GROQ_MODEL_LIVE", "old-should-be-ignored")
    monkeypatch.setenv("GROQ_MODEL_REPORT", "old-should-be-ignored")

    provider = get_ai_provider()
    assert provider.model_live == "my-fast-model"
    assert provider.model_report == "my-strong-model"