# Refactor Mapping

This refactor keeps the existing pnpm workspace roots: `apps/web` and `apps/api`.
Frontend phases 5–8 and the backend module reorganization are complete. The tables
record the canonical locations and intentional compatibility shims; no placeholder
modules were added.

## Frontend

| Current or previous path | Target or disposition | Notes |
| --- | --- | --- |
| `apps/web/components/dashboard/*` | `apps/web/features/dashboard/components/*` | Dashboard-owned UI |
| `apps/web/components/interview/*` | `apps/web/features/interview/*` | Moved in Phase 6; unused old-path barrel removed in Phase 8 |
| `apps/web/components/AuthFallback.tsx`, `ClerkTokenSync.tsx` | `apps/web/features/auth/components/` | Authentication UI/integration |
| `apps/web/components/layout/*` | `apps/web/shared/components/layout/` | App-wide layout |
| `apps/web/components/ui/*` | `apps/web/shared/components/ui/` | Reusable UI primitives |
| `apps/web/hooks/useAgoraVoice.ts` and its test | `apps/web/features/realtime-media/useAgoraVoice.ts` and its test | Moved in Phase 5; old-path shim removed in Phase 8 |
| `apps/web/hooks/useInterviewWebSocket.ts` | `apps/web/features/realtime-media/useInterviewWebSocket.ts` | Moved in Phase 5; old-path shim removed in Phase 8 |
| `apps/web/lib/speech/speechProviders.ts` | `apps/web/features/realtime-media/speechProviders.ts` | Moved in Phase 5; old-path shim removed in Phase 8 |
| `apps/web/stores/interviewStore.ts` | `apps/web/features/interview/interviewStore.ts` | Moved in Phase 7; old-path shim removed in Phase 8 |
| `apps/web/lib/services/interviewService.ts` | `apps/web/features/interview/interviewService.types.ts` | Moved in Phase 7; renamed to clarify that it contains types |
| `apps/web/lib/services/apiInterviewService.ts` and its test | `apps/web/features/interview/apiInterviewService.ts` and its test | Moved in Phase 7; old-path shims removed in Phase 8 |
| `apps/web/lib/services/index.ts` | Retained at the old path | Public compatibility facade retained; no in-repository imports remain |
| `apps/web/lib/auth-mode.*` | `apps/web/features/auth/` | Auth-mode logic and test |
| `apps/web/lib/utils.ts` | `apps/web/shared/utils/` | Move only after confirming its helpers are domain-independent |
| `apps/web/types/index.ts` | Deferred pending a safe domain split | Types span multiple UI domains; do not mislabel them as interview-only or shared |
| `apps/web/app/*` | Remains under `apps/web/app/` | Preserve App Router routes; extract behavior only when a focused move is safe |
| `apps/web/e2e/*`, config, middleware, public assets | Remain in place | Tests and application configuration/assets are not feature modules |

## Backend source map

| Current path | Target path | Notes |
| --- | --- | --- |
| `apps/api/app/interview/orchestrator.py`, `interview_blueprint.py`, `jd_matcher.py`, `prompt_chaining.py`, `resume_parser.py` | `apps/api/app/modules/interviews/` | Interview workflow and domain services |
| `apps/api/app/interview/analyzer.py`, `evaluation_engine.py`, `voice_metrics.py` | `apps/api/app/modules/evaluation/` | Evaluation and measured metrics |
| `apps/api/app/interview/llm_provider.py` | `apps/api/app/modules/ai/interfaces.py` | One `AIProvider` contract and normalized completion metadata; duplicate Groq implementation removed |
| `apps/api/app/providers/llm.py` | `apps/api/app/modules/ai/adapters/groq.py` and `adapters/demo.py` | Provider-specific adapters; `factory.py` owns selection |
| `apps/api/app/providers/legacy_adapter.py` | Removed | No longer needed after provider implementations use the common interface directly |
| `apps/api/app/providers/__init__.py` | `apps/api/app/modules/shared/provider_health.py` | Provider-health aggregation is the cross-domain helper |
| `apps/api/app/providers/stt.py` | `apps/api/app/modules/speech/stt/adapters/{deepgram,browser,demo}.py` and `stt/factory.py` | Prerecorded STT adapters and selection |
| `apps/api/app/realtime/stt/streaming.py` | `apps/api/app/modules/speech/stt/streaming.py` | Streaming contract remains separate from prerecorded STT |
| `apps/api/app/interview/stt_provider.py` | Compatibility shim to `apps/api/app/modules/speech/stt/streaming.py` | Existing imports remain valid; implementation exists only in the canonical module |
| `apps/api/app/interview/token_budget.py` | `apps/api/app/modules/interviews/token_budget.py` | Session/user token accounting is coupled to interview orchestration; no separate sessions service exists |
| `apps/api/app/agora/tokens.py` | `apps/api/app/modules/realtime/rtc/tokens.py` | Server-side Agora token generation |
| `apps/api/app/realtime/websocket/manager.py` | `apps/api/app/modules/realtime/websocket/manager.py` | Canonical connection manager |
| `apps/api/app/websocket_manager.py` | Compatibility shim to `apps/api/app/modules/realtime/websocket/manager.py` | Retained for existing legacy imports |
| `apps/api/app/routers/*` | `apps/api/app/api/routers/` | Endpoint paths, schemas, auth, and dependency behavior remain unchanged |
| `apps/api/app/config.py`, `rate_limit.py` | `apps/api/app/core/` | Runtime settings and cross-cutting rate limiting |
| `apps/api/app/auth.py` | `apps/api/app/modules/auth/service.py` | Clerk verification and identity mapping |
| `apps/api/app/database.py`, `models.py`, `idempotency.py` | `apps/api/app/infrastructure/` | SQLAlchemy models and migration ownership remain unchanged |
| `apps/api/app/routers/users.py` | `apps/api/app/api/routers/users.py` | User persistence is still in infrastructure models; no standalone user service exists |
| `apps/api/alembic/*`, `apps/api/app/main.py`, `apps/api/app/seed_demo.py` | Remain in place | Preserve migrations and startup/seed entry points |

### Backend test map

| Test location | Coverage |
| --- | --- |
| `apps/api/tests/api/` | Route contracts |
| `apps/api/tests/auth/` | Authentication |
| `apps/api/tests/core/` | Runtime configuration and rate limiting |
| `apps/api/tests/evaluation/` | Evaluation schema and metrics |
| `apps/api/tests/infrastructure/` | Migrations and idempotency |
| `apps/api/tests/interviews/` | Interview orchestration and token budget |
| `apps/api/tests/realtime/` | Agora and WebSocket manager |
| `apps/api/tests/speech/` | Streaming STT and compatibility boundary |
| `apps/api/tests/ai/`, `tests/providers/` | AI interface, factory, adapters, and cross-provider health |
| `apps/api/tests/conftest.py` | Shared fixtures remain at the test root |

### Provider boundary

`AIProvider` (`modules/ai/interfaces.py`) is the LLM contract. Workflows receive it by
injection or call `get_ai_provider()` in `modules/ai/factory.py`; the factory selects
`GroqAdapter` or the explicit `DemoAdapter`. Provider errors are raised and are not
replaced with simulated responses. `ProviderError` in `core/errors.py` is the shared
error type and user-safe mapping. Groq-specific request, timeout, retry, and response
handling is in its adapter.

Prerecorded STT uses `AudioSTTProvider` and `get_stt_provider()`. Live chunked STT uses
the distinct `StreamingSTTProvider` contract and `DeepgramStreamingProvider`. No Gemini
or Ollama adapter existed, and none was added.

Provider call sites before and after consolidation:

- Before: `app/providers/llm.py` provided the HTTPX Groq/demo factory; a second Groq
  implementation lived in `app/interview/llm_provider.py`. API routes for interviews,
  evaluations, and phase 4, plus `ResponseAnalyzer`, selected providers directly.
  Resume/JD parsing used the provider classes directly. Prerecorded STT selection lived
  alongside LLM exports in `app/providers/__init__.py`.
- After: only `modules/ai/factory.py` imports `GroqAdapter` or `DemoAdapter`; interview
  and evaluation workflows use `AIProvider`, and API workflows select through
  `get_ai_provider()`. Only `modules/speech/stt/factory.py` selects prerecorded adapters;
  the STT route and provider-health helper use `get_stt_provider()`.

## Verification Baseline

Baseline captured before source moves:

| Command | Result |
| --- | --- |
| `pnpm --filter @voicehire/web lint` | Pass; no ESLint warnings or errors |
| `pnpm --filter @voicehire/web test` | Pass; 23 tests |
| `py -3.12 -m pytest apps\api\tests -q` | Pass; 64 tests, 45 warnings |
| `pnpm --filter @voicehire/web type-check` | Fails before refactor: `getAuthMode` and `AuthMode` are imported by existing callers but missing from `apps/web/lib/auth-mode.ts` |
| `pnpm --filter @voicehire/web build` | Fails on the same pre-existing missing auth exports |

The initial dependency-link attempt reported a pnpm `EBUSY`; a subsequent workspace
install completed. The auth exports were restored from their prior implementation without
changing the existing redirect helpers. The corrected frontend baseline was:

| Command | Result |
| --- | --- |
| `pnpm --filter @voicehire/web type-check` | Pass |
| `pnpm --filter @voicehire/web lint` | Pass; no warnings or errors |
| `pnpm --filter @voicehire/web test` | Pass; 25 tests |
| `pnpm --filter @voicehire/web build` | Pass; 18 routes |
| `py -3.12 -m pytest apps\api\tests -q` | Pass; 78 tests before backend module moves |
| `pnpm --filter @voicehire/web test:e2e -- --workers=1` | Fails before refactor: 3 passed, 2 failed. Local demo sign-in stayed on `/sign-in` instead of reaching `/onboarding`; the simulated interview flow stayed on `/onboarding` instead of reaching `/dashboard`. |

Backend reorganization verification:

| Command | Result |
| --- | --- |
| `python -m pytest tests/ -q` (from `apps/api`) | Pass; 78 tests after reorganization |
| `python -c "import app.main"` (from `apps/api`) | Pass |
