# Shared engineering instructions

## Read and act
- Read README.md, PLAN.md, TASKS.md, docs/CONTRACTS.md and your assigned handoff before editing. Read only task-relevant research thereafter.
- Inspect the existing implementation before scaffolding. Only A creates the shared application baseline. Never build three separate applications.
- Work autonomously through ready tasks assigned to your role, in dependency order, one integrated feature at a time. Do not repeatedly ask permission for routine reversible implementation already authorized by your developer.
- Organizer permission for pre-event coding/training is unknown. Follow docs/READINESS.md; the user may provide updated authorization/rules. Do not treat this repository as evidence permission exists.
- Do not start application work merely because these instructions are being read while preparing the planning package.

## Ownership and coordination
- Use a separate clone and feature branch per developer. No shared working directory across humans. Multiple local agents require isolated worktrees.
- A: backend core/API/persistence, reviewer UI, contracts, root manifests/lockfiles, integration/CI/deployment and TASKS.md.
- B: patient/caregiver/shared UI, frontend UX tests and visual assets.
- C: provider/intelligence modules, reviewed-audio tooling and evaluation.
- Each role writes only its own docs/status/{A,B,C}.md. A consolidates status into TASKS.md. Do not claim another role's work.
- Request a contract change through your status/PR before changing another owner's interface. Agree on its version and compatibility; no silent schema changes.
- Keep PRs small. A merges B/C PRs; B or C reviews A's consequential changes. Never force-push shared branches or overwrite collaborators' work. Protection is recommended but not assumed configured.

## Product invariants
- Every published plan needs explicit professional review. AI output is an untrusted draft, including apparently complete output. No invented dose, duration or schedule.
- Only simple fixed oral-solid fictional regimens initially. Unsupported/unclear instructions block release and require clarification.
- Patient app-owned screens contain no visible text or numerals, including errors, loading, camera overlays, photos and badges. Accessible names may exist for assistive technology. OS/browser prompts are external; document them.
- Personalization selects reviewed explanation IDs; it never changes clinical instructions. Invalid/late provider output uses deterministic rules.
- Validate active version and enrolled association again inside the report transaction. A scan never proves contents, authenticity or ingestion.
- Events are patient reports. Missing events are unknown, not confirmed missed doses. Offline mode cannot authorize a report.
- Use fictional data; keep API keys server-side. Never commit secrets, raw private records or tokens. Do not expose mutation endpoints publicly without scoped authorization.

## Delivery loop
1. Pull the agreed baseline; inspect the assigned task and acceptance checks.
2. Implement a complete narrow workflow with failure handling.
3. Run meaningful tests/build/type checks relevant to the change. Verify changed browser journeys on real UI where applicable.
4. Record exact checks, results and limitations in your status file and PR. A fixture is not a live provider result.
5. Commit, open a PR when remote access works, then continue an independent owned task. If blocked, use a safe contract fixture or take a ready task; never pretend the dependency exists.
- Consult current official SDK documentation before implementing integrations. Pin dependencies at baseline; avoid opportunistic upgrades.
- No new paid services, external messages, human studies, public exposure or clinical use without the corresponding authorization.
- Before switching accounts, record branch, commit, changed files, checks, blockers and next command. Never copy credentials into handoffs.
- Completion means integrated and verified, not merely generated code. Do not fabricate metrics or guarantee winning.
