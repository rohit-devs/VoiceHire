# VoiceHire Production Audit

**Audit date:** 2026-12-20
**Status:** Not production-ready
**Scope:** Read-only repository review, GitHub issue inventory, available local tests, and deployment documentation. No production account, deployment, provider credentials, or live user journey was available. No code was changed and no GitHub issues were created for this audit.

## Executive Summary

VoiceHire has a substantial local demo and a partially implemented real product path: Clerk integration, user-owned sessions, a Groq provider, Deepgram STT, optional Agora RTC, persistent reports, and CI configuration. That is not equivalent to a public production release. The repository explicitly states that no production URL or live-provider verification is claimed.

The highest-priority release blocker is that the API’s demo-auth bypass checks `DEMO_MODE` but does not require `APP_ENV=development`; a production deployment accidentally configured with demo mode can expose the shared demo identity. Deployment configuration also does not pass the documented Groq/Deepgram settings into the API container, and the current E2E suite fails on completing a simulated interview.

This is a static audit, not a penetration test, load test, legal review, or deployment verification.

## 1. Existing GitHub Issues

`gh issue list --repo rohit-devs/VoiceHire --state all --limit 50` returned two issues:

| Issue | State | Title | What is already done |
| --- | --- | --- | --- |
| [#5](https://github.com/rohit-devs/VoiceHire/issues/5) | Closed | `refactor: reorganize architecture into domain-based modules for video/voice scaling` | Closed on 2026-12-20. Its body is a placeholder (“Your issue.md content…”); closure is not evidence that the refactor was completed. |
| [#6](https://github.com/rohit-devs/VoiceHire/issues/6) | Open | `refactor: reorganize architecture into scalable feature-based modules for real-time voice, video, and AI interviews` | Active tracking issue. [docs/REFACTOR-MAPPING.md](./REFACTOR-MAPPING.md) records a proposed migration map; no source files have been migrated. |

No other open or closed issues were returned.

## 2. Audit Findings

### Dead code, duplication, prompts, and assets

- Two frontend files have no in-repository consumers found by import search: `apps/web/components/ui/tabs.tsx` and `apps/web/components/interview/index.ts`. They are candidates for removal, not deleted by this audit.
- No other file was confirmed safe to delete. The three public JPG assets are referenced by the landing page or layout and total **61,598 bytes**; they are not dead assets.
- The versioned interviewer and evaluator prompt files live in `packages/prompts/` and are loaded by backend code. No duplicate prompt source was found in the audited application paths.
- There are two separate Groq provider implementations/contracts: `apps/api/app/providers/llm.py` (HTTPX client) and `apps/api/app/interview/llm_provider.py` (OpenAI-compatible SDK client). They serve overlapping workflows; ownership and default selection should be documented before consolidation.
- `apps/web/lib/services/apiInterviewService.ts` and `interviewService.ts` are not duplicate implementations: one implements the service interface used by multiple product areas.
- An Ollama implementation or configuration was not found in application code. The current backend provides Groq and explicit demo behavior; it does not provide the Groq → Ollama fallback described in the architecture issue.

### Security and privacy

- **Production auth blocker:** `apps/api/app/auth.py` returns the shared demo user when `DEMO_MODE` is true, without checking that `APP_ENV` is development. The browser middleware has an environment check, but API routes and the WebSocket demo branch rely on `DEMO_MODE`. Production configuration currently depends on operators setting it correctly.
- Most user-facing API routes use `get_current_user`; session and Agora token routes also check ownership. Health endpoints are public by design. WebSocket connections validate a Clerk token or the demo-session condition and then check session ownership.
- WebSocket bearer tokens are sent in the URL query string (`apps/web/hooks/useInterviewWebSocket.ts`). URLs can be captured by proxy/access logs; use a short-lived ticket or ensure URL redaction.
- Some API 500 responses include raw exception text, including session creation/list/state and blueprint routes. Return generic client errors and keep diagnostic details in redacted server logs.
- API CORS is configured from `CORS_ORIGINS` and enables credentials. There is no production validator preventing wildcard origins, development hosts, or a misconfigured host allowlist.
- No API rate limiter or per-user request quota was found. Large resume/job-description fields and WebSocket connection/replay volume also need explicit production limits.
- A targeted scan of tracked application source for common key/token/private-key signatures found no matches. `git ls-files` shows `.env.example` but no tracked `.env` or `.env.local`. The example contains `POSTGRES_PASSWORD=voicehire_dev_only`, explicitly a local Compose default; do not use it in a public deployment.
- No `dangerouslySetInnerHTML`, direct `innerHTML` assignment, or dynamic `eval` was found in the searched frontend/backend source. SQL access observed in the API uses SQLAlchemy expressions or a constant `SELECT 1`; no user-derived SQL string construction was found in the targeted scan.
- Agora token generation is server-side, session-owner checked, keeps the certificate out of responses, and caps token lifetime at one hour.
- No privacy policy, terms of service, consent/data-retention notice, or account/data deletion flow was found. This product handles resumes, job descriptions, transcripts, and evaluation data.

### Production configuration and user flows

- Pydantic settings exist, but required production invariants are not enforced at startup. The API defaults to SQLite and `APP_ENV=development`; a production deployment can start without the required production auth/provider configuration.
- The deployment guide names `OPENAI_API_KEY`/`OPENAI_MODEL`, while current runtime configuration uses Groq and Deepgram. Docker Compose passes the stale OpenAI variables and does not pass `GROQ_API_KEY` or `DEEPGRAM_API_KEY` into the API container. Real provider-backed Docker runs therefore need configuration changes before they can work as documented.
- The provider factory reads `GROQ_MODEL_LIVE`/`GROQ_MODEL_REPORT`, while `.env.example` and setup documentation expose `GROQ_FAST_MODEL`/`GROQ_STRONG_MODEL`. Customized model values may be ignored by that factory.
- **Without keys:** the documented local path is development with `DEMO_MODE=true`. It uses a shared demo identity and simulated interview output; demo sessions do not receive real evaluations. Text input remains available, browser speech may be used, and Agora is optional. This is not a public multi-user account mode.
- **With real keys:** Clerk is required for real user accounts; Groq is used for LLM-backed interviewer/evaluation flows; Deepgram enables server-side STT; Agora is optional RTC. Live integrations and Clerk-hosted signup have not been verified with real credentials.
- Signup, sign-in, onboarding, dashboard, interview setup, reports, and coaching routes exist. In the latest serial Playwright run, local demo sign-in/profile onboarding passed. The full simulated interview did not reach its completion page after the API end request succeeded.
- The README says to fill provider keys for Docker quickstart, while the setup guide describes providers as optional for the local demo. The README tech stack and deployment docs also still describe OpenAI where current provider code uses Groq/Deepgram.
- No production URL, custom domain, DNS/TLS configuration, public launch, or real-user support operation is evidenced in the repository.

### Performance and scaling

- API session, report, and transcript listing endpoints have `limit`/`offset` caps; pagination is not entirely absent. The reports endpoint returns `total=len(reports)`, which is only the current page size, not the total number of matching reports.
- WebSocket transcript replay has no page/batch limit. Candidate voice metrics reload all candidate transcript rows for every candidate transcript; long sessions can cause repeated growing scans.
- WebSocket fanout is process-local (`ConnectionManager`); Redis is present in Compose but unused by the API. Multiple API workers/replicas will not share active socket rooms without a shared transport or a single-replica constraint.
- No performance/load tests or query-count profiling were found. No N+1 defect was confirmed by this static pass; query behavior under realistic data volume remains unverified.
- The last successful production build reported 103 kB shared first-load JS, 229 kB for dashboard, 227 kB for progress, and 132 kB for the live interview route. These are build-reported route figures, not a measured real-user performance profile.
- JWKS has a five-minute in-process cache; no general API/query cache was found.

### Tests and DevOps

- Tracked test inventory: 15 API pytest files, 4 frontend Vitest files, and one Playwright spec containing 5 browser tests. UI pages/components and `useInterviewWebSocket` have no direct unit tests; there is no load/performance suite or coverage threshold.
- The latest complete `pnpm --filter @voicehire/web test:e2e -- --workers=1` run was **4 passed, 1 failed**. `creates, completes, and reloads a clearly labeled simulated interview` expected `/interview/complete/<id>` but remained at `/interview/live/<id>` after the end-session API response succeeded; it timed out while waiting for the route change. The client handler awaits socket/speech/Agora cleanup before `router.push`, so a cleanup hang is a plausible cause; this has not been proven or fixed. Earlier completed runs failed demo redirects, which passed in the latest completed run, indicating inconsistent E2E behavior.
- Latest known frontend unit run after the auth baseline repair: Vitest **25 passed**; type-check, lint, and production build passed. Latest known API pytest run: **64 passed, 45 warnings**. These were local runs, not CI results.
- `.github/workflows/ci.yml` runs frontend type-check/lint/build, backend pytest on Python 3.11/3.12, and Playwright. It does **not** run the frontend Vitest suite. CI uses Node 24, while setup documentation specifies Node 20; align and test the supported runtime.
- The API Dockerfile runs `alembic upgrade head` on every container start. Deployment documentation recommends one migration-capable instance and a pre-migration backup, but there is no separate migration job or automated backup/restore evidence.
- The deployment checklist calls for a manual database backup and restore procedure; no automated backup schedule or restore drill is present. No Sentry/error-monitoring, alerting, tracing, or structured logging configuration was found; startup/shutdown use `print`, though several modules use Python loggers.
- Compose includes Redis, but the API does not use it. It also defaults to a development-only PostgreSQL password and loopback-bound ports; this is local infrastructure, not a production deployment template.
- Setup documentation is detailed, but a clean clone-to-working-account run in ten minutes was not verified. Docker availability, dependency installation, local environment creation, and optional key setup affect the time.

## 3. New Issues Needed

Priority is a proposed release priority, not an existing GitHub priority field. Create issues only after this audit is approved.

| Priority | Suggested issue title | Evidence / outcome |
| --- | --- | --- |
| P0 | `security: fail closed when demo authentication is enabled outside development` | Require an explicit development-only guard in API auth and WebSocket demo access; add production-mode regression tests. |
| P1 | `security: validate production environment, database, CORS, and host configuration` | Fail startup/readiness for demo mode, SQLite, missing Clerk configuration, wildcard CORS, or unsafe production host settings. |
| P1 | `fix(docker): pass Groq and Deepgram settings to the API container` | Align Compose, `.env.example`, provider model variable names, README, and deployment instructions with current runtime code. |
| P1 | `security: add API rate limits, request-size limits, and WebSocket quotas` | Protect provider spend and bound resume/audio inputs, connection counts, and event volume. |
| P1 | `security: protect WebSocket credentials and sanitize API error responses` | Avoid long-lived bearer tokens in query logs; return generic 500 responses and redact server logs. |
| P1 | `fix(web): complete interview navigation after session cleanup` | Latest E2E run receives a successful end-session response but stays on the live route instead of the completion route. |
| P1 | `ops: automate database backups, restore drills, and release migrations` | Add verified backups/restore procedures and separate schema migration execution from every API replica startup. |
| P1 | `feat(ops): add structured observability, error reporting, and alerts` | Add privacy-safe structured logs, error monitoring, service health alerts, and operational dashboards. |
| P1 | `legal: add privacy, terms, consent, retention, and data deletion flows` | Establish disclosures and user controls for resumes, transcripts, and evaluations before public onboarding. |
| P1 | `feat(realtime): support multi-instance WebSocket delivery or enforce single replica` | Current connection fanout is in-process; establish supported scaling behavior and reconnect guarantees. |
| P1 | `ai: implement the documented Ollama fallback or revise the provider contract` | No Ollama code/configuration was found; define and test provider selection/fallback without simulated substitution. |
| P1 | `ci: run frontend unit tests and stabilize browser smoke coverage` | Add Vitest to CI and make the interview-completion E2E deterministic; report real Clerk flows as credential-gated. |
| P2 | `perf: profile transcript replay, metrics scans, and report pagination` | Add query/load baselines, bound replay, avoid rescanning complete transcripts, and return a true report count. |
| P2 | `cleanup: remove unreferenced UI tabs and interview barrel files` | Confirm no downstream consumer, then remove the two candidates in Table 3. |
| P2 | `product: decide whether billing is in the first public release` | No billing/subscription implementation exists; scope depends on the product decision. |
| P2 | `docs: reconcile README and implementation checklist with current provider/test status` | README provider claims and implementation checklist test counts/results are stale or inconsistent with the current tree. |

## 4. Files to Delete (Candidates Only; Nothing Deleted)

| File | Size | Reason / confidence |
| --- | ---: | --- |
| `apps/web/components/ui/tabs.tsx` | 1,936 bytes | No in-repository imports found; candidate for removal after confirming no external consumer. |
| `apps/web/components/interview/index.ts` | 238 bytes | No imports of this barrel found; current code imports interview components by file path. Confirm downstream use before removal. |
| **Other files** | — | No additional safe file deletion was established. The report route for unavailable fingerprint metrics is intentionally user-facing, and all three public JPG assets are referenced. |

## 5. Files to Fix

| File(s) | Audit finding |
| --- | --- |
| `apps/api/app/auth.py`, `apps/api/app/config.py`, `apps/api/app/routers/interviews.py` | Demo-mode auth does not enforce development-only operation; API defaults and WebSocket access must fail closed in production. |
| `docker-compose.yml`, `DEPLOYMENT.md`, `README.md`, `.env.example`, `apps/api/app/providers/llm.py` | Docker/deployment instructions use OpenAI names while current configuration expects Groq/Deepgram; Compose does not pass those provider keys to the API. Model variable names are inconsistent. |
| `apps/api/app/providers/llm.py`, `apps/api/app/interview/llm_provider.py` | Two Groq provider implementations and interfaces overlap; establish one documented provider path. No Ollama provider exists. |
| `apps/web/hooks/useInterviewWebSocket.ts`, `apps/api/app/routers/interviews.py` | WebSocket token travels in a query parameter; transcript replay is unbounded. |
| `apps/api/app/routers/interviews.py`, `apps/api/app/routers/phase4.py` | Several 500 responses include raw exception strings. Candidate metrics also re-read all candidate transcripts after each answer. |
| `apps/api/app/routers/evaluations.py` | User-report response `total` equals the current page length rather than the total matching report count. |
| `apps/web/app/interview/live/[id]/page.tsx`, `apps/web/e2e/app.smoke.spec.ts` | End-session API succeeds but the current E2E run never reaches the completion URL; the handler awaits cleanup before navigating. |
| `apps/web/next.config.js` | Only `X-DNS-Prefetch-Control` is configured at application level; production security-header/CSP policy is not defined here. |
| `.github/workflows/ci.yml`, `apps/web/package.json`, `SETUP_GUIDE.md` | Frontend Vitest is omitted from CI; CI Node 24 and documented Node 20 should be aligned. |
| `README.md`, `DEPLOYMENT.md`, `docs/IMPLEMENTATION_CHECKLIST.md` | Provider names, verified test counts, and deployment status need reconciliation with the current implementation and actual evidence. |

## 6. Production Checklist

| Area | Status | Evidence / remaining gate |
| --- | --- | --- |
| Auth | **Partial / release blocker** | Clerk JWT and ownership checks exist. Live Clerk signup is unverified; API demo auth must be development-only and production configuration must fail closed. |
| Security | **Pending** | No tracked `.env` or source key signatures found in targeted checks; rate limiting, production CORS/env validation, WebSocket credential handling, and safe 500 responses remain. |
| Billing | **Pending decision** | No billing code or provider found. Decide whether billing is in the first public release. |
| Deploy | **Configured, not verified** | Vercel/Railway/Compose files and guides exist; no public deployment was evidenced, and Compose provider wiring is stale. |
| Domain | **Pending** | No production domain, DNS, or TLS verification is recorded. |
| Legal | **Pending** | No privacy policy, terms, consent, retention, or deletion flow found. |
| Monitoring | **Pending** | No error-monitoring/alerting service or structured observability configuration found. |
| Database recovery | **Pending** | Manual backup guidance exists; automation and restore drills are not evidenced. |
| Real providers | **Partial / unverified** | Groq/Deepgram integrations exist; real credentials were not exercised. Agora is optional and unverified. No Ollama fallback is implemented. |
| No-key demo | **Partial** | Local demo is available with explicit development flags and clearly labeled simulated sessions; latest E2E failed at end-session navigation. |
| CI | **Partial** | Workflow exists and includes type-check, lint, build, pytest, and E2E; Vitest is omitted and no GitHub Actions run was observed. |
| Performance / scale | **Pending** | Route bundle figures exist, but no production profiling, load test, multi-instance WebSocket delivery, or verified database scaling evidence exists. |
