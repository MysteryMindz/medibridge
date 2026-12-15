# Local and single-instance deployment

This is a fictional-data demonstration.

## One-command local development

Run setup from README with the virtual environment active, then:
- Windows: npm.cmd run dev
- macOS/Linux: npm run dev

Both servers bind to loopback. Stop with Ctrl+C. The launcher stops its child processes. Backend-only: python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000.

## One-origin release preview

1. npm.cmd run build
2. python scripts/setup.py
3. python scripts/serve.py
4. Open http://127.0.0.1:8000/reviewer.

The server exposes the built frontend and API together. The patient and caregiver routes are /patient and /caregiver. For hosted operation follow the dedicated Render section below.

For an authorized networked demo, use an HTTPS reverse proxy and one persistent backend instance. Configure MEDIBRIDGE_DATA_DIR in the process environment to an absolute private persistent directory, run setup there, and keep sessions.json private. Do not deploy this SQLite app on an ephemeral filesystem or scale it to multiple independent instances. Current setup supports one fictional patient per local generated set of credentials. It is not a patient-registration product.

Camera testing on a physical phone requires HTTPS or another supported secure context. Desktop localhost success does not establish phone-camera support. Public exposure and paid hosting remain outside the current authorization.

## Credentials and content

scripts/setup.py generates unique opaque session credentials and preserves an existing file. The session map binds each credential to an actor, role and patient. For the local demo, read your own file and enter only the reviewer credential in the reviewer UI; B/C use their appropriate roles. Do not put credentials into URLs, logs, fixtures, PRs or frontend builds.

Uploads are bounded to 8 MB. PNG/JPEG sources are decoded and normalized to PNG with a 12-million-pixel limit and metadata removed. WAV audio is bounded to 180 seconds and checked before an explicit reviewer approval can publish it. Image sources stay reviewer-only; patients can retrieve only active-version approved audio. All data is fictional.

## Backup and reset

python scripts/backup.py makes a consistent timestamped database backup without overwriting old backups. It does not copy the credential file.

To reset: stop the app, then run python scripts/reset_demo.py --confirm-offline. The current database is renamed to a timestamped archive in the same verified data directory; credentials are preserved. Start the app to initialize an empty database. These scripts are local operations, not public reset endpoints.

## Deferred deployment work

Actual host selection, TLS/reverse-proxy configuration, physical phone verification, meaningful rate limiting and production authentication/retention controls remain unverified. They are not prerequisites for the loopback fictional demo; do not claim production readiness.

## Optional C adapters (A/C integration, 14 December)

The normal `app.main:app` and `scripts/serve.py` entry points now build C's
adapters from the server process environment. Set both
`MEDIBRIDGE_GEMINI_API_KEY` and `MEDIBRIDGE_GEMINI_MODEL` to enable Gemini draft
extraction; the legacy `GEMINI_API_KEY` is a fallback only. `.env` is not loaded
automatically. Never put keys in `VITE_` variables, QR URLs, logs or Git.
Without full configuration, extraction stays unavailable and manual review works.
The deterministic selector is used by default. No provider call happens at startup.
`gemini_configured` in health means configuration exists, **not** a successful
provider test. `live_provider_verified: false` is intentional; record live-test
evidence separately rather than treating configuration as proof.

`create_app(...)` remains injection-only for tests. Use `create_runtime_app(...)`
when testing the normal runtime configuration. Tests inject fictional outputs;
provider errors and malformed outputs leave the draft revision unchanged and do
not expose upstream exception text. A successful extraction is still unapproved.

Physical-phone camera permission requires testing the intended secure origin.
A laptop's HTTP LAN address is not the phone's localhost exception. No phone,
Tamil review, provider account, or hosted deployment was verified by these tests.

## Judge access on disposable instances

The Render launcher enables the public README sign-in only in ephemeral mode on `medibridge-cpal.onrender.com` (identified by the Render environment hostname), or on another disposable instance explicitly configured with `MEDIBRIDGE_JUDGE_DEMO=1`. Set `MEDIBRIDGE_JUDGE_DEMO=0` to disable it. Persistent installations and the ordinary local launcher do not enable it.

The public pair selects an isolated exercise. Each login issues a random 30-minute reviewer grant and a fresh two-item draft. The public workspace allows approval, labels, help resolution and temporary patient and caregiver invitations. It excludes uploads, draft edits, profile switching, device pairing and provider extraction. The 30-minute limit expires access, while fictional rows may remain until the disposable database is replaced.

## Render web service for a fictional demonstration

No deployment is performed by committing these files. Public launch and any paid resources need explicit approval. Use a single service for the UI and API, with one process and one instance. Leave auto-deploy off during rehearsal.

| Setting | Value |
| --- | --- |
| Repository and branch | MysteryMindz/medibridge, feature/platform-final |
| Runtime | Python 3 |
| Root directory | Leave empty |
| Build command | npm ci && npm run build && python -m pip install -r requirements.txt |
| Start command | python scripts/render_start.py |
| Health check | /api/v1/health |
| NODE_VERSION | 24 |
| PYTHON_VERSION | 3.12.12 |

Configure three separate server environment secrets. Generate a different random secret of 32 to 256 printable ASCII characters without spaces for each. Use a password manager or the dashboard generator if available. Never prefix secrets with VITE_. Do not share values in chat, URLs, recordings or git.

- MEDIBRIDGE_REVIEWER_TOKEN
- MEDIBRIDGE_CAREGIVER_TOKEN
- MEDIBRIDGE_PATIENT_TOKEN

Use the matching value in the relevant role screen. The patient can use a reviewer-issued one-time access QR instead. No credentials are written to disk. Do not run scripts/setup.py on the host. No provider keys are needed for manual review.

Choose exactly one storage mode.

1. Free disposable rehearsal only. Set MEDIBRIDGE_EPHEMERAL_DEMO=1 and leave MEDIBRIDGE_DATA_DIR unset. There is no persistence guarantee. Spin-down, restart or redeploy can remove all plans, labels, audio and reports. Be prepared to repeat approval and enrollment and discard previous labels. Do not use this as the sole judging backup.
2. Persistent rehearsal after spending approval. Attach a persistent disk at /var/data on one paid instance. Set MEDIBRIDGE_DATA_DIR=/var/data/medibridge and omit MEDIBRIDGE_EPHEMERAL_DEMO. Verify the disk is attached in the dashboard. Only files under the mount persist. Back up before changes.

Every restart invalidates in-memory invites and temporary patient grants in both modes. The launcher neither seeds nor clears records. On a new database connect the reviewer, load a fictional example, check dates, save and explicitly approve the plan, enroll packages, then create the patient access QR. Check health, camera and audio on the real phone over HTTPS. Keep the laptop rehearsal available. Never use real records.

See [Render disks](https://render.com/docs/disks), [free service limitations](https://render.com/docs/free), and [environment variables](https://render.com/docs/configure-environment-variables).
