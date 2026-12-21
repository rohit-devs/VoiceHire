# Architecture Audit - Issue #6

Baseline: 75 API tests pass, CI green on main @ 4731739
The initial audit was read-only. Frontend refactor phases 5–8 have since been completed.

## Current state (verified Dec 21, 2026)
### Frontend
- `features/interview/` owns interview UI, state, service contracts, and API services.
- `features/realtime-media/` owns Agora, WebSocket, and STT/TTS provider code.
- The temporary old-path shims from phases 5–7 were removed in phase 8 after confirming there were no production or test imports.
- `app/` remains the App Router route and page-composition layer.

### Backend - already partially domain-based
- interview/, providers/, routers/, agora/ - already separated
- Duplication (real coupling):
    - providers/llm.py vs interview/llm_provider.py - two Groq providers
    - providers/stt.py vs interview/stt_provider.py - two STT providers
    - providers/legacy_adapter.py - bridges the two, check before unifying
- websocket_manager.py at app/ top level - candidate for app/realtime/websocket/

## Rules for later phases
1. For future moves, use a temporary re-export shim while migrating consumers; remove it after a repository-wide search confirms no old-path imports remain. Preserve public behavior.
2. No placeholder modules for unimplemented features (coding, TTS, video)
3. Each move: full pytest + frontend tests + CI green before merge

## Migration status
- Frontend phases 5–8 are complete: realtime media and interview code is under feature modules, consumers use canonical imports, and unused path shims are removed.
- Backend module moves and provider consolidation remain future work; preserve API contracts and provider defaults when undertaking them.

## Remaining backend work
- Move websocket_manager into realtime/websocket after mapping its imports and tests.
- Decide and document the canonical LLM provider interface before consolidating implementations.
- Decide and document the canonical STT provider interface before consolidating implementations.