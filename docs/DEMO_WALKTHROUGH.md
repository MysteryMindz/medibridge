# Three-minute local walkthrough

Use only the fictional software fixture. Keep credentials and QR codes out of recordings. With the environment set up and the frontend built, run these commands in a fresh PowerShell terminal at the repository root. Keep provider keys unset.

~~~powershell
$env:PYTHONPATH = 'backend'
$env:MEDIBRIDGE_DATA_DIR = Join-Path $PWD ('.local/demo-' + (Get-Date -Format yyyyMMddHHmmss))
.venv/Scripts/python.exe tests/e2e/seed_fictional.py $env:MEDIBRIDGE_DATA_DIR
if ($LASTEXITCODE) { throw 'Fixture setup failed' }
Write-Output $env:MEDIBRIDGE_DATA_DIR
.venv/Scripts/python.exe scripts/serve.py --port 8037
~~~

Open http://127.0.0.1:8037/ and open the three role links in separate tabs. Use each lowercase role name as its local fixture credential. This fixture already has a reviewed circle package and a single morning slot for today in India. Its Tamil clips contain silence for testing. Repeat setup with a new directory for another run.

## 0–30 seconds · Reviewer

Click **Connect workspace**. Point out the approved snapshot and package. Keep this version active. Generating another label or approving a replacement can invalidate the fixture tag.

## 30–95 seconds · Patient

1. Enter the fixture credential and tap **→**. Tap **🌐**. English is **◆**, Tamil is **●**. Select Tamil for the silent retry fixture. Tap **✦** to enable practice cues.
2. Tap **💊 ?**, **+** twice, then **✓**. The answer differs from the single dot. Tap **↻ ?**, then **+** once and **✓**. If offered, tap **⇄ ●**, select one object and tap **✓** to check the same idea another way.
3. Tap **◇ ?**, choose the circle and tap **✓**. Tap **◷ ?**, choose the sun clock showing eight and tap **✓**.

## 95–145 seconds · Package check

Select the scheduled clock in the scan area. Tap **▧** and choose **qr-unenrolled.png** from the printed fixture directory. Tap **◇ ✓**. The report button should remain hidden. Repeat with **qr-package.png**, tap **◇ ✓**, then tap **✋ ✓** once. For a camera check use **▣** with the QR displayed on a second device. The image picker alone cannot establish camera readiness.

## 145–180 seconds · Caregiver

Click **Open caregiver view** or **Refresh evidence**. Show the single self-report and the practice history. A tag match establishes enrollment only. Ingestion remains unknown. Tap **☏** on the patient screen and refresh the caregiver view to show a help request. No external alert is sent.

## After the timed run

- In Reviewer, select **Inspect instruction evidence**. Then **Load fictional example**, verify dates, and **Save draft**. Check that approval stays disabled until the saved instructions are explicitly confirmed. Test replacement only in this disposable session. After approval, generate a new package label and refresh Patient. Repeat the checks for the revised plan. **Manual tag fallback** exposes the code for the patient entry field when a scan fails.
- Before release, have fluent listeners check the actual English and Tamil clips against the approved version, including quantity and retry controls. Record approval only after listening. Test playback, camera permission, rejection and acceptance on the real phone over the intended HTTPS origin. Loopback on the phone points to the phone itself.
- Keep training, held-out evaluation and the selector actually serving the demo separate in the presentation. Capture the final run only after sign-off. See [finale runbook](FINALE_RUNBOOK.md) for backup and freeze steps.

## Two-package judge rehearsal with one-time access

Use a separate fresh rehearsal for each day in India. This seed simulates professional approval with fictional fixtures. Patient access and package association are separate QR codes.

~~~powershell
npm.cmd ci
npm.cmd run build
.venv/Scripts/python.exe tests/e2e/seed_multi.py .local/multi-demo
.venv/Scripts/python.exe scripts/rehearse.py backup .local/multi-demo
.venv/Scripts/python.exe scripts/rehearse.py serve .local/multi-demo --port 8038
~~~

1. Open http://127.0.0.1:8038/reviewer and connect using the reviewer key from the new directory's private sessions.json. Keep the file off the projector. The two package tags are already enrolled. Generating replacement labels invalidates those saved images.
2. Under active plan select **Create patient access QR**. On loopback choose **Open patient preview**. For a phone use the approved, reachable HTTPS site and scan with the phone camera. Never photograph the access code for distribution. The patient sees the plan without credentials. A second use fails.
3. Select the circle. Tap the pill practice button, plus once, then check. Select the morning clock. Use the picture button to load qr-square.png and tap the diamond with check. Show that reporting stays unavailable. Load qr-circle.png, validate it, then tap the hand with check for a self-report.
4. Switch to square. Practice with two objects and select the evening clock. Check the matching square tag. Record the second fictional report. Use the caregiver credential at /caregiver to see both reports. Neither report establishes ingestion.
5. The seed has no approved recordings. An incorrect exercise with no reviewed cue records a request for help. For spoken retries, first review recordings and publish appropriate variants against the exact active plan. Keep the scripted retry segment separate until approved. For the scoped circle worksheet only, run python scripts/audio_readiness.py .local/multi-demo/medibridge.db --output .local/multi-demo/audio-pending on the laptop with the private candidate files.

For automated verification, use a separate fresh seed. Copy tests/e2e/multi_browser.mjs into the ignored .local/browser-tools directory with Playwright installed there, set MB_MULTI_DIR to the fresh rehearsal directory, MB_SMOKE_ORIGIN to http://127.0.0.1:8038 and MB_CHROMIUM_EXECUTABLE to the local Chromium executable. Serve the fresh seed and run node .local/browser-tools/multi_browser.mjs. The test consumes two fictional reports.
