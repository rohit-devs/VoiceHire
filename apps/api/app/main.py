"""
FastAPI entry point. Boots even if database, AI, or voice services are down.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core import settings
from app.infrastructure import init_db, close_db
from app.core import RateLimitMiddleware
from app.api.routers import health, agora, interviews, evaluations, users, phase4, agora_events, stt


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown events."""
    print("[Startup] VoiceHire backend starting...")
    # Fail fast: never boot in production with unsafe settings.
    settings.validate_production_config()
    await init_db()
    yield
    await close_db()
    print("[Shutdown] VoiceHire backend stopped.")


app = FastAPI(
    title="VoiceHire API",
    description="Real-time AI interview performance engine",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Trusted Hosts ──
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.allowed_hosts_list,
)

# ── Rate limits + body-size guard ──
app.add_middleware(RateLimitMiddleware)

# ── Routers ──
app.include_router(health.router, prefix="/api/health")
app.include_router(stt.router, prefix="/api/stt")
app.include_router(agora.router, prefix="/api/agora")
app.include_router(interviews.router, prefix="/api/interviews")
app.include_router(evaluations.router, prefix="/api/evaluations")
app.include_router(users.router, prefix="/api/users")
app.include_router(phase4.router, prefix="/api/candidates")
app.include_router(agora_events.router, prefix="/api/agora/events")


@app.get("/")
async def root():
    return {
        "service": "VoiceHire API",
        "status": "running",
        "mode": "live" if not settings.DEMO_MODE else "demo",
        "features": {
            "groq": settings.groq_enabled,
            "deepgram": settings.deepgram_enabled,
            "agora": settings.agora_enabled,
            "clerk": settings.clerk_enabled,
            "postgres": settings.is_postgres,
        },
    }


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "mode": "demo" if settings.DEMO_MODE else "live"}