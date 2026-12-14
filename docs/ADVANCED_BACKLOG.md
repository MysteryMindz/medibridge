# Advanced work and evidence

The protected baseline is `backup/alfred-current-progress` at `d7f27e19267fcfbeebca5543c8ebf1400a55c607`. Advance on `feature/advanced-intelligence`. The checked-in fictional demo remains separate. Do not confuse local fixtures, mock transport or software-browser tests with live account access or phone/human validation.

## Developer Pack v3.0 gates

- Verified before expansion: published-plan authority, scoped audio and evidence, extraction draft fallback, fresh teach-back, wrong/right tracked QR, duplicate-safe self-report, stale-version rejection, wordless Chromium demo, loopback rehearsal and backup.
- Human/external: exact organizer conditions and team access, authorized live Gemini and ElevenLabs checks as applicable, fluent review/recording of Tamil clips, actual phone/HTTPS, integrated sign-off and event recording. Do not train on Adaption until permission, quota, protocol and dataset are checked. Production use/public exposure not approved.
- Progress uses 22 original tasks: implemented/review-ready 1; partial 0.5; blocked/not started 0. No new advanced item substitutes for an unresolved mandatory release gate.

| Advanced track | State | Evidence / next gate |
|---|---|---|
| Conversational Tamil | Partial | Wordless, on-device-only recognition for a few exact approved-cue prompts. Plays only a reviewed clip for the current item/version/dimension; unsupported prompts offer human help. Browser contract mocked; actual Tamil language pack, microphone, and reviewed live recordings unverified. |
| Camera-assisted visual comparison | Review (fictional prototype) | Reviewer enrolls a bounded prop fingerprint; only an active QR permit can request comparison. A configured reference needs a current consistent result before report. Uncertain or superseded requests cannot confirm. No raw image retention, no authenticity, and no real-device or clinical calibration. |
| Adaptive reminders | Partial | Opt-in foreground practice cues use latest unresolved errors on the active version; icon, highlight or reviewed replay choices. No dose timing changes, background messages or clinical nudges. |
| Caregiver intelligence | Review | Patient-scoped evidence by version/item/dimension, recurring errors backed by counts and a read-only timeline; self-reports never imply ingestion. |
| Offline-first | Partial | In-tab expiring reference mode shows package symbols plus warning and hides all clinical controls, dosing/timing/audio and mutations until the server revalidates. No durable storage or mutation sync. |
| Multilingual accessibility | Partial | Reviewer/patient support Tamil, English, Hindi, Telugu and Malayalam audio, with strict per-language separation and local language-name speech when a suitable voice is installed. No medical auto-translation or substitute audio. Fluent recordings and real-device selection remain unverified. |
| Advanced comprehension | Partial | Foreground cues and version-aware existing re-teach; 21/21 authored selector cases verified locally. Read-only delayed recall eligibility is version/language scoped at 20 minutes. Fresh recall challenge, typed strategy matching and a real held-out model comparison are not implemented. |

Add evidence here as features land; use fake records only. States: Review = software implementation ready for review, not production or clinical readiness. Partial = proved subset with the unmet boundary listed.

On-device recognition requires an installed local language pack and a secure browser context. The app does not download language packs, fall back to network speech, save transcripts, or use them as clinical instructions. The recorded medical-cue library contains no verified extra-language clips at this point.

## Appearance prototype limits

Use only small wordless fictional PNG or JPEG props. In the reviewer view, generate a package binding and enroll one reference; changing the reference invalidates previous appearance checks. In the patient view, validate the QR for an explicitly selected slot, then upload a comparison image if the reference is enabled. Matching scores are evidence of appearance consistency under the fixture only. The comparison uses a simple 16×16 color fingerprint: it is not robust to all lighting, framing, or lookalike packages. Images over 2 MiB or 4 MP are rejected; a smaller image may be needed on the actual phone. Use the help action when unsure. The original QR-only path remains available for bindings without an appearance reference.

## Review evidence (14 December 2026)

- All 87 backend tests and 12 patient utility tests passed; TypeScript/Vite production build and OpenAPI/TS regeneration passed. Existing Starlette/httpx deprecation warning only.
- Chromium ran the full fictional flow both without and with an enrolled appearance reference. The reference-backed run hid reporting until comparison, blocked a different prop, then accepted a matching fixture. Both runs also exercised offline report blocking/recheck, language isolation, local voice routing with a mocked on-device recognizer, invalid tags, idempotent reporting and caregiver evidence.
- Selector audit: 21/21 authored cases, zero provider calls. These counts are software regression evidence, not model quality, clinical accuracy, genuine Tamil recognition, physical camera coverage or patient outcomes.
