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
