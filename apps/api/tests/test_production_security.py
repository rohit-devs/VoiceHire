"""Production security config must fail fast on unsafe settings."""
import pytest
from app.config import Settings

def _prod(**overrides):
    base = dict(
        APP_ENV="production",
        DEMO_MODE=False,
        DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/voicehire",
        CLERK_SECRET_KEY="sk_live_" + "x" * 30,
        CLERK_JWT_JWKS_URL="https://clerk.example.com/.well-known/jwks.json",
        CORS_ORIGINS="https://app.voicehire.ai",
        ALLOWED_HOSTS="app.voicehire.ai,api.voicehire.ai",
    )
    base.update(overrides)
    return Settings(**base)

def test_valid_production_config_passes():
    _prod().validate_production_config()

def test_production_blocks_demo_mode():
    with pytest.raises(ValueError, match="DEMO_MODE"):
        _prod(DEMO_MODE=True).validate_production_config()

def test_production_rejects_sqlite():
    with pytest.raises(ValueError, match="PostgreSQL"):
        _prod(DATABASE_URL="sqlite+aiosqlite:///./voicehire.db").validate_production_config()

def test_production_requires_clerk():
    with pytest.raises(ValueError, match="CLERK_SECRET_KEY"):
        _prod(CLERK_SECRET_KEY="").validate_production_config()
    with pytest.raises(ValueError, match="CLERK_JWT_JWKS_URL"):
        _prod(CLERK_JWT_JWKS_URL="").validate_production_config()
    with pytest.raises(ValueError, match="https"):
        _prod(CLERK_JWT_JWKS_URL="http://clerk.example.com/.well-known/jwks.json").validate_production_config()

def test_production_rejects_wildcard_cors_and_hosts():
    with pytest.raises(ValueError, match="CORS_ORIGINS"):
        _prod(CORS_ORIGINS="*").validate_production_config()
    with pytest.raises(ValueError, match="localhost"):
        _prod(CORS_ORIGINS="http://localhost:3000").validate_production_config()
    with pytest.raises(ValueError, match="ALLOWED_HOSTS"):
        _prod(ALLOWED_HOSTS="*").validate_production_config()

def test_development_is_not_validated():
    # Dev can still use demo + sqlite + localhost CORS
    Settings(APP_ENV="development", DEMO_MODE=True).validate_production_config()