# MediBridge

**Which medicine? How much? When?** MediBridge turns a reviewed prescription into a wordless guide that patients can practise using before they leave the pharmacy.

[Open hosted demo](https://medibridge-cpal.onrender.com/) · [Run locally](#run-the-demo) · [Three-minute walkthrough](docs/DEMO_WALKTHROUGH.md) · [Architecture and API](docs/CONTRACTS.md) · [Deployment](docs/DEPLOYMENT.md)

**Unscripted 2026 · Track 02 · Care for Patients Who Can’t Read**

> **Fictional data only.** This hackathon prototype has no clinical validation. Never upload real prescriptions or personal records. A matching tag establishes a package association. Only the patient can report taking a dose, and a report cannot establish ingestion.

## What to watch for

Imagine a patient leaving the pharmacy with two similar boxes. The patient can recognize a circle and a square but cannot read the instructions. A reviewer pairs each box with a symbol and a QR label. The patient uses pictures, clocks and objects to show which box, quantity and time go together.

| Workspace | What the user does | What MediBridge checks |
| --- | --- | --- |
| [Reviewer](http://127.0.0.1:8038/reviewer) | Checks a draft against its source, approves the plan and enrolls each package | Missing or unsupported instructions block publication. Approval creates an immutable version. |
| [Patient](http://127.0.0.1:8038/patient) | Opens the plan, practises the instructions, checks a package and separately records a self-report | Wrong tags block reporting. The server rechecks the active plan, package association and scheduled occurrence when saving. |
| [Caregiver](http://127.0.0.1:8038/caregiver) | Reviews practice attempts, help requests and patient reports | Missing reports remain unknown. The caregiver has read-only access. |

**Teach-back** lets a patient demonstrate understanding by selecting a symbol, constructing a quantity or choosing a time. After an error, the system can offer another reviewed explanation. When no suitable cue remains or the attempt limit is reached, it records a help request. The treatment stays fixed.

## Run the demo

Use **Python 3.12** and **Node.js 24** from the repository root. The local rehearsal needs no provider keys. It creates an isolated SQLite database, private role credentials and two fictional QR images. It simulates reviewer approval so you can start with a complete plan.

~~~sh
python -m venv .venv
~~~

Activate the environment using `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in macOS or Linux. On Windows, use `npm.cmd` if PowerShell blocks npm scripts.

~~~sh
python -m pip install -r requirements.txt
npm ci
npm run build
python scripts/rehearse.py check
python tests/e2e/seed_multi.py .local/multi-demo
python scripts/rehearse.py serve .local/multi-demo --port 8038
~~~

The seed uses the current date in India. For a fresh rehearsal choose a new directory in both commands. Existing directories are protected against overwrites.

### Show the safety checks

1. Open [MediBridge](http://127.0.0.1:8038/). The landing page’s picture match is a preview. Enter **Reviewer** for the connected workflow.
2. Open `.local/multi-demo/sessions.json` privately. Find the entry with role `reviewer` and use its key as the credential. Keep credentials and QR images out of recordings.
3. Select **Create patient access QR** and **Open patient preview** on the laptop. The access code works once within three minutes. It opens a 30-minute patient session tied to the approved version.
4. Choose the **circle**, practise with one object and select the morning clock. In the package image picker, load `qr-square.png` from the demo directory. Confirm the check. Reporting should remain unavailable.
5. Load `qr-circle.png` and confirm. Use the separate hand button to record a fictional self-report. Try the square with two objects and the evening clock.
6. Open **Caregiver** using its own credential. Compare the self-reports with the practice evidence.

The two package images are already enrolled. Generating replacement labels invalidates them. The patient access QR is separate from both package labels.

For a blank workspace, replace the seed command with `python scripts/rehearse.py prepare .local/multi-demo` using a fresh directory. Start the server, load the fictional example, check the dates and approve it before enrolling packages. See the [full walkthrough](docs/DEMO_WALKTHROUGH.md) for failure cases and the [finale runbook](docs/FINALE_RUNBOOK.md) for backup and recovery.

## Where AI is used

| Component | Evidence and limits |
| --- | --- |
| Gemini | Optional prescription-image extraction creates a draft. A fictional extraction on Render returned one item in 3.95 seconds and required reviewer confirmation. This single check measures neither accuracy nor typical latency. The rehearsal defaults to manual review. |
| ElevenLabs | English and Tamil recording candidates were generated for both fictional packages. Six English circle clips were published in a local rehearsal. Each clip requires review for its exact scope. The fresh two-package seed includes no approved speech. |
| Adaption | A Qwen3.5-2B LoRA adapter was trained. One local compatibility run demonstrated inference. The tuned answer matched the synthetic target only after handling a trailing newline. No accuracy claim follows from one example. |
| Default selector | Deterministic rules choose among approved cues. Optional offline model decisions require exact context matching and independent review before use. |

[Provider rehearsal](docs/PROVIDER_REHEARSAL.md) · [Model evaluation and limitations](docs/LOCAL_SELECTOR.md) · [Synthetic dataset](evaluation/selector_v1/README.md)

## Architecture and connectivity

React and TypeScript provide all three workspaces. FastAPI serves the built frontend and the API from one origin. A single SQLite instance holds the fictional plan history, package bindings, practice evidence and reports.

- **Offline** — A loaded patient tab can retain a reference for up to 15 minutes. A fresh offline navigation shows a reconnect screen. Reporting requires an online check. The service worker never queues reports or caches private API responses.
- **Physical phone** — Use a reachable, approved HTTPS origin for camera access. Laptop loopback links cannot connect a phone to the laptop. Test camera permission, playback and both package outcomes on the actual device.
- **Render** — Run one process on one instance. The free rehearsal is disposable and can lose all data on spin-down or restart. Persistent storage requires a paid disk. Restarts invalidate temporary access codes and grants in either mode. Follow the [hosting guide](docs/DEPLOYMENT.md) for configuration.

## Develop and verify

After installing dependencies, use `python scripts/setup.py` and `npm run dev` for a separate local development session. Open the [Vite frontend](http://127.0.0.1:5173/) and check [API health](http://127.0.0.1:8000/api/v1/health).

~~~sh
python -m pytest -q
node --experimental-strip-types --test "frontend/src/patient/*.test.mjs"
npm run build
npm run contracts
git diff --exit-code -- contracts frontend/src/generated/api.d.ts
~~~

The contract check regenerates tracked files. Review intentional schema changes together with their TypeScript definitions. For end-to-end verification, run the [two-package browser test](tests/e2e/multi_browser.mjs) against a fresh seed using the [walkthrough](docs/DEMO_WALKTHROUGH.md). It consumes two fictional reports.

| More detail | References |
| --- | --- |
| Product decisions | [Plan](PLAN.md) · [Research](docs/RESEARCH.md) · [Acceptance criteria](docs/ACCEPTANCE.md) |
| Engineering | [Project instructions](AGENTS.md) · [Team ownership](docs/REPOSITORY.md) · [Task board](TASKS.md) |
| Evidence | [Platform](docs/status/A.md) · [Experience](docs/status/B.md) · [Intelligence](docs/status/C.md) |
