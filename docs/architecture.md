# VoiceHire Architecture

The frontend refactor is complete, and the backend is organized into domain modules.
This structure preserves existing API routes, payload schemas, database models, and
provider selection behavior.

## Frontend

- `apps/web/app/` contains App Router routes and page composition.
- `apps/web/features/interview/` owns interview UI, state, service contracts, and API services.
- `apps/web/features/realtime-media/` owns Agora, WebSocket, and speech client code.
- `apps/web/shared/` contains domain-independent UI and utilities.

## Backend

- `apps/api/app/main.py` remains the FastAPI entry point.
- `apps/api/app/api/routers/` owns HTTP/WebSocket routes, dependencies, and route schemas.
- `apps/api/app/core/` owns settings, shared provider errors, and rate-limit middleware.
- `apps/api/app/infrastructure/` owns SQLAlchemy models, database lifecycle, and idempotency.
- `apps/api/app/modules/interviews/` owns interview orchestration, blueprint construction,
  resume/JD extraction, prompts, and token budgets.
- `apps/api/app/modules/evaluation/` owns response analysis, assessment, and voice metrics.
- `apps/api/app/modules/realtime/` owns the WebSocket connection manager and Agora RTC tokens.
- `apps/api/app/modules/speech/` owns prerecorded and streaming STT contracts and adapters.
- `apps/api/app/modules/ai/` owns the LLM interface, provider factory, and adapters.
- `apps/api/app/modules/auth/` owns Clerk verification and user identity mapping.
- `apps/api/app/modules/shared/` contains cross-domain helpers, currently provider health.
- `packages/prompts/` remains the only source of shared prompts.
- User persistence remains in `infrastructure/models.py` and user endpoints remain in
  `api/routers/users.py`; there is no independent user service to place in a new slice.
- Session token accounting remains in `modules/interviews/` because it is coupled to
  interview turns; no separate sessions service or empty placeholder module was created.

### Provider boundaries

Interview/evaluation workflows depend on the `AIProvider` interface in
`app/modules/ai/interfaces.py`. They receive providers from
`app/modules/ai/factory.py` (`get_ai_provider`) or through dependency injection.
The factory selects the Groq adapter or the explicitly selected demo adapter. A live
provider error is surfaced as `ProviderError`; it never silently switches to simulated
output. The Groq adapter owns its HTTP request, timeout, retry, and response parsing.

Speech workflows use `AudioSTTProvider` for prerecorded audio and
`StreamingSTTProvider` for live audio. The speech factory selects Deepgram, browser, or
demo behavior for prerecorded transcription. Streaming Deepgram remains a separate
adapter because its async chunk/callback contract differs from prerecorded transcription.

In words:

```text
Interview/evaluation workflow
  -> AIProvider interface
  -> get_ai_provider factory
  -> GroqAdapter OR explicitly selected DemoAdapter

Speech route
  -> AudioSTTProvider interface
  -> get_stt_provider factory
  -> DeepgramProvider OR BrowserSTT OR explicitly selected DemoSTT

Live audio consumer
  -> StreamingSTTProvider interface
  -> DeepgramStreamingProvider
```

Only Groq and the existing demo behavior are implemented as AI adapters. Gemini and
Ollama adapters are not present and were not added in this refactor.

## Dependency rules

1. API handlers own transport concerns; session/evaluation logic stays in domain modules.
2. Cross-domain consumers import public module barrels, not another slice's internals.
3. AI and speech provider implementations are selected through their factories or
   injected through their interfaces.
4. Demo output is used only when selected by the existing configuration or allowed demo
   session flow; provider failures remain errors.
5. New prompts belong in `packages/prompts/`; do not duplicate them in either app.

## Verification

The backend test baseline before the reorganization was 78 passing tests. After the
reorganization, all 78 backend tests pass. See `docs/REFACTOR-MAPPING.md` for the
old-to-new module map and check results.
