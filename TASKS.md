# Canonical task board

A owns this file. B/C report through their status files and PRs. Developer A foundation and manual workflow are in **review**; B/C integration remains pending. Estimates are owner-hours and overlap across developers; they are not additive elapsed deadlines.

| ID | Priority | Owner | Depends on | Deliverable / acceptance | Estimate | State | Branch/PR / evidence |
|---|---|---|---|---|---|---|---|
| T00 | Blocker | A | External | Record organizer rules, registration and actual access; see readiness | 0.5 | doing | Pre-event coding allowed by user 13 Dec; registration/handles pending |
| T01 | P0 | A | T00 for code | One runnable scaffold; dev/build/test commands; contract fixtures; one DB | 1 | review | feat/a-foundation; baseline 009720a; build and contracts verified |
| T02 | P0 | A | T01 | Manual draft, missing-field block, immutable approval, reviewer scope | 2 | review | Manual draft/review/approval implemented; backend tests and browser passed |
| T03 | P0 | A | T02 | Enrollment, active-version checks, atomic/idempotent report | 2 | review | Atomic validation/reporting implemented; concurrency/revocation/stale tests passed |
| T04 | P0 | B | T01 | Shared visual system and wordless plan, replay/help/failure states | 2 | todo | — |
| T05 | P0 | C | T01 | Reviewed-variant schema, deterministic selector, invalid-output fallback | 1.5 | todo | — |
| T06 | P0 | B | T03,T04 | Scanner + report + minimal caregiver view, permission-denial path | 2 | todo | — |
| T07 | P0 | C | T01 | Nullable Gemini extraction adapter + errors + source evidence | 1.5 | todo | — |
| T08 | P0 | A | T02,T07 | Reviewer extraction wiring; no unreviewed publication | 1 | blocked | Awaiting C T07 extraction adapter |
| T09 | P0 | C | T05 | Checked Tamil scripts/audio manifests; provenance and fallback | 2 | todo | — |
| T10 | P0 | B | T04,T05,T09 | Constructive show-me; changed explanation; bounded retry/help | 2 | todo | — |
| T11 | P0 | A | T03,T06,T08,T10 | G2 integrated safety suite and provider/fallback disclosure | 1.5 | blocked | Awaiting B patient UI/teach-back and C adapters |
| T12 | P1 | A | T11 | Approved plan replacement/diff, atomic stale report rejection | 2 | todo | — |
| T13 | P1 | B | T10,T12 | Fresh task and change-specific re-teaching; no stale success reuse | 2 | todo | — |
| T14 | P1 | C | T05,T11,training permission | Held-out rules/base/tuned comparison; actual model decision | 3–5 + queue | todo | — |
| T15 | P1 | A | T11 | Event timeline API and read-only role scoping | 1 | todo | — |
| T16 | P1 | B | T15 | Inspectable reviewer/caregiver timeline + limitations | 1 | todo | — |
| T17 | P0 release | C | T11 | Independent failure fixtures, measured latency/metrics report | 1.5 | todo | — |
| T18 | P0 release | A | T11 | Persistent deployment/local backup, reset, role/access checks | 1.5 | todo | — |
| T19 | P0 release | B | T11,T18 | Real-phone/browser critical journeys; screenshots; wordlessness | 1.5 | todo | — |
| T20 | P0 release | A | T17,T18,T19 | Freeze/tag release; checklist, PPT facts, integrated signoff | 1 | todo | — |
| T21 | P0 release | B | T20 | Three-minute demonstration + disclosed recording backup | 1 | todo | — |

Optional tasks are not automatically authorized work: delayed recall experiment, additional reviewed language, reference-only offline cache. Pull one only after core release gates pass and record a scoped task here.

Remote repository exists; planning package publication is recorded in the delivery report. Teammate access and branch-protection configuration are not assumed complete.
