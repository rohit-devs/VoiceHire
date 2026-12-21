# Refactor Mapping

This migration keeps the existing pnpm workspace roots: `apps/web` and `apps/api`.
Moves are incremental; files stay in their current location until imports and focused
checks can be updated in the same batch. No empty feature directories are required.
Frontend phases 5–8 are complete. Temporary old-path shims were removed after a
repository-wide import search found no production or test consumers. Backend entries
remain proposed unless noted otherwise.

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

## Backend

| Current path | Target path | Notes |
| --- | --- | --- |
| `apps/api/app/interview/orchestrator.py`, `interview_blueprint.py`, `jd_matcher.py`, `prompt_chaining.py`, `resume_parser.py` | `apps/api/app/modules/interviews/` | Interview workflow and domain services |
| `apps/api/app/interview/analyzer.py`, `evaluation_engine.py`, `voice_metrics.py` | `apps/api/app/modules/evaluation/` | Evaluation and measured metrics |
| `apps/api/app/interview/llm_provider.py` | `apps/api/app/modules/ai/orchestration/` | Existing LLM contract/default selection; preserve provider behavior |
| `apps/api/app/interview/stt_provider.py` | `apps/api/app/modules/speech/stt/` | Existing speech-provider boundary |
| `apps/api/app/interview/token_budget.py` | `apps/api/app/modules/sessions/` | Session/user-scoped usage accounting |
| `apps/api/app/providers/llm.py`, `legacy_adapter.py` | `apps/api/app/modules/ai/providers/` | Existing Groq/demo provider implementations and adapter |
| `apps/api/app/providers/stt.py` | `apps/api/app/modules/speech/stt/providers/` | Existing Deepgram/browser/demo STT implementations |
| `apps/api/app/agora/tokens.py` | `apps/api/app/modules/realtime/rtc/` | Existing Agora token integration |
| `apps/api/app/websocket_manager.py` | `apps/api/app/modules/realtime/websocket/` | Existing connection manager |
| `apps/api/app/routers/*` | `apps/api/app/api/routers/` | Keep endpoint paths, schemas, auth, and dependency behavior unchanged |
| `apps/api/app/config.py`, `auth.py` | `apps/api/app/core/` | Keep settings and authentication behavior unchanged |
| `apps/api/app/database.py`, `models.py`, `idempotency.py` | `apps/api/app/infrastructure/` | Preserve SQLAlchemy models and migration ownership; retain import compatibility where needed |
| `apps/api/alembic/*`, `apps/api/tests/*`, `apps/api/app/main.py` | Remain in place | Alembic location is intentionally unchanged; tests and startup wiring stay stable |
| `apps/api/app/seed_demo.py` | Remains in place | Preserve existing demo entry point |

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
changing the existing redirect helpers. Before any file moves, the corrected baseline is:

| Command | Result |
| --- | --- |
| `pnpm --filter @voicehire/web type-check` | Pass |
| `pnpm --filter @voicehire/web lint` | Pass; no warnings or errors |
| `pnpm --filter @voicehire/web test` | Pass; 25 tests |
| `pnpm --filter @voicehire/web build` | Pass; 18 routes |
| `py -3.12 -m pytest apps\api\tests -q` | Pass; 64 tests, 45 warnings |
| `pnpm --filter @voicehire/web test:e2e -- --workers=1` | Fails before refactor: 3 passed, 2 failed. Local demo sign-in stayed on `/sign-in` instead of reaching `/onboarding`; the simulated interview flow stayed on `/onboarding` instead of reaching `/dashboard`. |

Per the execution plan, stop here before moving source files. Resolve the baseline demo
redirect failures and rerun Playwright before starting the migration.
