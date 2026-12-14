# Developer C status — 14 December 2026

Base: Developer A `feat/a-foundation`, commit `6919eaf01e54b8241bd307ed1eded7d835cd7165`. C implementation is ready for A integration/review, not full-product completion. Root coordinates the resulting branch/PR; no merge performed by C.

## Implemented

- T05: deterministic `RulesSelector` chooses only unused caller-approved IDs, returns HELP when exhausted, reports rules provenance. A retains scope validation and retry authority. No model output changes instructions.
- T07: `GeminiExtractor` uses the explicit configured model, bounded image input, fixed HTTPS endpoint, header-only key, structured output, strict canonical validation, duplicate-ID check, source-evidence flags, timeout/errors and no redirects/retries. All outputs carry `AI_EXTRACTED_REVIEW_REQUIRED`, including apparently complete results. Unknowns stay nullable. The reviewer must resolve flags; no auto-approval.
- T09 tooling: `ElevenLabsSpeech` returns candidate PCM-WAV and pending manifest; `candidate_manifest` hashes script/voice/model/language/version/item and audio, checks WAV duration/truncation. Offline CLI prepares local-recording candidates and refuses overwrite. Human-reviewed Tamil scripts/audio are **not** claimed complete; no asset is approved by these tools.
- T17 preparatory fixtures: bad/blocked/truncated/invalid/duplicate extraction, HTTP/timeout sanitization, whitelist/used/retry-limit rules, candidate manifest and mocked speech boundary checks. `evaluation/provider_smoke.py` emits actual local timings for five authored rules fixtures, not clinical or network performance.

## Integration

`app.providers.factory.build_extractor()` returns None unless both `MEDIBRIDGE_GEMINI_API_KEY` (legacy `GEMINI_API_KEY` accepted) and `MEDIBRIDGE_GEMINI_MODEL` are set. Canonical key wins. An invalid model ID leaves the reviewer in manual mode. No guessed model or provider call at startup. `build_selector()` always returns rules. A owns production startup wiring. Existing httpx dependency suffices; no manifest changes.

## Verification

- `python -m pytest -q`: 50 passed on the combined A/C branch, including the invalid-model manual fallback regression.
- `PYTHONPATH=backend python evaluation/provider_smoke.py`: 5/5 authored cases passed, zero live calls. Timings were sub-millisecond locally; do not present as provider latency.
- Tests use injected httpx mock transport and fictional bytes only. Existing Starlette/httpx deprecation warning remains; no opportunistic dependency upgrade.

## Remaining gates

No live Gemini/ElevenLabs account/credit/model entitlement check or network result. No Adaption training or trained selector; training permission and cost cap remain unconfirmed. No fluent Tamil listening review, clinical review, physical-phone playback or full B journey. Obtain real review before uploading/confirming variants. Full T09/T17 remain partial until these dependencies and integrated release tests are available. Do not label fixture results as independent validation.

Official references checked: https://aistudio.google.com/api-reference/generate-content and https://elevenlabs.io/docs/api-reference/text-to-speech/convert . No external calls, paid service use, publication or human recruitment performed.
