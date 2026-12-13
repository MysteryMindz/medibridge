# Developer A integration handoff

Baseline: `009720a` on `feat/a-foundation`. Subsequent commits on that branch add the manual workflow. Pull the latest branch after reviewing the PR; main is not automatically updated without B/C review.

## B can start

- Use the shared frontend; patient route is intentionally an empty integration slot in `frontend/src/app/main.tsx`. Coordinate the route import with A rather than replacing the app shell.
- Use `frontend/src/app/api.ts` and generated `components`/`paths` types. Bodies come from generated schemas; envelope `data` is currently generic and concrete response shapes are documented below.
- APIs available: active patient plan, package validation, report recording and caregiver reports. Patient responses contain numeric values as data: do not render them as numerals.
- Backend audio status is explicitly `unavailable`; no reviewed audio, teach-back or patient UI is claimed complete.
- Reviewer CSS is scoped by the reviewer component but has baseline global element styles; coordinate patient style isolation before integrating B's design system. Tailwind configuration remains pending, not secretly installed.

## C can start

- Implement providers/intelligence in your owned directories. `DraftInput` and `Item` are canonical Pydantic models in backend/app/core/models.py. Nullable fields remain nullable; all drafts require review.
- Do not route model output to approval. A will wire your extraction adapter into a new image-upload entrypoint once its interface and source-evidence behavior are reviewed.
- Current create-draft endpoint accepts manual JSON only, not multipart uploads. Provider integration T08 remains blocked on T07.
- No teach-back persistence or selection endpoint exists yet. Coordinate the task/attempt models with A before B integrates them; the proposed routes in docs/CONTRACTS.md are not all implemented.

## Concrete response shapes

All success responses: `{request_id, data}`. Errors: `{request_id, code, details}`. Caller supplies `Authorization: Bearer <scoped-session-token>`. Session records bind role and patient; frontend role selection grants no authority.

- Draft data: DraftInput plus `id`, `revision`, `approved`.
- Approval data: DraftInput plus `version_id`, `predecessor_id`, `reviewer`, `approved_at`, `timezone`, `content_hash`.
- Patient plan: `version_id`, `timezone`, `items[]` with `item_id`, `symbol`, `quantity`, `times`, `food_instruction`, `occurrences`, `audio_status`, `audio_asset_ids`.
- Enrollment: `binding_id`, opaque `token`, `version_id`, `item_id`. Token returned once; only its hash is stored.
- Validation: `validation_id`, `expires_at` (Unix seconds); permit lasts 120 seconds and is bound to patient/version/item/occurrence.
- Report: `id`, `event_type: PATIENT_REPORTED`, `version_id`, `item_id`, `occurrence_id`, `reported_at`. Include an `Idempotency-Key` header. Same key+payload returns original report, including after a plan changes: this is acknowledgement of an already-recorded historical event, not authorization of a new one. New keys recheck all active state.
- Caregiver: `reports[]`, `comprehension_status: not_implemented`, `unresolved_dimensions: null`. Do not display null as “no problems”.

Occurrence IDs are server-returned approved local date/time slots (Asia/Kolkata). Clients must select from those slots. They are not ingestion timestamps. Current prototype permits retrospective/prospective self-report selection within the approved schedule; it does not advise taking a dose now or enforce a clinical administration window.

Supported initial regimen: tablet/capsule, whole quantity 1–12, explicit HH:MM slots, date range no more than 31 inclusive days, explicit food instruction/not-applicable. Unsupported values fail approval. These limits are prototype scope, not medical dosing guidance.

## Local run

Follow README. `scripts/setup.py` creates ignored local session credentials; read your own `.local/sessions.json` locally and use only the role needed. Never post its contents. Each developer has their own SQLite database and credentials. The fixed browser test credential used during verification belongs only to a temporary loopback test process, not the normal application.

## Verification and limits

- 17 backend tests passed, including missing/unsupported fields, stale revision, immutable approval, role scope, concurrent duplicates, revoke-after-scan, expiry and persistence.
- Frontend typecheck/build passed; API types generated from actual OpenAPI.
- Browser: created fictional draft, explicitly approved, enrolled a package; attempted missing-quantity approval and observed REVIEW_REQUIRED.
- No patient journey, live provider, trained model, real phone, clinical review or deployment claim.
- Test framework emits an httpx deprecation warning; current tests pass. No speculative dependency migration performed.

Next dependencies: B/C review and merge the baseline; B implements patient experience; C supplies extraction/selector/audio. A integrates those modules when their branches are available. No B/C implementation branches were present at the latest fetch; recheck rather than assume they remain absent.
