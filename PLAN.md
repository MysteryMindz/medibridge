# MediBridge — Final shared build plan v3.0

13 December 2026 · Three developers · Track 02 · Proposed implementation

## Final judging priorities · 15 December 2026

The participant guide, pages 2 and 4, governs scoring. The older delivery schedule below is historical. The goal is an independent demonstration of which package, how much and when without reading. Give the patient the phone after the pharmacist prepares the plan. No coaching during the test.

| Judging area | Evidence to show |
| --- | --- |
| Problem understanding | Show how two similar packages can be confused at home. Have the pharmacist attach matching symbol labels without covering original instructions. The caregiver sees unresolved difficulties. |
| Innovation and originality | Demonstrate one wrong quantity, a different approved cue, then a fresh attempt. Distinguish package stickers from tablet or capsule illustrations. |
| Technical feasibility | Scan the private access QR on an ordinary phone. Check every patient step for visible text and numerals. Test the printed plan without browser headers. Keep the access QR separate from package tags. |
| Impact | Ask a first-time participant to match both packages, construct both quantities and choose both times unaided. Record first attempts, corrections, time and requests for help. Demonstrate swapped-tag rejection. Report only observed results. A self-report cannot verify ingestion. |
| AI and technology | Show the fictional image beside the Gemini draft, review before publication, then play reviewed cues. Identify deterministic retries accurately. Do not claim live tuned selection. |

Before departure give the patient the wordless take-home sheet. Repeat the three tasks with the sheet after closing the phone session. The printed plan is a reference only. It cannot check a tag or retrieve updates. Issue a fresh sheet and invite after a change. A one-use invite and a 30-minute session do not establish independent long-term digital access. Physical phone, paper, audio comprehension and unassisted user checks remain release gates.

## 1. Product decision

**MediBridge helps a patient understand a professionally verified medication plan, demonstrate it without reading, and check the enrolled package before recording a report.**

Build one polished, reliable loop:

**Prescription → reviewed plan → wordless guidance with English or Tamil audio → constructive show-me → error-specific explanation → fresh check → package association → patient report.**

Then add the flagship extension: **a professionally approved plan change re-teaches only the changed instructions and blocks stale confirmations.**

This combines the existing WINNING_PLAN.md safeguards and v2.0 adaptive design with a concrete three-person delivery structure. Neither source is overwritten. No application, training run or user outcome is claimed complete.

## 2. Requirements and scope

The official brief (pages 2, 4, 7–8) specifies a 15 December offline eight-hour event, four–five registered members, Track 02's text-free patient plan, and an official-template PPT submission. Adaption training is recommended; sponsor special mentions are optional. Exact final upload deadline, live judging format and prebuild rules still need confirmation.

**Our work capacity is three concurrent developers.** Spare accounts are continuity capacity, not extra people or guaranteed parallelism. A fourth/fifth registered teammate, if present, is not assumed available for development. Verify registration eligibility separately.

The schedule below estimates engineering effort without enforcing an artificial eight-hour product ceiling. It does not override event rules or authorize pre-event implementation. A owns recording organizer clarification. Until resolved, permitted planning/access preparation can continue; competition code/training waits.

### Must ship

- Reviewer sees source and nullable extracted fields; incomplete or unsupported regimens cannot publish. Every plan receives explicit approval.
- Immutable approved versions, enrolled physical-package associations and current-version validation.
- Wordless mobile patient flow with checked Tamil audio, replay, help and usable failure states.
- Constructive package/quantity/time show-me; retry with a different reviewed explanation; human help after two unsuccessful retries.
- Wrong, unknown, revoked and stale tag rejection; atomic, idempotent patient reports.
- Minimal caregiver/reviewer evidence view showing reports and unresolved comprehension dimensions, not inferred adherence.
- Safe provider fallbacks, repeatable fictional demo and actual verification evidence.

### Competitive additions, in order

1. **Fresh-task comprehension check:** rearrange options or use a matched new task so success is not simply remembering a button position. Never change the approved treatment to make a test.
2. **Approved-change re-teaching:** deterministic diff, reviewer-confirmed explanation, changed dimensions require new checks; preserve history without treating old success as current competence.
3. **Inspectable evidence timeline:** reviewer-only view of draft correction, approval/version, observed error, selected explanation, next attempt and package rejection. Rule-based events, not invented AI narratives.
4. **Bounded Adaption selector:** benchmark static/rules/base/tuned policies; deploy only if it meets the defined gates. Custom training is a testable engineering contribution, not a claim of clinical efficacy.
5. Optional delayed mock-task recall check after a short distraction, if evaluation capacity allows. Report its exact delay; do not call this durable learning evidence.

These are product hypotheses, not verified world-first features or guarantees competitors will lack them. [Research](docs/RESEARCH.md) explains the evidence and limits.

### Defer unless all release gates pass

Open-ended voice Q&A, camera medication identification, push reminders, extra languages, elaborate caregiver analytics, full authentication onboarding, offline confirmation and production healthcare integration. A camera resemblance score cannot authenticate medicine. No variable doses, as-needed regimens, liquids, injections, tapering or high-risk treatment examples in the initial demo.

## 3. Architecture and implementation decisions

Use a modular monolith: **React + TypeScript + Tailwind frontend, FastAPI backend, SQLite for one backend instance with a persistent disk**. All browser sessions call that one server; they never maintain independent authoritative databases. Do not use ephemeral/serverless SQLite or multiple workers that rely on process-local state. A selects PostgreSQL before G0 only if the actual host requires it, documents the decision once, and keeps the same contracts.

Serve the built frontend and API from one origin where practical. Local laptop demo is the guaranteed deployment target; a private HTTPS deployment is preferred for actual phone camera access, subject to hosting access. Do not buy infrastructure. No microservices, vector database, agent framework or general medical chatbot.

```mermaid
flowchart LR
  R[Reviewer + prescription] --> D[Draft extraction / manual entry]
  D --> G[Professional approval gate]
  G --> P[Active version + package bindings]
  P --> U[Wordless plan + approved audio]
  U --> T[Show-me + bounded adaptation]
  T --> V[Server package / version check]
  V --> E[Patient report + evidence timeline]
```

Gemini drafts structured fields. ElevenLabs renders reviewed scripts; only reviewed audio assets are released. Adaption chooses from approved explanation variants. Backend services exclusively own approval, active versions, tag validation and recording. Provider adapters cannot mutate these states.

Prefer simple prerecorded reviewed audio cached by script/voice/language/version hash over generating speech on every patient interaction. Precompute variant manifests. Use deterministic fixtures for development and visible reviewer-side provider status. Provider outages must never silently become a fabricated “live AI” demonstration.

For networked demo access use scoped opaque session credentials: reviewer, patient and caregiver. Patient enrollment binds the session to one fictional patient. Reviewer privileges cannot be selected by a client role toggle. A caregiver view requires its own read-only scope. No account signup system is needed. Keep browser credentials out of URLs/logs where feasible; no clinical data in QR tokens. All mutating routes enforce role and patient scope.

See [contracts](docs/CONTRACTS.md) and [repository layout](docs/REPOSITORY.md).

## 4. Three-person split

| Role | Primary work | Cross-review duty | Must not independently rebuild |
|---|---|---|---|
| A — Platform and integration | Baseline, API/contracts, persistence, reviewer UI, approval/version/enrollment/reporting, deployment, merge queue | C's boundary validation and data isolation | B's patient UI or C's adapters |
| B — Patient experience | Shared design system, wordless flow, constructive simulator, scanner UI, caregiver/timeline display, mobile checks | A's reviewer-to-patient journey and release rehearsal | Backend authority or clinical rules |
| C — Intelligence and evidence | Gemini adapter, reviewed audio pipeline, rule/AI selector, evaluation fixtures and training experiment | A's safety regression cases and B's retry behavior | Application scaffolding or shared schema |

Everyone tests their own code. Cross-review is additional, not a substitute. A consolidates the task board from role status files. B coordinates Tamil audio review; C supplies the scripts and assets. A coordinates professional clarification/review. If these reviewers are unavailable, mark the demo review as simulated and do not claim validated clinical or linguistic performance.

**Model use:** Sol High is a reasonable implementation default given available capacity. Astra Low is fine for most tasks; use Astra Medium for shared architecture, consequential review and hard integration. Escalate effort when a concrete failure warrants it. Model choice does not replace tests. Do not run all accounts against the same files or assume more reasoning always improves results.

## 5. Timing and milestone gates

Estimates are planning ranges for three developers working concurrently, not guarantees. They exclude unpredictable model queues, approvals and participant recruitment. Start T0 only when permitted implementation begins. Each block starts when its prerequisites pass; don't accumulate failed gates behind polished UI.

| Gate / cumulative estimate | A | B | C | Evidence needed to advance |
|---|---|---|---|---|
| G0, 0–1 hour | Shared app skeleton, contracts, one DB, dev scripts, CI command entrypoints | Wordless interaction storyboard/assets against contracts | Provider schemas, reviewed-script inventory, fake adapter responses | All three run the same baseline; contract fixtures agree |
| G1, 1–4 hours | Manual approval, enrollment, report transaction | Plan → scan → report UI | Deterministic selector + cached-audio contract | One manual fictional vertical slice works end to end |
| G2, 4–8 hours | Extraction wiring, role isolation, stale/wrong/replay rejection | Constructive show-me, retries/help, caregiver view | Real Gemini + speech integration, boundary tests | All submitted commitments pass; providers/fallbacks honestly labeled |
| G3, 8–12 hours | Atomic plan replacement, delta endpoint, evidence events | Changed-instruction flow, fresh tasks, timeline | Family-split evaluation, selector benchmark, permitted training | Approved change forces targeted recheck; old report race rejected |
| G4, 12–16 hours | Hosting, regression, reset and release tag | Mobile polish, real phone checks, demo recording | Actual metrics, failure analysis, sponsor provenance | Critical failures zero in enumerated suite; reproducible demo |
| Buffer, additional 2–4 hours if available | Resolve integration defects | Accessibility/wordlessness fixes | Evaluate independent cases | Feature freeze; no speculative scope expansion |

**Target:** roughly 12–16 elapsed engineering hours plus buffer for the expanded version; reestimate after G1. This can be spread across permitted sessions. Do not mistake weekly account quota for elapsed team time.

Integrate at least every 60–90 minutes: 5-minute status check, small PR, relevant checks, manual vertical-slice smoke. No late merge of three large applications. While waiting for G0, B prepares UX specifications and C prepares adapter specifications; executable modules begin after the shared baseline, not independent scaffolds.

If organizers allow only the event's eight hours: G0–G2 is the release, G3 only if ahead; reserve the final 90 minutes for freeze, tests, PPT and rehearsal. Attempt sponsor training only if permitted and independently feasible. If more build time is permitted, follow all gates without adding low-value breadth.

## 6. Definition of done and autonomy

The receiving Codex should read its role handoff and proceed through ready owned tasks. Do not request a new plan every session. A normal task is done only after code, integration, meaningful tests, relevant browser checks and a recorded commit/PR are available. Use `todo → doing → review → done`; `blocked` requires a specific cause and safe next task. “Done” requires merge and evidence; unmerged work remains review.

For dependency waits, use the agreed fixture and label it; don't invent another service or alter contracts silently. After 20 minutes of repeated environment/provider failure, record the blocker, switch to an approved fallback and continue useful work. This does not authorize bypassing correctness or permissions.

At a session/account transition, update only your role status with branch, commit, dirty files, exact checks, remaining failure, next action and integration needs. The next Codex starts there. Three active humans remain the concurrency limit unless the team explicitly changes it.

## 7. Release and claims

See [acceptance](docs/ACCEPTANCE.md) and [demo](docs/DEMO.md). Release must distinguish implementation tests, provider tests, synthetic model evaluation, convenience-sample usability and clinical validation. No clinical outcomes are assumed. Keep the deterministic selector if tuning is worse or inconclusive.

Presentation: preserve official template/branding/order, replace planned claims with measured results where available, complete team details, explain each sponsor's actual contribution, and make the four key demonstration moments obvious. Existing v0.4 is a reference, not evidence that final-round submission is ready.

## 8. Change policy

No new feature enters the active backlog unless it has an owner, acceptance check, dependency, effort estimate and clear demo/user value. A records accepted changes here in a short dated entry; affected owners approve contract changes. Safety defects outrank polish. If ahead, strengthen evaluation and recovery before adding a chatbot.

Initial v3 decisions: three developers only; SQLite single-instance default; manual vertical slice first; constructive show-me and approved-change re-teaching prioritized; evidence timeline added; broad voice/chat/camera features deferred; no claimed results or guaranteed novelty.


### 14 December implementation sequencing update

The user confirmed pre-event coding permission and requested maximum independent A progress while B/C have not started. A advanced server-side source handling, task/attempt authority, plan diffs and evidence endpoints after the manual backend passed, so B/C can integrate against stable contracts. This does not advance the full G1/G2 product gate: patient UX, provider adapters and reviewed Tamil assets are still pending. No deferred chat, camera-identification or reminder features were added. Reviewed explanation selection remains replaceable through an injected port. Reviewer styling uses scoped CSS; B can propose Tailwind setup through A if needed.
