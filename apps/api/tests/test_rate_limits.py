"""Rate limits, body-size guard, WS connection cap."""
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.rate_limit import reset_rate_limits


@pytest.fixture(autouse=True)
def _reset():
    reset_rate_limits()
    yield
    reset_rate_limits()


def test_oversized_body_rejected_413():
    client = TestClient(app, raise_server_exceptions=False)
    big = "x" * (settings.RATE_LIMIT_MAX_BODY_BYTES + 1)
    r = client.post(
        "/api/interviews/sessions",
        content=big,
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 413


def test_rate_limit_returns_429_after_burst(monkeypatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_REQUESTS_PER_MINUTE", 3)
    client = TestClient(app, raise_server_exceptions=False)
    statuses = [client.get("/api/interviews/sessions").status_code for _ in range(5)]
    assert 429 in statuses


def test_ws_connection_cap_setting():
    assert settings.RATE_LIMIT_WS_MAX_CONNECTIONS_PER_SESSION == 5
    assert settings.RATE_LIMIT_WS_MAX_EVENTS_PER_MINUTE == 120
