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

## Continued release-boundary evaluation

Added `backend/tests/providers/test_release_boundaries.py` with 11 API-level synthetic cases beyond the adapter unit tests: wrong-language registration, pending/missing audio, cross-role/patient scope, immutable variant IDs and hidden script, malformed selector output, actual timeout cancellation, version replacement while selection is awaiting, and missing/wrong-MIME/wrong-patient stored audio fault injection. The fixtures use silence and placeholder script only, not reviewed Tamil audio.

Baseline evaluation found 8 passing cases and 3 failures of the same unavailable-audio candidate bug: an approved variant referencing an absent or incorrectly scoped stored asset remained selectable. The integration branch excludes these invalid assets from patient and selector results. After the scoped reads and post-selector recheck, all 11 cases passed (0 failed or skipped).

Reproduce with `python evaluation/release_boundaries.py`. It runs pytest, emits actual per-case results/denominators/elapsed suite time and exits nonzero for failures or no cases. This is not a model benchmark, patient study, clinical evidence or network latency measurement. No live provider calls, training, costs or recruitment.

## Operator rehearsal follow-up

Added `evaluation/gemini_rehearsal.py`, mock-only tests in `backend/tests/providers/test_gemini_rehearsal.py`, and `docs/PROVIDER_REHEARSAL.md`. Offline is default and ignores environment keys; live requires two explicit flags plus authorized key/model and sends only a generated fictional PNG. One request, no retries, bounded timeout, sanitized summary, no database write/publication, mandatory review retained. Tamil review checklist supplied without review claims.

Verified in isolated copy: 8 new tests passed; actual default CLI returned offline_mock, zero provider requests, review_gate_present=true, published=false. No live request was made. Live account/model/quota behavior and human Tamil/phone review remain operator gates.

## Fictional Tamil recording preparation

Added `assets/audio/recording-pack/{cues.json,prepare.py,README.md}` and `backend/tests/providers/test_recording_pack.py`. Six UNREVIEWED draft Tamil cues with English glosses match the complete-draft fixture (circle/one/08:00): direct cue plus shape/count/clock scaffolds. Offline CLI creates scoped request JSONs and pending index in a new directory only; it does not record, synthesize, upload or approve audio. Existing candidate-manifest CLI remains the WAV validation route.

Verified: two new tests pass; actual preparation CLI created six requests for explicitly fictional rehearsal version. All 37 provider tests passed. Reviewed source ordering: lexicographic variant IDs; first failed attempt01, second02, third help. Initial plan playback can already play01, so first failure could previously repeat it; documented rather than falsely claiming novel narration on every retry. Human Tamil review, actual recordings, target-phone listening, authenticated publication and clinical review remain unperformed. Analog-clock cue must be checked against actual UI before recording. No provider calls or payments.

Final integration adds explicit reviewer clip purpose and prefers a distinct reviewed retry clip over the initial narration in the deterministic policy. Physical-device, fluent review and live provider checks remain open.

## Advanced continuation: bounded comprehension cues

Added a pure foreground `reminderPolicy.ts` planner plus four passing Node tests. Explicit opt-in and observed errors are required; latest success resolves a dimension; repeated unresolved errors rank first. Preferences select icon/audio/highlight presentation only. Dismissal persists under the caller's explicit refresh/version key. Caller must scope observations to active version in chronological order and avoid automatic refresh on render. No scheduling, notifications, dose changes or inferred missed doses.

Added `evaluation/adaptive_policy.py` with 21 authored dimension/history/allowlist cases and two evaluator tests including an intentionally unsafe selector. Python execution was blocked at handoff because integration venv did not yet contain pytest; root must run before claiming pass. Existing selector unchanged: typed strategy metadata is absent from SelectionContext, so genuine strategy-aware adaptation is not claimed. No training/model/provider execution or clinical benefit measured.
2026-12-15 — 300 synthetic dev requests exported locally without labels. Static agreement 183/300 with 20 missed HELP labels. First-unused agreement 192/300 with 36 missed HELP labels. Offline comparison rejects incomplete, duplicate and cross-split answers. Base and tuned results unavailable. Keep production rules.
December 15. Export a806f9c6 training state records 63/63 steps, three epochs, rank 16 and alpha 32. Verified the adapter digest 6d56f665241602ce1625a25be35707a42330a594b379a4402f73569632dd8f89 and 192 parameter shapes. Public base equivalence unconfirmed. Optional offline review path tested with synthetic decisions. No activation or accuracy claim.
Local public-base compatibility pilot completed. See docs/LOCAL_SELECTOR.md for strict versus parsed results. Twelve focused tests passed and a fictional worksheet round trip loaded in the runtime. No human signoff. Rules remain active.

### Gemini recovery
Based on feature/rehearsal-recovery at 3e408d3. Reviewer extraction retries transient failures once before a distinct Flash-Lite fallback within 100 seconds. Live rehearsal stays single-call. Local python -m pytest -q passed 126 tests and npm run build passed. Mock transports only. Google lists free input and output at https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite. Project quota and live output remain unverified.
