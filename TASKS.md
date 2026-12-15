# Canonical task board

A owns this file. B/C report through their status files and PRs. Developer A foundation and A/C provider wiring are in **review**; the fictional B journey is integrated. Real device and live demo verification remain pending. Estimates are owner-hours and overlap across developers; they are not additive elapsed deadlines.

| ID | Priority | Owner | Depends on | Deliverable / acceptance | Estimate | State | Branch/PR / evidence |
|---|---|---|---|---|---|---|---|
| T00 | Blocker | A | External | Record organizer rules, registration and actual access; see readiness | 0.5 | doing | Pre-event coding allowed by user 13 Dec; registration/handles pending |
| T01 | P0 | A | T00 for code | One runnable scaffold; dev/build/test commands; contract fixtures; one DB | 1 | review | Baseline and typed schemas ready; docs/G0_HANDOFF.md; PR #1 |
| T02 | P0 | A | T01 | Manual draft, missing-field block, immutable approval, reviewer scope | 2 | review | Source/manual reviewer flow complete; 27-test milestone and browser evidence |
| T03 | P0 | A | T02 | Enrollment, active-version checks, atomic/idempotent report | 2 | review | QR enrollment, atomic reporting and races verified; PR #1 |
| T04 | P0 | B | T01 | Shared visual system and wordless plan, replay/help/failure states | 2 | review | Wordless patient plan, reviewed audio replay and help; mobile-width Chromium smoke |
| T05 | P0 | C | T01 | Reviewed-variant schema, deterministic selector, invalid-output fallback | 1.5 | review | Deterministic approved-variant selector; offline fixtures |
| T06 | P0 | B | T03,T04 | Scanner + report + minimal caregiver view, permission-denial path | 2 | review | Local QR frame/photo decode, association and separate self-report passed in Chromium; physical camera pending |
| T07 | P0 | C | T01 | Nullable Gemini extraction adapter + errors + source evidence | 1.5 | review | Opt-in Gemini draft adapter; mocked transport verified |
| T08 | P0 | A | T02,T07 | Reviewer extraction wiring; no unreviewed publication | 1 | review | Runtime wired; offline provider rehearsal and manual fallback tested; one live fictional extraction stayed in review |
| T09 | P0 | C | T05 | Checked Tamil scripts/audio manifests; provenance and fallback | 2 | doing | 12 English/Tamil candidates pending fluent review and phone playback |
| T10 | P0 | B | T04,T05,T09 | Constructive show-me; changed explanation; bounded retry/help | 2 | review | Constructive tasks, distinct reviewed retry cue and bounded help tested |
| T11 | P0 | A | T03,T06,T08,T10 | G2 integrated safety suite and provider/fallback disclosure | 1.5 | review | Integrated fictional story plus failure suite; actual Tamil and phone remain unverified |
| T12 | P1 | A | T11 | Approved plan replacement/diff, atomic stale report rejection | 2 | review | A replacement/diff/stale protection ready; changed dimensions integrated |
| T13 | P1 | B | T10,T12 | Fresh task and change-specific re-teaching; no stale success reuse | 2 | review | Changed-dimension indicators and active-version tasks; backend version isolation tested |
| T14 | P1 | C | T05,T11,training permission | Held-out rules/base/tuned comparison; actual model decision | 3–5 + queue | doing | Blind export and two baselines verified. Awaiting base and tuned predictions. |
| T15 | P1 | A | T11 | Event timeline API and read-only role scoping | 1 | review | Scoped timeline and observed attempts/help implemented; PR #1 |
| T16 | P1 | B | T15 | Inspectable reviewer/caregiver timeline + limitations | 1 | review | Read-only reports, attempts and help with explicit limitations |
| T17 | P0 release | C | T11 | Independent failure fixtures, measured latency/metrics report | 1.5 | review | 11 synthetic release-boundary cases passed; no live benchmark |
| T18 | P0 release | A | T11 | Persistent deployment/local backup, reset, role/access checks | 1.5 | doing | Fresh isolated rehearsal, offline serve, backup and isolated recovery verified; optional host not set up |
| T19 | P0 release | B | T11,T18 | Real-phone/browser critical journeys; screenshots; wordlessness | 1.5 | doing | 390 px Chromium plus local QR frame/photo fixtures passed; physical phone/audio pending |
| T20 | P0 release | A | T17,T18,T19 | Freeze/tag release; checklist, PPT facts, integrated signoff | 1 | blocked | Runbook ready; actual phone/audio rehearsal and team sign-off still pending; no tag |
| T21 | P0 release | B | T20 | Three-minute demonstration + disclosed recording backup | 1 | doing | Three-minute runbook ready; presenter rehearsal and recording pending |

Optional tasks are not automatically authorized work: delayed recall experiment, additional reviewed language, reference-only offline cache. Pull one only after core release gates pass and record a scoped task here.

Remote repository exists; planning package publication is recorded in the delivery report. Teammate access and branch-protection configuration are not assumed complete.

14 December laptop milestone: alternate-format quantity practice and reviewer instruction evidence implemented on review/laptop-rehearsal. 89 backend and 12 patient utility tests plus Chromium flow passed. These increments do not close T09/T19/T20/T21 human/audio/device/release gates; T14 remains unstarted. See docs/LAPTOP_HANDOFF.md and docs/status/A.md.

December 14 provider update supersedes earlier setup notes. T08 live extraction returned application 503 once. T09 has 12 pending English and Tamil candidates, 437 credits. T14 training permitted by user, pending budget and reviewed data. T19 phone and T20–21 release remain open. See docs/status/A.md.

December 14 follow-up supersedes the earlier T08 failure. One live fictional Gemini extraction succeeded in the reviewer browser and remained unpublished. T14 still requires verified sponsor/free coverage and independent labels. See docs/status/A.md.
December 15 T14 training export inspected. Offline evaluation and opt-in reviewed cache implemented. Keep rules active until evidence and human checks in docs/LOCAL_SELECTOR.md are complete.
December 15 T11 and T18. One-time patient onboarding and two-item rehearsal tested. T09, T19 and release gates still require human and phone evidence. See docs/DEMO_WALKTHROUGH.md.
