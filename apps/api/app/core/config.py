"""Backend settings loaded from environment or the repository .env file."""

import os
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]


def env_flag(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in {"1", "true", "yes", "on"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPOSITORY_ROOT / ".env.local", REPOSITORY_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",  # CRITICAL: ignore NEXT_PUBLIC_* and unknown vars
    )

    # ── Runtime ──
    APP_ENV: str = "production"
    DEMO_MODE: bool = False

    # ── Database ──
    DATABASE_URL: str = "sqlite+aiosqlite:///./voicehire_local.db"

    # ── AI ──
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_FAST_MODEL: str = "llama-3.1-8b-instant"
    GROQ_STRONG_MODEL: str = "llama-3.3-70b-versatile"
    DEEPGRAM_API_KEY: str = ""
    DEEPGRAM_MODEL: str = "nova-3"
    EVALUATION_RUBRIC_WEIGHTS: str = ""

    # ── Agora ──
    AGORA_APP_ID: str = ""
    AGORA_APP_CERTIFICATE: str = ""
    AGORA_TOKEN_EXPIRATION: int = 3600

    # ── Clerk ──
    CLERK_SECRET_KEY: str = ""
    CLERK_JWT_JWKS_URL: str = ""

    # ── CORS / Hosts ──
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    ALLOWED_HOSTS: str = "localhost,127.0.0.1,*.vercel.app"

    # ── Rate limits ──
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 300
    RATE_LIMIT_AI_REQUESTS_PER_MINUTE: int = 60
    RATE_LIMIT_MAX_BODY_BYTES: int = 1_048_576  # 1 MB for JSON; /api/stt has its own 12 MB audio cap
    RATE_LIMIT_WS_MAX_CONNECTIONS_PER_SESSION: int = 5
    RATE_LIMIT_WS_MAX_EVENTS_PER_MINUTE: int = 120
    RATE_LIMIT_WS_MAX_MESSAGE_BYTES: int = 8192

    @property
    def cors_origins_list(self) -> List[str]:
        return [x.strip() for x in self.CORS_ORIGINS.split(",") if x.strip()]

    @property
    def allowed_hosts_list(self) -> List[str]:
        return [x.strip() for x in self.ALLOWED_HOSTS.split(",") if x.strip()]

    @property
    def groq_enabled(self) -> bool:
        return bool(self.GROQ_API_KEY) and len(self.GROQ_API_KEY) > 20

    @property
    def deepgram_enabled(self) -> bool:
        return bool(self.DEEPGRAM_API_KEY) and len(self.DEEPGRAM_API_KEY) > 20

    @property
    def agora_enabled(self) -> bool:
        return bool(
            self.AGORA_APP_ID
            and self.AGORA_APP_CERTIFICATE
            and len(self.AGORA_APP_ID) == 32
        )

    @property
    def clerk_enabled(self) -> bool:
        return bool(
            self.CLERK_SECRET_KEY
            and not self.CLERK_SECRET_KEY.startswith("sk_test_placeholder")
            and len(self.CLERK_SECRET_KEY) > 20
        )

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.strip().lower() == "development"

    @property
    def demo_allowed(self) -> bool:
        # Demo auth ONLY in development. Production/staging + DEMO_MODE = fail closed.
        return self.DEMO_MODE and self.is_development

    @property
    def is_postgres(self) -> bool:
        return self.DATABASE_URL.startswith("postgresql")

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.strip().lower() == "production"

    def validate_production_config(self) -> None:
        """Fail fast in production if any security setting is unsafe.

        Returns None when valid. Raises ValueError with ALL problems
        listed, so deployer fixes everything in one go.
        """
        if not self.is_production:
            return
        errors: List[str] = []

        # 1. Demo auth must be off
        if self.DEMO_MODE:
            errors.append("DEMO_MODE must be false in production")

        # 2. Postgres only - no SQLite
        if not self.is_postgres:
            errors.append(
                "DATABASE_URL must use PostgreSQL in production "
                f"(got: {self.DATABASE_URL.split('://')[0] if '://' in self.DATABASE_URL else 'unset'})"
            )

        # 3. Clerk must be properly configured
        if not self.CLERK_SECRET_KEY or self.CLERK_SECRET_KEY.startswith("sk_test_placeholder"):
            errors.append("CLERK_SECRET_KEY must be set to a real key in production")
        elif len(self.CLERK_SECRET_KEY) <= 20:
            errors.append("CLERK_SECRET_KEY is too short in production")
        if not self.CLERK_JWT_JWKS_URL:
            errors.append("CLERK_JWT_JWKS_URL must be set in production")
        elif not self.CLERK_JWT_JWKS_URL.startswith("https://"):
            errors.append("CLERK_JWT_JWKS_URL must use https:// in production")

        # 4. CORS - no wildcard, no localhost, https only
        origins = self.cors_origins_list
        if not origins:
            errors.append("CORS_ORIGINS must not be empty in production")
        if "*" in origins:
            errors.append("CORS_ORIGINS must not contain '*' in production")
        for origin in origins:
            if (
                origin in ("http://localhost:3000", "http://127.0.0.1:3000")
                or "localhost" in origin
                or "127.0.0.1" in origin
            ):
                errors.append(
                    f"CORS_ORIGINS must not contain localhost in production (got: {origin})"
                )
            elif not origin.startswith("https://"):
                errors.append(f"CORS_ORIGINS must use https:// in production (got: {origin})")

        # 5. Allowed hosts - no wildcard-only, no localhost
        hosts = self.allowed_hosts_list
        if not hosts:
            errors.append("ALLOWED_HOSTS must not be empty in production")
        if "*" in hosts:
            errors.append("ALLOWED_HOSTS must not contain '*' in production")
        for host in hosts:
            if host in ("localhost", "127.0.0.1"):
                errors.append(f"ALLOWED_HOSTS must not contain {host} in production")

        if errors:
            raise ValueError(
                "Production security configuration is invalid:\n- " + "\n- ".join(errors)
            )


settings = Settings()