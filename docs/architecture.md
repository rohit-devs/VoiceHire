# Architecture Audit - Issue #6 Phase 1

Baseline: 75 API tests pass, CI green on main @ 4731739
No code moved in this PR - audit only.

## Current state (verified Dec 21, 2026)
### Frontend - already partially feature-based
- components/interview/, dashboard/, layout/, ui/ - already separated
- hooks/ has only 3 files: useAgoraVoice, useInterviewWebSocket (+ test)
- Issue mentions useAgoraRTC.ts / useFetchAgoraToken.ts - DO NOT EXIST, do not create placeholders

### Backend - already partially domain-based
- interview/, providers/, routers/, agora/ - already separated
- Duplication (real coupling):
    - providers/llm.py vs interview/llm_provider.py - two Groq providers
    - providers/stt.py vs interview/stt_provider.py - two STT providers
    - providers/legacy_adapter.py - bridges the two, check before unifying
- websocket_manager.py at app/ top level - candidate for app/realtime/websocket/

## Rules for later phases
1. One move per PR, with re-export shim at old path, no API change
2. No placeholder modules for unimplemented features (coding, TTS, video)
3. Each move: full pytest + frontend tests + CI green before merge

## Proposed order
- Phase 2: websocket_manager -> realtime/websocket/ + shim
- Phase 3: unify LLM providers (decide one canonical)
- Phase 4: unify STT providers
- Phase 5: frontend hooks -> features/realtime-media/ + re-exports