# MediBridge 2.0 — Living Build Plan

**Team:** Putaapu Gang · 3 Codex-assisted developers + 1 QA/research/pitch owner  
**Status:** Proposed implementation plan; no completed feature or training result is implied.  
**Goal:** Build a differentiated, demonstrable medication-understanding companion, not just a prescription scanner.  
**Planning model:** Rolling milestones, not a fixed eight-hour scope. Update the plan as evidence, team capacity, access and progress change.

## 1. Direction and boundaries

Assume competitors may already be developing comparable products; their actual progress is unknown. Retain the three commitments in the submitted PPT: prescription integrity, adaptive teach-back and enrolled-package checks. Build the reliable core first, then add adaptive and advanced functionality in parallel or in subsequent increments. No feature is finished until it is integrated and tested.

Confirm organizer rules on pre-finale work before writing competition-specific code or training models. If permission is unresolved, use the kickoff for allowed planning, general tool learning, access verification and coordination. Use fictional prescriptions and packages for the prototype; it is not a clinical deployment.

**Non-negotiable product invariants:**
- Every published plan requires professional review; unclear required clinical fields block publication. AI never invents, approves, or changes doses or schedules.
- Patient-facing plan and all its app-owned interaction states have no visible text or numerals; offer approved audio, redundant shapes/colours, accessible controls and human help.
- Personalization changes communication only. The assistant answers from the active approved plan or refers the patient to human help.
- Tags identify recorded package associations, not chemical contents or ingestion. Camera similarity is advisory, never an override for a wrong/revoked tag.
- Validate current plan version at confirmation. Do not label a report as verified ingestion or absence of a report as a missed dose. Offline mode is reference-only when active validity cannot be established.
- Use synthetic data, keep credentials server-side, distinguish real services from fixtures, and report only actual test results.

## 2. Architecture that can evolve

Start with a modular monolith: React + TypeScript + Tailwind mobile-first PWA; Python + FastAPI; one canonical approved-plan data model; one database. Choose PostgreSQL (e.g. Supabase) at kickoff if access and team familiarity are adequate; otherwise use SQLite for the local single-instance demo with a migration-aware persistence layer. This is a provisional decision, not a commitment to two databases. Avoid a database migration mid-build unless justified by a real requirement.

```text
Reviewer UI -> Extraction adapter (Gemini) -> Draft / review service
             -> Approved immutable plan + package bindings
Patient UI  -> Approved visual/audio renderer <- Speech adapter (ElevenLabs)
             -> Teach-back -> Comprehension profile -> Strategy selector
             -> QR / optional image similarity -> Server-side association check
             -> Idempotent patient-reported event -> Caregiver summary
             -> Optional plan-grounded voice assistant / reminders
```

Use versioned API contracts and provider interfaces: `PrescriptionExtractor`, `SpeechProvider`, `StrategySelector`, `PackageMatcher`. Model failures must fall back safely; use capability flags for experimental modules. Keep approval, plan validity, package binding and event recording in deterministic backend services, outside AI providers. Stable interface boundaries let the team replace a model, database or UI module without redesigning the workflow. Changes across boundaries still require agreement, migration and tests.

## 3. Rolling backlog

P0 = required core; P1 = differentiating upgrades after or alongside a stable core; P2 = experiments pulled forward only when a dependency is ready and their value is clear. The order is revisable; the product invariants are not. Assign each item one owner.

| ID | Priority | Deliverable | Owner | Acceptance / proof |
|---|---|---|---|---|
| F01 | P0 | Shared repo, contracts, fixtures, runnable skeleton | A (B/C review) | All three can run the same baseline; documented interfaces |
| F02 | P0 | Gemini prescription draft and reviewer portal | A | Missing/ambiguous required field remains unresolved; manual fallback |
| F03 | P0 | Professional approval, plan versions and enrollment | A | Unapproved draft cannot publish; old version invalidates association |
| F04 | P0 | Wordless patient plan and approved Tamil audio | B + C audio | No visible words/numerals; replay and human help available |
| F05 | P0 | Teach-back and visual quantity simulator | B | Package/quantity/time exercises; incorrect choice produces approved retry |
| F06 | P0 | Comprehension map and adaptive rules | C | Repeated errors influence the next approved explanation; treatment unchanged |
| F07 | P0 | QR scan, validation, and report | A + B patient UI | Wrong, revoked or stale tags block confirmation; duplicates do not duplicate reports |
| F08 | P0 | Minimal caregiver view | B + A data | Shows reports and unresolved needs; no inferred ingestion or missed-dose label |
| F09 | P1 | Adaption training and benchmark | C | Rules vs base vs tuned on held-out scenarios; deploy tuned model only if justified |
| F10 | P1 | Personalized communication profiles | C + B | Different approved explanations selected for different error histories |
| F11 | P1 | Plan-grounded Tamil voice Q&A | C + B | Answer supported question, refuse unsupported question, refer to help; no new prescription advice |
| F12 | P1 | Camera-assisted package similarity | C + A | Flag visual disagreement as advisory; cannot bypass tag validation |
| F13 | P1 | Prescription change intelligence | A + B | Compare two approved versions; show reviewed changes and repeat relevant teach-back |
| F14 | P1 | Adaptive reminders | A + C + B | Change presentation/channel, not approved dosing schedule; user controls frequency |
| F15 | P1 | Caregiver intelligence | A + B | Summarize recurring comprehension problems from recorded events |
| F16 | P1 | Offline reference and cached audio | B + A | Previously approved guidance clearly represented as cached; no stale confirmation |
| F17 | P2 | Additional reviewed languages and accessibility refinements | B + C | Fluent review, wordless screens, target-user evaluation plan |
| F18 | P2 | Explainable comprehension recovery and confidence experiments | C + B | Compare recovery with baseline, avoid treating taps as proof of competence |

All work starts as `todo`, unless a developer demonstrates otherwise. For every feature, keep an actual state (`todo`, `doing`, `blocked`, `review`, `done`), owner, dependency, branch/PR and test evidence in `TASKS.md` or one GitHub board. Do not maintain duplicate boards.

## 4. Parallel ownership

| Member | Primary ownership | Branch / directory boundary |
|---|---|---|
| A — platform & integration lead | Backend contracts, persistence, reviewer workflow, approval/versioning, QR binding, integration | `feat/platform`; `backend/app/core/`, `backend/app/api/`, `frontend/src/reviewer/` |
| B — product experience | Design system, wordless patient screens, simulator, QR camera UI, caregiver view, PWA | `feat/experience`; `frontend/src/patient/`, `frontend/src/caregiver/`, shared UI (B owns it) |
| C — AI & intelligence | Gemini adapter, approved audio, comprehension model, Adaption benchmark, grounded assistant, image similarity | `feat/intelligence`; `backend/app/providers/`, `backend/app/intelligence/`, `evaluation/` |
| D — QA, research & pitch | Independent tests, fictional package props, Tamil-review coordination, competitor research, demo evidence and presentation | Test cases and demo documentation; reports issues to owners |

The table is a suggested assignment, not a claim about individual skills. A owns the merge queue and canonical API contract. Cross-module tasks have a single accountable owner; collaborators agree on the interface before editing. If assignments are changed, update the board first. Every developer tests their own code; D independently verifies integrated behavior.

## 5. Kickoff and milestone gates

**Kickoff (tonight, subject to organizer permission):**
1. Confirm what may be built before the event and confirm sponsor access, usage limits, team availability and Tamil review support.
2. A creates one private repository, minimal `AGENTS.md`, `PLAN.md` (this document), `TASKS.md` (live board), `docs/CONTRACTS.md` and `.env.example`. Never commit keys. Keep the submitted deck and winning plan as reference files, not repeated agent prompt content.
3. A establishes a runnable skeleton, commits the initial contracts/fixtures and pushes a known-good baseline. B and C can sketch modules against the agreed contracts while this is prepared; do not independently scaffold three apps.
4. Each developer creates their own branch from the baseline. If multiple agents share one machine, use separate Git worktrees; otherwise separate clones/branches suffice. A merges small reviewed PRs to `main`; developers rebase/merge regularly according to the team's chosen convention.

| Gate | Demonstrable result | Decision to advance |
|---|---|---|
| G0 — foundation | All teammates can run the app; fixtures and contracts available | Begin parallel feature work |
| G1 — first vertical slice | Manual approved fictional plan -> wordless guidance -> QR association -> patient report | Connect real providers and verify review/retry paths |
| G2 — submitted commitments | Gemini draft, mandatory review, Tamil audio, teach-back, invalid-tag rejection, caregiver report | Core safe enough for competitive upgrades |
| G3 — flagship intelligence | Profile-driven explanation selection, simulator and measured recovery; Adaption benchmark where available | Pull next differentiating features by impact |
| G4 — expanded product | Voice Q&A, advisory camera check, change intelligence, reminders, caregiver insights, offline reference (as feasible) | Check integration, UX and regression tests |
| G5 — demo release | Repeatable live workflow, actual benchmark evidence, backup and polished presentation | Tag a stable release; further changes require justification |

Gates are outcome-based, not fixed durations. If an owner finishes early, they pull the highest-value ready item or help unblock another owner. Do not wait for every item in a gate if an independent downstream task can safely start. Keep G1/G2 runnable throughout. A provider experiment must not block core integration.

## 6. Adaptation protocol

At each merged feature or meaningful checkpoint, each developer posts: **done + evidence / next / blockers / proposed changes**. The team reviews the remaining backlog. New research, competitor findings, quota limitations, bugs or faster-than-expected completion may change it.

For each significant change record one short entry in `PLAN.md` (or the board):

```text
Change ID / date:
What changed and why (evidence):
Expected patient or judging value:
Effort / dependencies / risk:
Affected contracts, tests and owners:
Decision: accept now / experiment behind flag / defer / reject
Owner + acceptance criterion + rollback path:
```

Use value, effort, evidence and integration risk to choose the next work. An urgent correctness/privacy issue overrides a cosmetic upgrade. Small compatible changes may be handled by the owner and reviewed in a PR; cross-cutting schema/API changes require all affected owners to agree and update contracts/tests before merging. Never silently rewrite the whole project. Prefer replaceable modules, backward-compatible migrations, and feature flags. Keep a known-good commit and demo fixture so a failed experiment can be disabled or reverted.

**When ahead:** improve measured teach-back recovery, build richer personalization, then pull the next ready P1; select P2 experiments only when there is a measurable patient benefit. **When blocked:** switch to the safe adapter/fallback or help an unblocked owner. **When behind:** retain the three submitted commitments and defer the least valuable optional feature. **When a better approach is discovered:** test it in isolation against the baseline, record evidence, and adopt only if the benefit outweighs the integration cost.

## 7. Codex working instructions (short shared `AGENTS.md` starter)

```text
Read PLAN.md, TASKS.md, docs/CONTRACTS.md and the assigned module before editing.
Work only on the assigned task and owned paths. Coordinate contract changes with A.
Use existing code and tests; avoid redundant research, rewrites, unrelated refactors,
and multiple design alternatives. Work in small commits on your feature branch.
Never invent clinical instructions, bypass review/tag validity, expose credentials,
or claim fixtures/training targets are live results. Use fictional data only.
Keep patient plan UI wordless. AI changes communication, not approved treatment.
Add tests for happy paths and failure paths. Run relevant tests before requesting merge.
If blocked by access, use a clearly labeled safe fallback and report the blocker.
Update the task state, changed files, test results, blockers and next action briefly.
Do not push directly to main or overwrite another owner's work.
```

### Initial prompts (one per developer after the kickoff baseline)

**A — platform:** `Implement F01–F03 incrementally on feat/platform. Establish the runnable app baseline and shared contracts first, then a verified fictional-plan flow with draft, professional approval, immutable versions and enrollment. Integrate C's extraction adapter through its agreed interface. Implement F07 backend and F08 data when the baseline passes. Add failure tests. Publish small PRs; report changed contracts before dependent work. Do not build B or C's modules.`

**B — experience:** `Implement F04–F05, patient-side F07 and F08 UI on feat/experience using the agreed contracts and fictional fixtures. Build one usable mobile-first wordless flow before visual polish. Use approved audio and distinct visual symbols; include wrong-choice retry, help, scanner failure and mismatched-tag states. Keep reviewer UI and backend outside your ownership unless agreed. Add UI tests and share integration readiness.`

**C — intelligence:** `Implement provider interfaces, Gemini extraction and checked-audio adapter, then F06 on feat/intelligence. The selector may return approved variant IDs only. Build a deterministic baseline and a clearly labeled fixture fallback. Once core integration is ready and training is permitted, run F09 and compare against rules and base model. Pull F10/F11/F12 in priority order when dependencies pass. Do not change clinical fields or approval logic; report actual metrics and blockers.`

Use ordinary Codex reasoning for routine implementation and reserve higher effort for difficult integration or architecture choices. Keep prompts scoped to one task or tightly coupled feature set; do not ask all three agents to build the entire product. Do not assume quota or model-training time is predictable.

## 8. Evidence and release checklist

- Demonstrate the submitted three scenarios end-to-end using fictional data: missing instruction blocks release; wrong quantity triggers revised guidance and retry; wrong or outdated tag blocks confirmation.
- Test version changes, duplicate confirmations, unknown/revoked tags, provider failure, unsupported voice questions and stale cached references.
- Review every patient screen for wordlessness, understandable shapes, replay/help, contrast and non-colour-only cues. Check actual audio meaning with a fluent reviewer; distinguish simulated professional review in the demo.
- Keep the proposed 1,800-case Adaption plan (1,200/300/300) as a starting hypothesis; confirm account limits, data rules and model availability. Report actual held-out metrics and compare with rules. A failed experiment is not a failed product.
- Measure first-attempt/retry comprehension on permitted mock tasks, failure-case pass/fail counts, cost and latency; do not claim clinical efficacy from synthetic or convenience samples.
- D owns a three-minute live demonstration, recording/fixture fallback explicitly labeled, actual test evidence and competitor comparisons. Preserve a stable release tag before last-minute experiments.

## 9. Revision log and unresolved decisions

| Version | Decision |
|---|---|
| 2.0 | Replace fixed-duration scope with rolling milestones and a prioritized, adaptive backlog. Keep submitted core promises and clinical safeguards. Split work across three developers plus independent QA. |

Still open: organizer permission to prebuild; actual sponsor credits, training limits and available model; final team skills and module assignments; database selection; production hosting and target-user/professional validation. No competitor progress or guaranteed winning outcome is claimed.

References for repository workflow: https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex · https://git-scm.com/docs/git-worktree
