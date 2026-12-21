from app.interview import stt_provider as legacy
from app.realtime.stt import streaming as canonical
from app.providers import ProviderError

def test_legacy_stt_shim_points_to_canonical():
    assert legacy.DeepgramProvider is canonical.DeepgramProvider
    assert legacy.STTUnavailable is canonical.STTUnavailable
    assert issubclass(canonical.STTUnavailable, ProviderError)