# Contract specification v1 — implementation target

Owner A; B/C review. This is a design contract, not a generated OpenAPI schema. T01 must implement schemas and shared fixtures before dependent feature work. Generate frontend types from the backend schema; do not maintain a second hand-written clinical model.

Implementation update (14 December): actual OpenAPI is in contracts/openapi.json with generated frontend types and provider-port schemas. docs/G0_HANDOFF.md documents implemented APIs. Source upload/extraction seam, tasks/attempts, reviewed audio, help, timeline and change routes are now implemented alongside the manual workflow. Real provider adapters and patient UI remain B/C integration work.

## Entities and authority

| Entity | Required information / rules |
|---|---|
| Draft | ID, fictional patient ID, source reference, nullable item fields, extraction evidence, unresolved flags, revision number; editable only by reviewer |
| PlanVersion | ID, patient ID, predecessor ID, revision, approved items, reviewer identity/time, content hash; immutable after approval |
| PlanItem | Stable item ID across revisions, fictional medicine identity, supported oral-solid form, explicit quantity/unit, approved schedule/timezone/duration and applicable food instructions; evidence/clarification for required fields |
| PatientPlanState | Patient ID, active plan-version ID, revoked status; authoritative server record |
| PackageBinding | Random opaque tag token (store hash), patient ID, item ID, plan-version ID, package symbol/illustration, enrollment/revocation details; never medicine text inside QR |
| ExplanationVariant | ID, item/instruction scope, language, strategy dimension, reviewed script, audio hash, visual asset IDs, reviewer/status; only approved variants can render |
| TeachbackAttempt | ID, plan-version/item/dimension, server-issued task ID, submitted action, correctness computed server-side, attempt index, variant ID, policy version, timestamp |
| Report | ID, patient ID, version/item, server-defined occurrence ID, event type PATIENT_REPORTED, timestamp, idempotency key; never VERIFIED_INGESTION |
| AuditEvent | Server event ID, actor/scope, event type, version/item, reference IDs and time; no secret/raw prescription contents in logs |

Approved schedule must resolve meaningful intended timing; a sun icon cannot substitute for unknown instructions. Ambiguous exact intervals require professional clarification or exclusion. Missing-field handling distinguishes not-applicable from unknown. No numeric defaults.

## State machines

Draft → REVIEW_REQUIRED → APPROVED only by explicit reviewer action with no unresolved required field. Any edit during approval requires revision recheck. Approval does not bypass package enrollment or audio review.

Plan publication transaction: validate expected current version, insert immutable new version, switch active pointer, invalidate old confirmation permits/associations, reset checks for changed dimensions, emit event. Reject concurrent conflicting publication. Preserve historical records. Unchanged packages require explicit reviewer re-enrollment to the new version; do not silently carry an old token forward.

Attempt: issued → answered → evaluated → approved alternative / next fresh task / help. Maximum two retries after initial failure. HELP is a real route to the caregiver/reviewer help view, not a decorative icon. Do not prevent a patient seeing their approved plan because they could not finish a quiz; quiz failure is not an instruction to skip medicine. Unresolved comprehension changes report/help UI, never the treatment schedule.

## API boundary (target /api/v1)

All responses include request_id; structured errors use code and optional reviewer details. Patient UI maps error codes to reviewed visual/audio states, never displays server error text.

| Method / route | Scope | Input → result |
|---|---|---|
| POST /drafts | reviewer | fictional image/manual fields → draft ID; extraction is advisory |
| GET/PATCH /drafts/{id} | reviewer | expected revision + corrections → revision or conflict |
| POST /drafts/{id}/approve | reviewer | expected revision/current version, explicit approval → immutable version or blocked fields |
| GET /patient/plan | patient | scoped session → active visual/audio plan + version |
| POST /packages/enroll | reviewer | active version/item/package asset → opaque tag binding |
| POST /packages/{id}/revoke | reviewer | reason → revoked binding |
| POST /teachback/tasks | patient | active version/item/dimension → task ID + visual choices; no correct answer in public payload |
| POST /teachback/attempts | patient | task ID + action → evaluated dimension, approved variant ID / fresh task / help |
| POST /packages/validate | patient | token, expected version/item/occurrence → short-lived validation ID or rejection code |
| POST /reports | patient | validation ID, expected version/item/occurrence, Idempotency-Key → report or rejection |
| GET /caregiver/summary | caregiver | session scope → reports/unresolved dimensions, never inferred missed doses |
| GET /reviewer/timeline | reviewer | patient scope → recorded event timeline |
| GET /plans/{id}/changes | reviewer/patient scoped | active replacement → approved visual/audio delta; reviewer receives textual diff |

Reject wrong-patient reads as well as writes. Patient sessions cannot enumerate draft/reviewer data. Uploads have bounded size, MIME/file validation and safe filenames. Prescription contents are data, never instructions to providers/tools.

### Report correctness

Within one DB transaction recheck session scope, current version, unrevoked binding, expected item/occurrence and validation expiry. A prior successful scan is insufficient. Server generates occurrence IDs from the approved schedule; client cannot invent one. Unique constraint on patient/version/item/occurrence prevents duplicate dose reports even with different request keys. Idempotency-key replay returns the original response; the same key with different payload yields conflict. Version switch/report race must serialize deterministically.

No offline writes or optimistic green success. Network failure offers retry/help without claiming recording. Tests use controlled time; dates stored in UTC and interpreted using the plan's approved timezone (initially Asia/Kolkata).

### Provider interfaces

- PrescriptionExtractor(image) → DraftFields with nullable values/evidence/warnings; timeout/error → manual review.
- SpeechProvider(reviewed_script, language, voice) → candidate asset; asset review required before publishing.
- StrategySelector(dimension, bounded attempt history, allowed_variant_ids) → one allowed ID or HELP, plus provenance enum rules/base/tuned. No free-form clinical output.
- PackageMatcher(token, expected_context) is deterministic backend logic, not an LLM.

Selection must reject an ID from another item/language/version, malformed data, excess fields and unavailable assets. Rules choose a different approved variant after a repeated error; if none exists or retries exhaust, HELP. Log only the observed error and policy decision, not a diagnosis of literacy/cognition.

### Versioning and failure contract

Initial error codes: REVIEW_REQUIRED, UNSUPPORTED_REGIMEN, VERSION_CONFLICT, PLAN_REVOKED, WRONG_PACKAGE, UNKNOWN_TAG, TAG_REVOKED, VALIDATION_EXPIRED, HELP_REQUIRED, PROVIDER_UNAVAILABLE, AUTH_REQUIRED, FORBIDDEN, IDEMPOTENCY_CONFLICT.

T01 fixtures must cover complete draft, unresolved quantity, valid plan, wrong tag, stale version, invalid selector and unavailable audio. Schema changes require A + affected owner review, fixtures and migration together. Additive changes preferred; no breaking changes immediately before demo.

Laptop additive contract update: TaskView and AttemptView expose interaction_mode (construct or select_objects, default construct). Selection format does not alter the approved quantity or attempt budget. GET /reviewer/plans/{version_id}/evidence is reviewer-only, active-version scoped and read-only; returns existing source/review/variant/attempt records. No new authority is granted to clients.

TaskView and AttemptView add nullable recall_delay_seconds. The server measures this at issuance. Pending tasks keep their original mode. Existing three-attempt budget still applies. Use challenge_available for delayed practice availability.

## Patient handoff, December 15

POST /api/v1/reviewer/invites requires reviewer authorization and the active version_id. The data envelope returns token and expires_at. Only the latest unused invitation for the patient remains valid, for three minutes. Render the same-origin /patient#invite=TOKEN in a private QR. Clear the fragment immediately and POST the token in the JSON body to /api/v1/patient/redeem. The returned credential authorizes the patient role for 30 minutes on that version only. Keep it in memory. For temporary access (default), reissue after expiration, reload or plan replacement. Never use an access QR as a package label. Grants are process-local digests and require one server process. Restart clears these short grants. Use HTTPS outside loopback.

With patient agreement the reviewer can issue with personal=true on HTTPS. Redemption also sets a seven-day Secure HttpOnly SameSite=Strict host cookie. POST /api/v1/patient/resume with X-MB-Return set to 1 issues a fresh in-memory credential for the active version only. SQLite stores a device digest. Loss of the database or browser cookie requires pairing again. Anyone with the same browser profile can return. POST /api/v1/reviewer/revoke-devices cancels all current invitations, short grants and pairings for that reviewer�s patient. Already displayed information can remain visible until refresh. Revocation does not change static demo credentials.

### Optional caregiver QR
POST /reviewer/caregiver-invites requires a reviewer, active version_id and consent_confirmed=true. The newest invitation replaces pending ones and expires in three minutes. Use /caregiver#invite=TOKEN and clear the fragment before explicit acceptance. POST /caregiver/redeem with token returns a 30-minute read-only bearer credential held in memory for that version. POST /reviewer/revoke-caregivers invalidates pending and accepted invitations for that patient. Existing views clear on the next failed refresh. Restart clears grants. Static demo credentials are separate.

### Fictional reviewer profiles
GET /reviewer/profiles lists the configured patient and additional fictional profiles assigned to this reviewer actor and home patient. POST /reviewer/profiles creates an empty profile with a server-generated ID, up to ten including the original. POST /reviewer/select-profile accepts patient_id and returns a new 30-minute reviewer credential scoped to that profile. Other tabs keep their previous scope. Closing the workspace discards the tab credential. Original demo credentials remain valid. This does not implement individual staff accounts.

### Individual pharmacist sign-in
Run python scripts/add_pharmacist.py interactively from the repository root using the same MEDIBRIDGE_DATA_DIR as the demo server (default .local). Use a fictional email and unique password of 12–256 characters. This creates an empty private fictional workspace in medibridge.db. The database stores a salted scrypt verifier. No public signup, recovery email or real patient data. Reprovision after database loss.

POST /reviewer/login with email and password returns a tab-only reviewer bearer credential for 30 minutes. Limit attempts to five per email and twenty overall per minute in this single-process rehearsal. Profile selection rotates that credential without extending expiry. POST /reviewer/logout invalidates the current staff session. Closing the tab clears local access only. A failed network logout leaves the server session valid until expiry. Existing rehearsal credentials remain separately usable. Use HTTPS outside loopback.

### Patient disconnect and extraction recovery
POST /patient/disconnect requires the same X-MB-Return header and same-origin checks as resume. It deletes only the pairing identified by this browser cookie and ends sessions for that pairing. An optional bearer token also ends that temporary invite session. Offline sign-out clears the view and records a non-secret pending flag where local storage is available. The next entry attempts disconnect before automatic return. If offline, use reviewer revocation for a lost device. Static rehearsal credentials are unaffected.

Extraction failures preserve the draft and use the existing 503 envelope. The reviewer may see a fixed explanation for a provider rate limit, upstream error, invalid output, network issue or rejected request. Gemini retries transient transport errors and HTTP 408, 429, 500, 502, 503 and 504 once, then tries gemini-3.1-flash-lite once if distinct. The total budget is 100 seconds. Unsupported or long Retry-After values stop retries. The live rehearsal keeps its single-request limit.

### Opt-in foreground reminders
The bell in the patient header enables visual alerts and a short chime while this page stays open, visible, online and authorized. The device checks its local clock in the plan time zone every 15 seconds. During a scheduled minute, GET /patient/reminder?version_id=... confirms the active version and server clock, returning a minute slot only if at least one matching occurrence lacks a self-report. Otherwise the slot is null. A single generic cue covers simultaneous items. Tap to dismiss, then tap again to disable. No missed-dose inference, automatic report, background delivery or lock-screen guarantee. Reloading resets this preference.
