# Developer B continuation — 14 December 2026

Implemented under explicit expanded user scope, from existing A/C contracts.

- New `Patient` and `Caregiver` exports; root integrates routing separately.
- Patient app-owned visible content is icons/shapes/objects and analog clocks,
  without visible words or numerals. Accessible names include exact times.
- Credential and tag inputs are masked, session stays in component memory.
- Active plan displays package shapes, quantities, explicit analog times with
  sun/moon, approved before/after/with-food pictograms, reviewed audio replay, and recorded human-help requests.
- Package/quantity/time teach-back uses server tasks and options. Failed answers
  play the selected approved variant when available, offer fresh retry, and show
  help when exhausted. It does not invent audio or claim Tamil review.
- Approved-change dimensions are highlighted for targeted re-teaching; backend
  active-version rules and fresh tasks remain authoritative.
- Package validation and patient self-report are distinct actions. Only today's
  occurrences in plan timezone are shown, with explicit selection (none default).
  Reports use a stable idempotency key on network retry; no optimistic success.
- Browser BarcodeDetector is opportunistic; permission/unsupported errors leave
  masked manual tag entry available. QR contents are never rendered or navigated.
  Scanning is capped at 30 seconds; permission/play errors stop tracks. Only
  opaque URL-safe tokens of 32–128 characters are accepted. Camera preview is hidden to avoid showing label text in the wordless surface.
- Caregiver view reads actual self-reports, unresolved assessment details and help,
  explicitly avoiding inferred ingestion, missed doses or external notification.

Verification: final TypeScript check and Vite build passed; parent performs
integrated browser validation. No physical
phone, live camera, fluent Tamil audio review, professional validation, or human
usability claim. No fully reviewed audio means incomplete demo language coverage.
No public deployment, release tag, push or merge from this worker.

## Local QR compatibility follow-up (14 December 2026)
- Added pinned jsqr 1.4.0 following the official https://github.com/cozmo/jsQR API. Bundled decoder is used when native BarcodeDetector is absent, cannot construct, rejects or exceeds a one-second detection timeout. No remote decoder/CDN.
- Camera frames decode on a canvas capped at 1024px edge, at most one pass per 350ms interval; a 30-second watchdog stops tracks. Late results are discarded after stop/reset/unmount.
- Added wordless image picker (accessible `Choose package QR image`, hidden input `Package QR image`). PNG/JPEG only, at most 5MiB; dimensions checked from headers before browser decode (8192px edge and 16 million pixels max), checked again after decode. Image load timeout 10 seconds; canvas and object URL cleaned up. Image bytes stay client-side, never uploaded or shown with filenames.
- Starting camera/picker clears old tag, validation permit and report key. Only opaque URL-safe 32–128 character tags are accepted. URLs are never followed; server validation and the separate self-report action remain mandatory. Manual masked fallback remains.
- Verification: TypeScript/Vite production build passed; three Node utility tests passed (`node --experimental-strip-types --test frontend/src/patient/qr.test.mjs`) for token boundaries, PNG/JPEG headers, unsupported/oversized image rejection. Root owns integrated browser/QR tests.
- Limits: physical phones/camera permission UX and performance remain unverified. OS file-picker/permission text is outside app-owned wordless UI. HEIC/WebP/SVG intentionally unsupported; use PNG/JPEG or masked tag entry. Decoder work is bounded by pixel count, not a hard CPU deadline; browser decoding uses native codecs. No audio/clinical verification added.
Landing and visual pass, December 15. Root now opens workspace selection. Reviewer remains at /reviewer. Production build and Chromium role navigation passed at 1360 and 390 pixels. Fictional browser journey passed with QR fixtures and synthetic audio. No physical phone or fluent-listener signoff.

## 15 December — Developer B judging update

Branch `feature/experience-final` from `a13b4da`. Implementation commits `63b0366` and `0d0063f`. Integrate the branch together, including the reviewer print scope fix. Keep A's auth, generated API, database and provider work. No new dependencies.

### Integration for Developer A

- After A's secure one-time onboarding exchange, mount `<Patient patientSession={session} />` with the **already issued** in-memory patient bearer accepted by the existing session endpoint. No URL token parsing, storage, redemption or auth changes were added. Plain `<Patient />` keeps the developer login. A owns expiry, revocation and clearing host state on sign-out. If the new auth flow uses cookies or a different session shape, agree a host adapter before integration. Never use a package tag as a session.
- Keep distinct circle, triangle or square labels per active plan. The current backend rejects duplicate symbols. Check that label and plan shapes agree after approval and re-enrollment. The generic count object represents one unit, not a depiction of the actual medicine. The visual printout covers package, count, exact daily times and supported meal relation. It cannot encode duration or replacements. Use only fictional, same-period plans for this demo. Replace old printouts after any change.
- English opens by default. Supply approved language-specific package, quantity and time variants, including an approved alternate quantity cue, for each demo item in English and Tamil. Confirm the intended error returns explain and the next attempt passes. With no eligible cue the server may return help instead. Keep that decision and the attempt limit. Confirm repeated difficulty is visible in the caregiver view. No external help notification is sent.
- Before judging, run `npm.cmd run build`, the patient utility tests and `tests/e2e/demo_browser.mjs` against a fresh fictional seed. Check real QR entry, reviewed playback, wrong then correct physical labels and camera denial on a phone over HTTPS. The preview is deliberately blurred to obscure packaging text. Use wordless props. Disable browser print headers and footers. Check a physical grayscale copy.

### Evidence

- Windows, local loopback, unchanged backend from the base commit. TypeScript and production build passed. All 12 patient utility tests passed. Chromium software checks used seeded fictional records and synthetic silent clips, without real clinical or language review.
- Browser regression at 390 × 844 passed with appearance comparison enabled. Covered visual retry, alternate task, offline lockout, QR photo and simulated camera frames, rejected tags, separate report with network retry, one caregiver record, reviewer approval gate and visible print content. Checked main text for Unicode letters/numbers and horizontal overflow in tested patient states.
- Separate two-package run at 360, 390 and 1366 px covered distinct quantities and schedules, 06:15 and 18:45 clock rendering, switching away from a validated package, reduced motion and a one-page grayscale print preview with zero extracted text. Reviewer and caregiver screens checked at 360 and 1366 px. A test host supplied an existing fictional patient session and confirmed direct entry and exit. No live QR authentication, external provider test, physical-device test, paper test, screen-reader study or independent comprehension study was performed here.

## 15 December — Patient interaction refinement

- Patient tools now group print, refresh and sign out under the sliders button. Help stays in the header. The next unchecked practice dimension is highlighted after a pass. Scan confirmation appears when a tag and scheduled occurrence are selected. Matched packages still require a separate self-report. Start a new scan with the camera and circular arrow.
- The landing page offers a fictional picture match for presenters. It makes no API requests and produces no assessment evidence. Demonstrate the real patient flow separately with the active plan.
- Production build, 12 patient tests, and expanded local Chromium demo_browser regression passed with synthetic audio, appearance comparison and simulated QR frames. Checks included preview retry, three shape rounds, keyboard focus and Escape, wordless menu and print, tag rejection and report retry. Separate two-item checks covered mobile and desktop and cleared the prior validation when switching items. No change to A's session handoff or outstanding physical-device and human verification.

### Patient palette and interaction update
- Patient screens now use the cream and navy landing palette with warm accents. Shape-labelled pouches are also used in the print view. The landing preview keeps its existing artwork.
- The sliders button opens optional practice cues and manual tag entry. Camera and photo remain on the plan. Help stays in the header.
- Production build, 12 utility tests and the updated Chromium regression passed with fictional fixtures. Verified two-item switching, visual retry, scan rejection, separate report, print and manual entry focus. Two-object replay starts highlights 480 ms apart and reduced motion disables them. Physical testing and language review remain pending.

### Guided practice
First open starts package practice for the selected medicine once per approved version in this browser. An opaque version marker is stored locally, with in-memory fallback. This is a display preference only. A new browser may show the guide again. Use the back arrow to leave, or the single replay button to start the selected packet again. Successful backend checks advance package → quantity → time. No attempts are submitted by the animation. Server limits apply across replays. The optional alternate quantity check is under plan tools after eligible success.
Verified Chromium first open, exit and reload, replay, server-directed retry, progression, completion, second medicine, and existing scan/report regression. Fictional fixtures only.

### 15 December — Patient scanner

- Full-screen camera guide, photo fallback, automatic package check after explicit schedule selection, and a retry button on rejection.
- A matching package still requires any configured appearance check and a separate self-report tap. Scanning alone records no ingestion.
- Tested with fictional QR images and a simulated camera in Chromium. Physical phone focus, permissions and vibration still need device testing.

### Caregiver dashboard

Linked counts show open requests, current unresolved or repeatedly difficult practice checks, and patient self-reports across plans. No caregiver schedule is available to infer pending doses. Closing the view clears the in-memory credential and evidence. Tested with fictional data in Chromium.

### Reviewer workspace

Added section links, next-step guidance, a collapsible reviewer session and dismissible notices. Approval still requires the saved draft and explicit confirmation. Fictional browser checks covered draft save, confirmation and clearing a required field after confirmation.
