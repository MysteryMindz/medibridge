# MediBridge

How can a patient show they understand a prescription without reading a label? In this prototype, a reviewer approves a fictional plan and the patient practises using pictures and audio.

[Run locally](#run-the-demo) · [AI services](#what-each-ai-service-does) · [Architecture](#architecture-and-connectivity)

> **Project status:** Fictional demo only; no clinical validation. A package association or self-report does not prove medication contents or ingestion.

**Watch for the handoff**  
Follow one plan from pharmacist to patient to caregiver. Look for the difference between matching a package, demonstrating understanding and reporting a dose.

<p align="center">
  <img src="docs/demo/cover.svg" width="100%" alt="MediBridge — Which box? How much? When? A wordless way to practise a prescription." />
</p>

<p align="center">
  <strong>Unscripted 2026 &nbsp; / &nbsp; Track 02 &nbsp; · &nbsp; Care for Patients Who Can’t Read</strong>
</p>

<p align="center">
  <a href="https://medibridge-cpal.onrender.com/"><b>Open MediBridge ↗</b></a> &nbsp; · &nbsp;
  <a href="docs/demo/MediBridge-Demo.mp4"><b>▶ Watch the 3-minute demo</b></a> &nbsp; · &nbsp;
  <a href="#judge-access"><b>Judge access</b></a> &nbsp; · &nbsp;
  <a href="#run-the-demo">Run locally</a> &nbsp; · &nbsp;
  <a href="docs/CONTRACTS.md">API contracts</a>
</p>

![Illustrative MediBridge workflow: Approve: Reviewer checks plan → Practise: Wordless teach-back → Match: Enrolled package QR → Report: Separate self-report](docs/portfolio-flow.svg)

<sub>Animated workflow illustration; not a recording or performance result.</sub>

## Judge access

**[Open the pharmacist sign-in](https://medibridge-cpal.onrender.com/reviewer)**. Use reviewer access provided privately by the maintainers, or run the local rehearsal below. Leave *Reviewer credential* empty when using the hosted demo account.

Each sign-in opens a **fresh 30-minute fictional workspace**. Keep the reviewer tab open. Reloading or signing in again starts you over.

1. **Pharmacist** — Compare the two saved entries with the exercise card, tick the confirmation and select **Approve saved instructions**. Under **Active plan & package enrollment**, generate a label for each box. Use **Download circle PNG** before generating the second label, then **Download square PNG**.
2. **Patient** — Choose **Create patient access QR** and **Open patient preview** on the laptop, or scan the invitation with a phone. Choose a language and practise with the circle, one object and the morning clock. Select the scheduled clock. Use the QR image picker to try the square PNG first, then the circle PNG. Only the match enables the separate self-report action.
3. **Caregiver** — Back in the reviewer tab, choose **Create caregiver QR**, confirm the fictional handoff and select **Open caregiver preview**. Choose **Accept read-only invitation** to see the report. Each invitation works once within three minutes.

The public exercise uses fixed data and visual cues. It cannot access team profiles, upload files or use provider keys. [Watch the captioned demo](docs/demo/MediBridge-Demo.mp4) for the English and Tamil voice samples, or [run locally](#run-the-demo) if the hosted demo is unavailable.

## Can you show me how you’ll take it?

At the pharmacy counter, a patient nods and puts two similar boxes in a bag. **What happens when they get home?** MediBridge gives the patient a chance to practise before leaving. They match a sticker, count objects and choose a clock. A wrong answer tells the pharmacist where the instructions need another explanation.

[![Four frames from the patient interface showing a successful sticker match, an extra object, a rejected tag and a matching tag with a separate self-report button](docs/demo/practice.png)](docs/demo/MediBridge-Demo.mp4)

| 01 &nbsp; Match | 02 &nbsp; Practise | 03 &nbsp; Stop | 04 &nbsp; Report |
| :--- | :--- | :--- | :--- |
| Find the circle **sticker** on the box. The pill picture shows the dosage form. | Two objects appear where the plan calls for one. A different cue helps the patient retry. | The square tag belongs to the other box. The report button stays hidden. | The circle tag matches. The patient can now choose to record a self-report. |

> [!IMPORTANT]
> **Fictional demonstrations only.** Never enter real records. This prototype has no clinical validation. A tag checks a package association. A self-report records what the patient says. Neither proves what was in the box or whether a dose was taken.

## Inside the walkthrough

**[Download the captioned film · MP4 · 1080p](https://github.com/MysteryMindz/medibridge/raw/refs/heads/main/docs/demo/MediBridge-Demo.mp4)**

Every explanation is on screen. The only sounds are five English and Tamil app cues mixed into the recording. The reviewer example runs locally. The patient and caregiver scenes use a separate hosted plan and QR image files.

| Jump to | What to look for |
| --- | --- |
| **00:12** &nbsp; Reviewer | Check the source, save a private draft and confirm it before publication. The manual route works when Gemini is unavailable. |
| **00:54** &nbsp; Handoff | A single-use invitation opens the plan. Separate QR labels identify the enrolled packages. |
| **01:23** &nbsp; Patient | Watch the patient select a package, make a counting mistake, retry with a different cue and choose the time. |
| **02:07** &nbsp; Package check | Compare the two scans. Only the matching tag unlocks the separate report action. |
| **02:30** &nbsp; Caregiver | Read the practice history, help requests and self-reports separately. A missing report stays unknown. |

## Three views of one approved plan

**[Reviewer](https://medibridge-cpal.onrender.com/reviewer)** &nbsp; A pharmacist can capture a fictional prescription or enter it manually. Missing or unsupported instructions block publication. Each approval creates an immutable version with its own labels and audio approvals.

**[Patient](https://medibridge-cpal.onrender.com/patient)** &nbsp; The guide uses pictures and optional speech. Teach-back asks the patient to demonstrate the instructions. After a mistake, the explanation can change while the treatment stays fixed. If no suitable cue remains or the attempt limit is reached, the app requests help. The bell offers reminders while the guide is open.

**[Caregiver](https://medibridge-cpal.onrender.com/caregiver)** &nbsp; A read-only timeline lets a caregiver distinguish a difficult practice step from a later self-report. The server checks the active plan, package and scheduled occurrence in the same transaction that saves the report. Repeating a request cannot create a second report.

<details>
<summary><strong>Phone troubleshooting · access QR, package tags and grey speakers</strong></summary>

- **Opening the plan** — In the reviewer workspace, create a patient access QR. Scan it once within three minutes. The same phone can use a fresh invitation. Remember a personal phone for seven days only with permission.
- **Checking a box** — Use that box’s enrolled label inside the patient guide. A patient invitation cannot act as a package label.
- **Grey speaker** — No approved clip is available for the selected item and language. In the reviewer workspace, choose the topic, language and cue type. Listen to the WAV, check its transcript against the active plan and publish only after review. Reopen the guide and tap the speaker.
- **New prescription** — Recheck the labels and clips after approval. Earlier approvals stay with the old version. The [recording manifest](assets/audio/rehearsal/manifest.json) pairs each fictional sample with its transcript.

</details>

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

## What each AI service does

| Component | Evidence and limits |
| --- | --- |
| Gemini | Optional prescription-image extraction creates a draft. A fictional extraction on Render returned one item in 3.95 seconds and required reviewer confirmation. This single check measures neither accuracy nor typical latency. The rehearsal defaults to manual review. |
| ElevenLabs | English and Tamil recording candidates were generated for both fictional packages. The [24 WAV files](assets/audio/rehearsal/) cover two languages, two packages, three topics and two explanations per topic. Each clip requires review for its exact scope. The fresh two-package seed includes no approved speech. |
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
