# A → B/C integration handoff

Updated 14 December 2026. Branch: feat/a-foundation. PR: https://github.com/MysteryMindz/medibridge/pull/1

Foundation commit: 009720a. Manual workflow: 5761557. Expanded reviewer/backend: 8803901. Use the **latest branch tip** for integration, including the approved-audio manifest fix. Main remains unchanged until independent review.

## Start without rebuilding

Fetch origin and create your role branch from origin/feat/a-foundation while PR review is pending, or from main after merge. Keep your existing changes if you already started. Read AGENTS.md and your role handoff. Use README's setup commands.

A's runtime: Python 3.12, Node 24, pinned requirements/package-lock. SQLite is one shared server-side authority. B/C should not create another database or app scaffold. Reviewer styles are isolated under .reviewer except base page defaults. Tailwind is not installed; coordinate dependency changes with A if B needs it.

## B: available APIs and types

Use contracts/openapi.json and frontend/src/generated/api.d.ts; these are generated from backend models. Concrete response schemas now include DraftView, PlanView, PatientPlanView, BindingView, ReportView, TaskView and AttemptView. Every success is {request_id,data}; workflow errors are {request_id,code,details}.

- GET /api/v1/patient/plan: active version, visual item fields, approved local date/time occurrence IDs, audio readiness and explanation_variants (variant_id, dimension, audio_asset_id).
- POST /teachback/tasks: version_id, item_id, dimension package/quantity/time, language ta. Returns a server-issued task ID, shuffled options and layout seed. Repeated requests return the unanswered task.
- POST /teachback/attempts: task_id and exactly the matching action: quantity integer; package choice_id; time choice_ids array selecting **all** approved slots. Return action passed/explain/help and optional reviewed variant_id. Never render numeric data directly as text in patient screens.
- GET /variants/{id}: reviewed metadata for the active version. GET /assets/{audio_asset_id} requires patient authorization; fetch a blob and use its local object URL. Never put session tokens in audio URLs.
- POST /packages/validate: opaque token, version_id, item_id, server-returned occurrence_id. Returns validation_id valid for 120 seconds.
- POST /reports: validation_id, version_id, item_id, occurrence_id, plus Idempotency-Key header. Rechecks active version and unrevoked package atomically. A duplicate event is not created.
- GET /caregiver/summary: self-reports, active-version attempts, unresolved dimensions. not_assessed/null means unknown, not no problems.
- POST /help: active version, optional item and reason. Records help in reviewer/caregiver views; does not send external notifications.
- GET /plans/{active_version}/changes: added/removed/changed item IDs and affected dimensions. No old clinical instructions are exposed in the patient response.

Patient/caregiver route slots are blank in frontend/src/app/main.tsx. B owns their UI. Coordinate imports with A. A has **not** built those screens.

No report is verified ingestion. Occurrence IDs describe approved scheduled slots; this prototype records self-reports without advising an immediate dose or enforcing a clinical administration window. Same-key replay acknowledges a historical existing event, including after replacement; a new report always revalidates.

## C: stable extension points

backend/app/core/ports.py defines asynchronous PrescriptionExtractor.extract(image_bytes,mime_type) → ExtractionResult and StrategySelector.select(SelectionContext) → SelectionDecision. Corresponding JSON schemas are committed under contracts/.

Inject implementations through create_app(extractor=...,selector=...). A's endpoints handle authorization, source loading, timeout, validation, revision races and persistence. Do not mutate approval/version/report authority inside adapters.

- Source upload: reviewer POST /assets with raw PNG/JPEG bytes and matching Content-Type (8 MB input limit, 12 million pixels). Server normalizes to PNG.
- POST /drafts/from-source with source_id creates a draft with unknown fields.
- POST /drafts/{id}/extract with expected_revision invokes C's adapter. Failure leaves manual review available; success remains unapproved.
- Audio: reviewer POST /assets with valid audio/wav (up to 180 seconds). POST /variants binds an audio asset and reviewed script to version/item/dimension/language, with explicit confirmed=true. IDs are immutable; changes need a new ID. No real Tamil asset has been reviewed yet.
- Selector inputs contain bounded attempt history and allowed variant IDs. Invalid/late/disallowed output falls back to a minimal ordered approved-variant policy. Already-used variants are excluded. After two unsuccessful retries, help is recorded. This baseline is not a trained model or a claim of personalized efficacy.

Training, live Gemini/ElevenLabs/Adaption calls and C's richer deterministic strategy remain C-owned.

## Implemented A interfaces

Reviewer forms support source upload/preview, saved drafts, corrections, approval, QR-label generation, association revocation, plan changes and audit/help history. Database-backed tasks, attempts, help and reviewer-approved audio are ready for B/C. Prior-version attempts remain historical and are not counted as current understanding.

## Verification and remaining gates

27 backend tests passed locally; targeted audio-manifest integration also passed. Frontend build/typecheck passed. Browser verified session → structured draft → approval → QR label → revised quantity → quantity-only diff → audit history. Local single-origin release serving and one-command development startup worked. Backup/reset was checked against an isolated fictional database.

Real patient UI, physical phone scanning, meaningful Tamil/audio review, live providers, training and full G1/G2 journey remain unverified. No hosted deployment or clinical validation is claimed. B/C review is required before merging A's consequential changes.
