<div align="center">

# 🎙️ VoiceHire

**AI-powered voice interview platform that runs structured interviews from a candidate's resume and job description — then generates evidence-based evaluation reports and personalized coaching plans.**

[![CI](https://github.com/rohit-devs/VoiceHire/actions/workflows/ci.yml/badge.svg)](https://github.com/rohit-devs/VoiceHire/actions/workflows/ci.yml)
[![Next.js](https://img.shields.io/badge/Next.js-15.5-black?logo=next.js)](https://nextjs.org)
[![React](https://img.shields.io/badge/React-19-149eca?logo=react)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12+-3776ab?logo=python&logoColor=white)](https://www.python.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ed?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Clerk](https://img.shields.io/badge/Auth-Clerk-6c47ff?logo=clerk&logoColor=white)](https://clerk.com)

[Features](#-features) · [Tech Stack](#-tech-stack) · [Quickstart](#-quickstart) · [Verification](#-verification) · [Deployment](#-deployment) · [Docs](#-documentation)

</div>

---

## ✨ Features

- **Resume-driven interviews** — paste a candidate resume and a job description (or pick a role category); VoiceHire builds a structured, role-specific interview.
- **Real voice or text** — text interview flow out of the box, with optional Agora RTC voice and browser speech-to-text when configured.
- **Evidence-based evaluation** — completed real sessions produce evaluation reports backed by transcript evidence, not vibes. Simulated demo sessions are always clearly labeled.
- **Personalized coaching** — coaching plans and "try again" flows generated from actual performance gaps, with progress tracking across sessions.
- **Live telemetry** — real-time transcript, voice orb, pressure indicator, and voice metrics during the interview.
- **Auth built-in** — Clerk authentication with a clearly labeled shared local demo user for development (`APP_ENV=development` + `DEMO_MODE=true`).
- **Deterministic demo mode** — explicitly selected simulated sessions behave deterministically so demos and tests are reproducible.
- **Tested end to end** — unit tests (Vitest + pytest), Playwright e2e smoke suite, and backend coverage for auth, migrations, idempotency, providers, and evaluation behavior.

## 🧱 Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 15.5 · React 19 · TypeScript · Tailwind CSS |
| Backend | FastAPI · SQLAlchemy · Alembic · WebSockets |
| Auth | Clerk 6 (JWT-verified on the API) |
| AI / Voice | OpenAI (LLM + STT) · Agora RTC · browser Web Speech |
| Database | SQLite (local dev) · PostgreSQL + pgvector (deployed) |
| Infra | Docker Compose · GitHub Actions CI · pnpm monorepo |
| Testing | Vitest · pytest · Playwright |

## 🗂️ Project Structure

```javascript
VoiceHire/
├── apps/
│   ├── web/            # Next.js 15 frontend (dashboard, interview room, reports, coach)
│   └── api/            # FastAPI backend (routers, interview engine, providers)
├── packages/
│   └── prompts/        # Versioned interviewer & evaluator prompts (YAML)
├── docs/               # Architecture, troubleshooting, checklists
├── docker-compose.yml  # Full local stack (web + api + db)
└── .github/workflows/  # CI
```

SQLAlchemy models and Alembic migrations are the **single source of truth** for the backend schema — the API never owns schema implicitly.

## 🚀 Quickstart

### Option 1 — Docker (recommended)

```powershell
git clone https://github.com/rohit-devs/VoiceHire.git
cd VoiceHire
Copy-Item .env.example .env   # then fill in provider keys
docker compose up --build
```

| Service | URL |
| --- | --- |
| Web app | http://localhost:3000 |
| API | http://127.0.0.1:8000 |
| Health checks | `/api/health/ready` · `/api/health/live` |

Compose runs Alembic migrations before the API starts and binds published ports to loopback only.

> ⚠️ **Demo mode:** the example `.env` opts into a shared local demo user. Never use that user with real candidate data — and never treat simulated outputs as evidence of candidate competence. No production deployment is claimed by this repository.

### Option 2 — Native development

Full step-by-step setup (including Windows PowerShell commands, environment variables, and migrations): **[SETUP_GUIDE.md](./SETUP_GUIDE.md)**

## ✅ Verification

**Frontend** (from repo root):

```powershell
pnpm install --frozen-lockfile
pnpm --filter @voicehire/web type-check
pnpm --filter @voicehire/web lint
pnpm --filter @voicehire/web test
pnpm --filter @voicehire/web test:e2e
pnpm --filter @voicehire/web build
```

**Backend** (from `apps/api`):

```powershell
python -m pip install -e ".[dev]"
python -m pytest tests/ -v
```

The e2e suite boots an isolated local SQLite API and Next.js server with an explicit demo user. Backend tests additionally cover cross-user access, provider outages, missing keys, migrations, and evaluation behavior. See [docs/IMPLEMENTATION_CHECKLIST.md](./docs/IMPLEMENTATION_CHECKLIST.md) for current results and known limitations.

## 🌐 Deployment

See **[DEPLOYMENT.md](./DEPLOYMENT.md)** and **[docs/DEPLOYMENT_CHECKLIST.md](./docs/DEPLOYMENT_CHECKLIST.md)** for Vercel (web) and Railway/Render (API) deployment, migrations, Clerk, and CORS configuration.

> 🔐 Keep server-only credentials in server secret stores. Never expose OpenAI keys, Agora certificates, or Clerk secret keys through `NEXT_PUBLIC_*` variables.

## 📚 Documentation

| Document | What's inside |
| --- | --- |
| [SETUP_GUIDE.md](./SETUP_GUIDE.md) | Windows PowerShell & Linux/macOS setup, env vars, migrations |
| [DEPLOYMENT.md](./DEPLOYMENT.md) | Deployment steps and environment configuration |
| [docs/DEPLOYMENT_CHECKLIST.md](./docs/DEPLOYMENT_CHECKLIST.md) | Release verification checklist |
| [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md) | Common local and provider issues |
| [docs/database-setup.md](./docs/database-setup.md) | Schema ownership and migration workflow |
| [docs/VOICE_ARCHITECTURE.md](./docs/VOICE_ARCHITECTURE.md) | Voice architecture and explicit capability limits |
| [docs/IMPLEMENTATION_CHECKLIST.md](./docs/IMPLEMENTATION_CHECKLIST.md) | Feature inventory, verified baseline, remaining work |

## ⚠️ Honest Limitations

- Real Agora connectivity, real OpenAI evaluation, and production deployment require provider configuration.
- Simulated sessions produce deterministic, marked-as-simulated output — not real candidate evaluations.
- This repository documents capabilities only; it does not claim a production deployment.

---

<div align="center">

Built by [Rohit](https://github.com/rohit-devs)

</div>
