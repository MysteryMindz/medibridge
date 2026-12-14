# MediBridge

**Understand the plan. Show it back. Check the package.**

Track 02: Care for Patients Who Can't Read — Unscripted 2026.

The implementation includes the reviewer workspace, source handling, reviewed/versioned plans, enrolled QR packages, atomic reports, task/attempt authority, approved-audio registry, help and audit APIs. The A/C integration adds opt-in Gemini draft extraction, deterministic explanation selection and candidate audio tooling. The fictional browser journey now includes the wordless patient plan, teach-back, tag checks and caregiver evidence. Live provider access, reviewed Tamil audio and physical-phone scanning remain unverified. See [demo integration](docs/DEMO_INTEGRATION.md) and the [finale runbook](docs/FINALE_RUNBOOK.md). Start integration from [G0_HANDOFF.md](docs/G0_HANDOFF.md). See [A verification](docs/A_VERIFICATION.md) and [local deployment](docs/DEPLOYMENT.md).

## Local development (Python 3.12, Node 24)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm.cmd ci
python scripts/setup.py
npm.cmd run dev
```

On Linux/macOS use `source .venv/bin/activate` and `npm` instead of `npm.cmd`. Open http://127.0.0.1:5173. API health: http://127.0.0.1:8000/api/v1/health.

Verification: `python -m pytest -q`, `npm.cmd run build`, `npm.cmd run contracts` (activate the virtual environment first). Generated contracts and types must be committed together. Local credentials and database live under ignored `.local/`; provider keys are never needed for the manual workflow.

## Start here

1. Read [PLAN.md](PLAN.md), then [AGENTS.md](AGENTS.md).
2. Each of the three developers chooses exactly one role: [A — Platform](docs/handoffs/A_PLATFORM.md), [B — Experience](docs/handoffs/B_EXPERIENCE.md), [C — Intelligence](docs/handoffs/C_INTELLIGENCE.md).
3. Give that handoff to your Codex in your own clone. It specifies the first task and autonomous working loop.
4. A owns [TASKS.md](TASKS.md), the merge queue and shared contracts. Each role maintains its own handoff status file to avoid concurrent board edits.
5. Resolve the external prerequisites in [READINESS.md](docs/READINESS.md). Do not interpret an unchecked organizer-permission item as permission to prebuild.

Repository: https://github.com/MysteryMindz/medibridge (private).

## Document map

| File | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | Product decisions, three-person split, milestones and priorities |
| [TASKS.md](TASKS.md) | Canonical implementation backlog and current evidence |
| [docs/CONTRACTS.md](docs/CONTRACTS.md) | Entities, APIs, state transitions and ownership |
| [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) | Requirement traceability, failure tests and release gates |
| [docs/AI_EVALUATION.md](docs/AI_EVALUATION.md) | Sponsor integrations, training and honest evaluation |
| [docs/RESEARCH.md](docs/RESEARCH.md) | Evidence, new product improvements and novelty limits |
| [docs/REPOSITORY.md](docs/REPOSITORY.md) | Folder ownership, Git workflow and deployment approach |
| [docs/DEMO.md](docs/DEMO.md) | Live demonstration, backup and submission checklist |
| [docs/READINESS.md](docs/READINESS.md) | External prerequisites and permissions |

Use fictional data only. This is a hackathon prototype, not a clinical deployment. Original plans, official brief and existing deck are preserved in [references](references/README.md); this plan supersedes their implementation sequencing, not the official rules.
