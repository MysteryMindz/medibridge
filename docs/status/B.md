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
