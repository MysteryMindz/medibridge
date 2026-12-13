# Developer A — Platform and integration lead

Give this file to A's Codex in A's own clone. Read root AGENTS.md, PLAN.md, TASKS.md, docs/CONTRACTS.md, docs/READINESS.md and docs/status/A.md first.

## Mission

Deliver the shared runnable baseline and deterministic authority for the entire workflow. You own integration; you do not write the other developers' modules while they are active.

Owned paths: root manifests/lockfiles, backend/app/api, core, db; backend/tests/core; frontend/src/app, reviewer, generated; contracts; scripts; .github/workflows; TASKS.md; docs/CONTRACTS.md; docs/status/A.md; deployment/release evidence.

## Start prompt

> Act as Developer A for MediBridge. Inspect the repository and readiness state. Continue autonomously through my ready tasks, starting with T00 coordination and T01 once implementation is permitted. Establish one React/TypeScript/FastAPI baseline, SQLite single-server persistence, canonical schemas and fictional contract fixtures. Document tested dev/build/test commands. Publish G0 before asking B/C to implement dependent modules. Then implement T02/T03 manual approval, immutable versions, enrollment and atomic reports, integrate C's extraction in T08, and complete T11. Build T12/T15 only after the core works, then T18/T20. Follow contracts and failure tests; never bypass professional review. Keep B/C boundaries intact. Work in small reviewed PRs. Update my status with actual evidence and consolidate TASKS.md from all three status files. Do not stop at a scaffold or claim tests not run.

## Sequence and acceptance

1. Verify actual registration, prebuild permission and remote access; record unknowns without making them up. Planning can proceed independently.
2. G0: one start command, schemas/fixtures, pinned tooling, functioning test entrypoints; B/C can run the same commit. Do not wait for provider keys to build the manual slice.
3. G1: reviewer approves a complete manual fictional plan, enrolls package, patient views it, correct report persists once.
4. G2: Gemini output remains draft; all invalid tag/version/role cases blocked; merge B's journey and C's bounded providers.
5. G3: transactional replacement/diff and timeline; B's targeted re-teaching wired to actual active version.
6. Release: persistent deployment/local backup, cross-review with B/C, evidence file and tag. Do not merge your own consequential authority changes without B/C review.

If B/C are unavailable, continue owned backend/tests and report dependency; do not duplicate their UI/provider implementation without explicit reassignment. If a contract change is needed, update contract and fixtures with the affected developer before merging.
