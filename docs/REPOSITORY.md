# Repository and delivery workflow

Private remote: https://github.com/MysteryMindz/medibridge

## Planned application layout

The planning documents exist now. The following application directories are targets for T01 and subsequent tasks, not claims of implemented software.

```text
medibridge/
  AGENTS.md PLAN.md TASKS.md README.md
  .env.example .gitignore .gitattributes
  .github/
    pull_request_template.md
    workflows/ci.yml                    # A implements with actual baseline commands
  frontend/
    src/
      app/                             # A: routing/bootstrap/API client
      reviewer/                        # A: reviewer workflow
      patient/                         # B: wordless patient flow
      caregiver/                       # B: read-only summary
      components/                      # B: shared visual components
      generated/                       # A: generated API types
    public/assets/                     # B: licensed/reviewed wordless visuals
    tests/                             # B: frontend/UX tests
  backend/
    app/
      api/ core/ db/                    # A: authority, routes, persistence
      providers/ intelligence/         # C: extraction, speech, selector
    tests/
      core/                            # A
      providers/                       # C
  contracts/                           # A: generated schemas and shared fixtures
  evaluation/
    fixtures/ datasets/ results/       # C: fictional cases and actual evidence
  assets/audio/                        # C: reviewed audio + manifest, no secrets
  tests/e2e/                           # B: cross-journey browser tests
  scripts/                             # A: setup/dev/reset/test commands
  docs/
    handoffs/ status/
    CONTRACTS.md ACCEPTANCE.md AI_EVALUATION.md
    RESEARCH.md READINESS.md DEMO.md REPOSITORY.md
```

A owns root dependency manifests/lockfiles and backend dependencies. B/C propose additions in their PR/status; A installs/pins them to avoid conflicting lockfiles. B owns frontend package changes after the baseline only by explicit agreement with A. No second frontend, extra backend or redundant Docker deployment.

## GitHub setup status and recovery

Private repository created via the signed-in browser. Command-line `gh` authentication was invalid during preparation, but Git remote access succeeded through the system credential path. Teammate access remains unverified. If PR commands using `gh` fail, use GitHub's browser or refresh your own login; never paste tokens into chat or files.

If the local package has no remote commit yet, authenticate then publish it as the initial planning commit. If uploaded through GitHub, clone that remote fresh rather than force-pushing an unrelated local root commit. Keep one history.

Teammate GitHub handles were not supplied. The owner invites the two developers after obtaining their exact handles, with repository access only. Do not invent identities or grant organization-wide permissions. No invitations have been sent by this plan.

Each developer, after access is confirmed:

```text
git clone https://github.com/MysteryMindz/medibridge.git
cd medibridge
git switch -c feat/a-foundation    # A only
git switch -c feat/b-experience    # B instead of A's branch
git switch -c feat/c-intelligence  # C instead of the other branches
```

Run only the branch command for your own role. Branch per small feature after the first baseline, e.g. feat/b-showme. Pull main before starting; use merge of origin/main to refresh a shared feature branch, avoiding force pushes. One PR per narrow deliverable.

A publishes G0 first. B/C then pull that merged baseline before implementing modules. For dependency work, build against committed contract fixtures, not guessed endpoints. Direct commits to main are for initial planning bootstrap only; subsequent work uses reviewed PRs.

Recommend main protection with one review, checks and no force pushes once actual checks exist and the private repository plan supports it. It is **not configured by this document**. If unavailable, enforce the same workflow manually. Do not invent CODEOWNERS GitHub handles.

## CI and local commands to implement at G0

A writes a concise setup section in README with real tested commands for clean installation, one-command development start, frontend build/typecheck, backend tests, browser tests and fictional demo reset. Pin runtime/dependency versions after inspecting installed tooling. CI must run those same real commands, not no-op placeholders.

Checks: backend unit/integration tests, frontend typecheck/build, owned UI tests, contract generation drift, core end-to-end smoke. Browser tests need seeded data and deliberate server startup/cleanup. No empty-suite success. Retain useful failure screenshots without private data.

## Deployment

Target one backend process and persistent database/storage. Prefer same-origin serving to reduce CORS and configuration problems. Local laptop supports a complete fallback; phone camera tests need secure context (HTTPS or supported localhost setup). Do not claim a phone demo works just because desktop localhost works.

Networked deployment requires scoped sessions, server-side secrets, bounded uploads, synthetic data, safe reset restricted to reviewer/demo operator, and a persistent volume or PostgreSQL selected before G0. Check actual host capabilities before choosing it. No automatic paid purchase or public deployment is authorized by this planning package.

## Account handoff

Commit ready work, preserve unready work without destructive cleanup, update docs/status/YOUR_ROLE.md with exact branch/commit, local paths, dirty files, tests and next command. The replacement Codex reads that status plus its handoff, confirms actual git state, then continues. Account quota is not a reason to change architecture or duplicate the repository. Never share account credentials among developers.
