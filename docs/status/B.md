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
