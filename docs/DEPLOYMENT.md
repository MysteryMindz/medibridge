# Local and single-instance deployment

This is a fictional-data demonstration. No hosted deployment has been performed.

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

The server exposes the built frontend and API together. Patient/caregiver UI still needs B; their route slots must not be presented as finished. The API is available for B/C integration independently.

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
