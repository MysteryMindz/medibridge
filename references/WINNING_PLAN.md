# MediBridge — Winning Plan

Editable working draft v0.2 · Unscripted ’26 · Track 02 · 11 December 2026

**Recommendation:** retain MediBridge, but pitch it as a verified medication-understanding workflow. Its strongest demonstration is a patient receiving a wordless plan, correcting a misunderstanding and rejecting the wrong enrolled package. OCR, translation, reminders and dashboards are supporting features.

**Status:** strategy and static design only. No application, model, dataset, user study or clinical validation has been completed. All implementation details and acceptance thresholds below are proposals. Presentation production was deferred at the user's request.

## 1. Constraints and evidence status

| Item | Status and implication |
|---|---|
| Official track | Attached track brief, page 4: convert a prescription into a plan using pictures, colours, sounds and regional voice. The final patient plan must contain no text. |
| Finale | Attached brief: 15 December 2026, VIT Chennai, offline, eight hours, four or five members. |
| Round 1 | Official template's speaker notes explicitly say no code, demo or trained model is needed. Preserve slide order; duplicate the optional Extra slide for additional topics. |
| Submission deadline | User-supplied: 11 December 2026, 11:59 PM IST. The Unstop page did not expose readable event details during research; independently confirm the portal deadline and upload requirements. |
| Judging | User-supplied: problem understanding, innovation, feasibility, impact and AI/technology. No verified criterion weights. |
| Sponsors | Attached brief recommends Adaption training and lists Adaption, Gemini API and ElevenLabs special mentions. It advertises $1,250 Adaption credits per participant; actual account entitlement and usable quota remain unverified. |
| Prebuilding | Unconfirmed. Do not create application code, training datasets or trained models until the organizers clarify what is permitted. |
| Actual results | None for MediBridge. Literature and vendor features are external evidence, not MediBridge results. |

The attached master plan and v0.1 deck are useful drafts, not binding design decisions. No original source file was overwritten.

## 2. Critical assessment

### Keep

- Mandatory professional review before publication, including review of apparently complete extraction.
- Null values and source evidence for uncertain prescription fields.
- Wordless patient screens with checked regional audio.
- Show-me exercises and a different explanation after an incorrect response.
- Pharmacy-enrolled package tags, with explicit limits on what a match proves.
- Versioned plans, invalid-tag rejection and honest reporting of self-reported events.

### Change

1. **Stop presenting the combination as inherently novel.** Accessible labels, pictograms, prescription scanning and caregiver reminders already exist. Differentiate through an integrated, demonstrable workflow and measured failure handling.
2. **Reduce the custom model's scope.** Train one bounded communication-strategy selector first. Deterministic rules and professional review own clinical release. Ambiguity classification is an optional advisory experiment, not a second required training task.
3. **Correct the training proposal.** The old 600 total / 420 training rows do not meet Adaption's current documented minimum of 1,000 effective rows for instruction training. Use the revised data plan in section 8.
4. **Reduce infrastructure.** Default to React/TypeScript plus FastAPI and SQLite for a single-instance demonstration. Use Supabase only if the team already knows it and a multi-device hosted demo requires it. Do not build a full identity or notification system in eight hours.
5. **Narrow the clinical scenario.** Demonstrate fixed schedules for mock oral solid medicines. Exclude variable doses, as-needed instructions, tapering, injections, liquids and high-risk regimens.
6. **Make caregiver tracking a small read-only summary.** It supports the patient workflow; it should not consume the build.
7. **Replace vague accuracy claims with defined denominators.** Report field match, false acceptance, first-attempt comprehension, recovery after explanation and package-association results separately.

### Competitive verdict

The proposal is credible for shortlisting if the deck makes its safety boundaries and user interaction concrete. Winning cannot be predicted from the concept alone. The deciding advantage is likely to be a reliable live demonstration with inspectable evidence, not three sponsor logos or a large feature list. A professionally reviewed Tamil interaction library and locally tested pictograms could become a defensible asset over time; neither exists yet.

## 3. Competitors, prior art and research

This is a selective landscape review, not an exhaustive novelty or patent search. Product pages describe advertised functionality. Hackathon entries are self-reported prototypes. Features absent from these pages are **unverified**, not proven absent from the products.

| Reference | Verified public description | Implication for MediBridge |
|---|---|---|
| [ScripTalk / ScriptAbility](https://www.envisionamerica.com/scriptability-solutions) | Pharmacists program electronic labels that a reader or mobile app speaks aloud. The suite includes accessible and dual-language labels. | Talking labels and pharmacy enrollment already exist. QR instead of RFID is not a strong novelty claim. |
| [Medisafe caregiver guide](https://help-center.medisafe.com/en/articles/11793638-caregiver-guide-how-to-use-medisafe-to-manage-a-family-member-s-medications) | Medfriends can view medication/adherence information and receive missed-dose notifications. | A caregiver dashboard is expected functionality, not the central differentiator. |
| [FIP guidance, PictoRx](https://www.fip.org/file/1365) | Describes software for illustrated patient instructions, calendars and storyboards. | Illustrated schedules have substantial prior art. Check asset licenses before reuse. |
| [PicPill, Devpost](https://devpost.com/software/picpill) | Describes scanning prescriptions, parsing medication instructions, translation and pictograms. | Scan-to-pictogram alone is already a public hackathon concept. |
| [MediAssist, Devpost](https://devpost.com/software/mediassist-smart-prescription-assistant) | Describes prescription OCR and accessible instructions, with local-language voice/pictograms in its project framing. | Generic prescription assistance will be easy for competing teams to reproduce. |
| [GoldLabel, Devpost](https://devpost.com/software/goldlabel) | Describes photographing labels, simplifying and translating information, pictograms and printed labels with explanation. | Physical labeling plus accessible communication also has prior art. |
| [Duke-NUS pictogram project](https://www.duke-nus.edu.sg/newshub/media-releases/pictograms-to-clarify-medication-instructions) | Introduced 35 medication pictograms and described work with pharmacies and healthcare institutions. | Icons need deliberate design and contextual testing. |

### Evidence that informs the design

- **Teach-back:** [AHRQ Tool 5](https://www.ahrq.gov/health-literacy/improve/precautions/tool5.html) recommends checking understanding, using show-me demonstrations and explaining differently when misunderstanding appears. MediBridge's selection tasks are an adaptation of these principles, not a validated replacement for professional teach-back.
- **Pictograms can help in specific settings:** a [randomized study involving 225 low-literacy cataract patients in India](https://pubmed.ncbi.nlm.nih.gov/21784215/) compared verbal instruction with pictogram education and take-home pictograms. It supports investigating visual support, but does not establish effectiveness for MediBridge, Tamil smartphone use or oral medicines.
- **Pictograms can also be misunderstood:** [research on low-literacy comprehension and false confidence](https://pubmed.ncbi.nlm.nih.gov/28043712/) supports explaining and checking pictogram meaning instead of assuming universality.
- **Package confusion is a recognized risk:** [WHO guidance on look-alike, sound-alike medicines](https://www.who.int/publications/i/item/9789240058897) supports attention to medication identification. A package tag is only one limited control within a broader medication-safety process.

Do not use a global medication-error cost, prevalence estimate or adherence-improvement percentage unless the exact source, population and measure are checked. No such number is necessary for this pitch.

## 4. Refined product and target users

**One-line pitch:** MediBridge helps adults who cannot read use a professionally verified medication plan through pictures and Tamil audio, demonstrate understanding, and check the intended enrolled package before recording a dose report.

**Initial user:** a Tamil-speaking adult with limited reading ability, usable vision/hearing and access to an ordinary smartphone, receiving a simple outpatient regimen. Low literacy does not imply cognitive impairment. Do not present all older adults as unable to read.

**Supporting users:** the dispensing pharmacist or other authorized professional who verifies instructions and enrolls packages; a patient-authorized caregiver who sees unresolved issues and reported events.

**Job to be done:** “When I am at home with several packages, help me understand which one the verified plan refers to, how much it shows and when, without reading.”

**Demo scope:** two fictional medicines, distinct package symbols, a small fixed schedule, Tamil with English reviewer support. No real patient data, real treatment changes or medication consumption.

**Potential deployment partner:** a community pharmacy or outpatient clinic. Willingness to adopt, reviewer time, recurring costs and willingness to pay are hypotheses. After the event, interview pharmacists about enrollment time and patients about usability before proposing a commercial model.

## 5. Differentiators that can be demonstrated

### A. Traceable publication gate

Every patient-facing instruction comes from an approved version. The reviewer sees the original image beside extracted fields, records corrections and explicitly approves the plan. Missing or contradictory information cannot be cleared by an AI confidence score. A professional must obtain authoritative clarification when needed; the application cannot manufacture it.

### B. Error-specific comprehension recovery

Check package, quantity and timing separately. If a patient chooses the wrong quantity, replay an approved quantity explanation rather than repeating the whole schedule. Change option placement on retry to reduce position memorization. Record unresolved dimensions and ask for human support after two unsuccessful retries. A correct tap is limited evidence of task understanding, not proof of independent medication competence.

### C. Version-bound physical package association

A pharmacist associates a random tag with a specific approved plan item. Wrong, unknown, revoked and old-version tags block the application's confirmation action. A copied or misplaced valid sticker can still pass: the design does not authenticate the medicine, establish chemical contents or prove ingestion. Make this limitation explicit in the pitch.

**Long-term defensibility hypothesis:** a permissioned, professionally reviewed library of language variants and target-user comprehension failures, combined with pharmacy workflow integration. The hackathon model and synthetic data alone are not a moat.

## 6. Feature specification and journeys

| Priority | Feature | Required behavior / acceptance |
|---|---|---|
| P0 | Prescription draft | Upload fictional image; extract nullable fields and evidence snippets; malformed or failed extraction opens manual review, never an active plan. |
| P0 | Review gate | Required fields, supported-regimen checks and unresolved flags prevent publication. All plans require explicit reviewer approval. |
| P0 | Package enrollment | Bind opaque token and distinct shape to an approved item/version. Reviewer confirms the association. |
| P0 | Wordless plan | No visible words or numerals in the patient application view, including errors, loading and success states. Time, package and quantity have audio support. |
| P0 | Show-me and retry | Package, quantity and timing choices; approved alternative explanation; bounded retries; human-help route. |
| P0 | Scan and confirmation | Server checks current plan, expected item and tag status. Recheck at confirmation. Duplicate requests cannot create duplicate events. |
| P0 | Minimal caregiver view | Show patient-reported events and unresolved comprehension issues; never label reports as verified ingestion. |
| P0 | Evidence and fallback | Test log, failure cases, cached approved audio and transparent fixture fallback. |
| P1 | Adaption selector | Run a bounded training/evaluation experiment if access and time permit; invalid output falls back to fixed rules. Training plan is required for Round 1, completed training is not. |
| P1 | Revision management | Reviewer UI for replacing/revoking plans. Core invalidation logic belongs in P0 even if revision UI is minimal. |
| P1 | Offline reference | Cached approved plan/audio with explicit freshness limits; do not confirm against an unverifiable active version. |
| P1 | Notifications | Only after the main workflow works and caregiver consent is represented. |
| P2 | Expansion | Additional languages, pharmacy integration, target-population usability studies and broader regimens after clinical review. |

### Pharmacist journey

Upload → inspect image and extraction → resolve flags using authoritative information → approve clinical fields → attach and enroll tags → check the patient-facing representation and audio → publish → guide first use. In a student demo, label the reviewer as simulated and use prewritten fictional ground truth.

### Patient journey

Assisted onboarding establishes language and explains icons. Patient taps a time-of-day scene, listens to the approved instruction, selects package/quantity/time in short show-me tasks, receives supportive retry guidance if needed, scans the intended package and records a report. Help is always reachable without completing a quiz. The app must not advise skipping or changing prescribed treatment because an interaction failed.

### Caregiver journey

With patient authorization, open the current-plan summary, inspect unresolved issues and unconfirmed events, and offer help. An unconfirmed event means no report was recorded; it does not prove a missed dose. The caregiver cannot silently edit clinical instructions.

## 7. Wordless design specification

- Use large package silhouettes or carefully prepared text-free illustrations paired with distinct shapes. Do not rely on pill colour or package appearance alone.
- Pair colour with shape and audio. Test in grayscale. Avoid red/green-only success and failure signals.
- Use a sun or moon with contextual scene cues, introduced during onboarding. A sun symbol is not an exact dosing time; the professional must approve how the schedule maps to the patient's routine.
- Show quantities as individual tablet objects for the limited supported range. Do not infer quantities from strength. Exclude fractions and complex units in the prototype.
- Keep a speaker/replay control and human-help control in fixed locations. Provide spoken onboarding instead of written language names or flags.
- Target at least 48 × 48 CSS-pixel touch areas, strong contrast and a 360-pixel-wide mobile layout. These are design targets, not completed accessibility checks.
- Use short, neutral, non-shaming audio. A proposed meaning is “Let me explain that another way.” A fluent speaker and professional must approve the final Tamil wording.
- Accessible names for assistive technologies may exist without visible text. Browser permissions and operating-system chrome may still contain text; document this limitation and support assisted setup.
- Do not embed branded package photos containing text inside the wordless mockups. Retain legal labels on real physical packages; the application must not suggest removing them.
- No raw API errors, text toasts, written dates, numeric counters, medication names or numeral-based clocks inside the patient view. Reviewer and caregiver views may use text.

**Three static scenes for the later deck:**

1. Reviewer sees a missing frequency field and a disabled Publish control. Caption outside the mockup explains that professional clarification is required.
2. Wordless phone shows package options, a quantity choice, speaker and replay controls. Wrong choice leads to an alternative explanation and a fresh choice arrangement.
3. Wordless phone shows the expected triangular package beside a scanned circular package, a clear mismatch symbol and help control. Confirmation remains unavailable. Caption explains the association-only guarantee.

## 8. AI, datasets and sponsor integration

### Gemini: extraction assistant

Use a currently available image-capable Gemini model that supports structured output, confirmed in the team's account at build time. Return medication name, strength, dose amount/unit, route, frequency, timing, duration, food instructions, evidence and unresolved flags. Preserve the distinction between “not stated” and “explicitly no restriction.” Never infer a missing duration or substitute a medication.

[Google's structured-output documentation](https://ai.google.dev/gemini-api/docs/structured-output) supports schema-constrained responses. Valid JSON does not establish correct clinical content. Low-quality handwriting remains a major risk, so the source image and mandatory review stay in the workflow. Start with legible fictional prescriptions; blurred or ambiguous examples demonstrate refusal.

**Fallback:** manual entry into the same review flow. A prerecorded extraction result may support a backup demo only if clearly labeled as a fixture rather than a live API response.

### Adaption: bounded strategy selection

**Primary task:** select one approved explanation strategy from `show_package`, `show_quantity`, `show_time`, `repeat_audio`, `seek_help`. Input contains the error dimension, attempt history, language and available approved variant identifiers. Output contains only an allowlisted strategy and variant identifier. It cannot write a dose, alter a schedule or approve a plan.

**Why experiment:** a trained selector might handle combinations of errors more consistently than a prompted base model. A deterministic selector is a serious baseline and may perform just as well. If it does, report that result and retain the simpler runtime.

**Revised proposed dataset:** 1,800 synthetic labeled cases: 1,200 training, 300 development, 300 locked test. Allocate scenario families before paraphrasing; keep every related variant in one partition. The 1,200 training allocation gives headroom above the currently documented 1,000-effective-row floor, but confirm actual processed counts and platform split behavior before launch. Do not upload the independent locked test set to adaptation or training.

**Labels and quality:** define a short labeling rubric; include single errors, mixed errors, repeated failures, missing approved variants and unsupported inputs. Author representative seed scenarios, generate variations only within training families, remove duplicates and inspect stratified samples from every label. Two teammates independently review a subset and reconcile disagreements. If no professionally reviewed examples are available, disclose that labels are team-authored simulation judgments.

**Training proposal:** small supported text model such as `meta-llama/Llama-3.2-3B-Instruct`, instruction fine-tuning with LoRA if available. Use platform-recommended hyperparameters initially, cap the experiment at one run and inspect the returned configuration. Do not promise a runtime, cost, rank or epoch count before seeing the account and run estimate. [Adaption's model reference](https://docs.adaptionlabs.ai/autoscientist/supported-models/) is a planning source; its runtime model list is authoritative. [AutoScientist overview](https://docs.adaptionlabs.ai/autoscientist/overview/) describes the training workflow.

**Evaluation:** compare deterministic policy, untuned base model and tuned model on exactly the same held-out cases. Report macro F1, per-label precision/recall, invalid-output rate and seek-help recall, plus latency. Proposed targets: macro F1 ≥0.85 and seek-help recall ≥0.95. On 300 test cases, report raw counts and label support, not just rounded percentages. These are selection targets, not medical-safety guarantees. Evaluate against the baseline before claiming a benefit.

**Optional ambiguity experiment:** only after the strategy task works. Rules identify missing required fields and unsupported regimens; an AI classifier can add review flags but cannot remove them or bypass approval. Keep its metrics separate from rule-based release checks.

**Deadline rule:** if a training run is not viable by hour 1, stop making it a runtime dependency. If training or serving is unfinished by hour 4, finish the deterministic workflow and show the true experiment status. No simulated training success.

### Dataset choices

| Candidate | Decision |
|---|---|
| Fictional prescriptions and interaction scenarios | Best demo fit. Ground truth is explicit, privacy risk is low, and edge cases are controllable. Synthetic-only performance will not establish real-world accuracy. |
| Generic handwriting datasets | Potential later OCR stress tests, but poor matches for medication semantics and the Tamil patient interaction. Do not spend the build adapting them. |
| MIMIC / clinical records | Not needed. [PhysioNet access guidance](https://physionet.org/about/faqs/) describes credentialing and use restrictions for protected datasets. They are not a ready source of this project's comprehension labels. |
| Public pictogram libraries | Useful references, not automatically licensed assets or training labels. Verify reuse terms and cultural comprehension. |
| Target-user interaction data | Most relevant future evidence. Requires consent, privacy controls and appropriate study design; unavailable today. |

### ElevenLabs: approved speech

Use a Tamil-capable model such as Eleven v3 after verifying account access. [ElevenLabs' model documentation](https://elevenlabs.io/docs/overview/models) lists Tamil support. Synthesize only approved phrases and approved plan-specific scripts. Cache by plan version, language and script hash. A fluent speaker checks pronunciation, quantity and timing meaning; do not assume natural-sounding audio is correct. Fallback is a reviewed human recording. Do not clone a clinician's voice or generate new medical advice.

**Sponsor evidence in the finale:** show a genuine Gemini response, actual Adaption run/evaluation artifacts if completed, and checked ElevenLabs audio. Clearly separate planned integration, connected service and measured result.

## 9. Architecture and data contracts

```mermaid
flowchart TD
  R[Reviewer interface] --> API[FastAPI]
  API --> G[Gemini extraction]
  G --> D[Draft with source evidence]
  D --> V[Rules and professional review]
  V --> P[Immutable approved plan version]
  P --> DB[(SQLite demo database)]
  P --> A[Approved audio and visual renderer]
  A --> U[Wordless patient interface]
  U --> T[Show-me interaction]
  T --> S[Allowlisted strategy selector]
  S --> A
  U --> Q[Server-side package association check]
  DB --> Q
  Q --> E[Idempotent patient-reported event]
  E --> DB
  DB --> C[Authorized caregiver summary]
```

Use one backend and one frontend, with server-side provider keys. Serve from one origin where practical. SQLite is suitable for a local single-instance demonstration, not a promise of production scalability. If using Supabase, enforce access policies and keep privileged keys server-side. No live multi-user deployment until authorization and data isolation are tested.

### Minimal database design

| Entity | Important fields and constraints |
|---|---|
| `prescription_drafts` | ID, patient alias, image reference, extracted JSON, evidence, unresolved flags, revision, created time. |
| `plan_versions` | Plan ID + version unique, draft revision, clinical JSON, approval identity/time, status, language, script hash. Approved content is immutable. |
| `plan_items` | Item ID, plan/version, approved dose and schedule fields, visual symbol. Keep strength separate from dose quantity. |
| `package_bindings` | Token hash unique, plan/version/item, symbol, active flag, enrollment actor/time. QR contains no health information. |
| `audio_assets` | Plan/version, language, script hash, approved variant, asset path, review status. |
| `teachback_attempts` | Session, plan/version/item, dimension, chosen option, correctness, strategy, timestamp. |
| `dose_events` | Event ID, plan/version/item, scheduled occurrence, report status/time, association result, idempotency key unique. |
| `caregiver_grants` | Patient alias, caregiver identity, scope, consent time, revoked time. A local demo can seed fictional grants. |
| `audit_events` | Actor, action, version, timestamp and reason. Avoid storing unnecessary raw health text in logs. |

### State and consistency rules

`DRAFT → NEEDS_REVIEW → APPROVED → PUBLISHED → SUPERSEDED / REVOKED`

- Publishing requires resolved blocking flags, supported fields, reviewed representation/audio and enrolled package associations.
- A clinical edit creates a new version and invalidates approval. Never mutate a published dose in place.
- The server, not the browser, determines the active version and expected package.
- Recheck active version when recording confirmation, not only at scan time. An approval, revocation or confirmation operation must be atomic where needed.
- Unknown, mismatched, inactive, old-version or wrong-patient tags cannot confirm an event.
- A duplicate event key returns the original result. A successful scan by itself never records ingestion.
- Model output is data, never an executable action. Reject identifiers outside the approved variant set.

## 10. Privacy, safety and failures

Use fictional data throughout the event. Do not upload real prescriptions to sponsor services. Keep secrets in server environment variables, exclude them from the repository and avoid logging image contents or tokens. Restrict caregiver access, use opaque tokens, expire shared sessions and provide a reset/delete operation for demo data. Decide retention periods and provider terms before any real deployment. This plan makes no regulatory-compliance claim.

| Failure | Required behavior |
|---|---|
| Missing or conflicting clinical instruction | Block publication and request authoritative clarification. No inferred value. |
| Extraction timeout / malformed output | Preserve draft state and allow manual review. |
| Reviewer approves incorrect source interpretation | Residual risk. Display original evidence and explicit per-field review; professional oversight remains necessary. |
| Unchecked or missing audio | Do not publish an unsupported patient instruction; use a reviewed recording if available. |
| Wrong / unknown / revoked tag | Block the application's confirmation, provide spoken help, preserve event as unconfirmed. |
| Matching sticker on wrong package | Not detectable by tag association alone. Enrollment quality and physical label integrity remain dependencies. |
| Repeated comprehension failure | Offer human support, record unresolved dimension, avoid shame or unsupported treatment advice. |
| Network loss | P0 fails closed for version-dependent confirmation. Cached material cannot establish current validity. |
| Two rapid confirmations | Idempotency prevents duplicate recording. |
| Superseded plan while screen is open | Reject old confirmation and require the updated approved plan. |
| Unconfirmed dose | Record “no report”; do not infer non-adherence or recommend a catch-up dose. |

The prototype does not diagnose, prescribe, check all interactions, replace counseling, verify chemical contents, detect counterfeit medicine or establish that a patient swallowed a dose.

## 11. Eight-hour build plan

Assumption: five teammates with basic familiarity with the selected stack. For four members, combine D's experiment with E's evaluation responsibilities and remove notification/offline stretch work.

| Owner | Responsibility | Concrete handoff |
|---|---|---|
| A — integration lead | API contracts, plan state, database, integration | Working approve/publish/confirm endpoints and version invariants. |
| B — patient experience | Wordless views, show-me tasks, camera scan | Mobile flow with retry and help states. |
| C — reviewer / extraction | Gemini adapter, evidence view, review rules, enrollment | Draft-to-approved flow and wrong-tag fixtures. |
| D — AI / audio | Approved script variants, Adaption experiment, baseline evaluation | Actual run status, comparable metrics, checked audio assets. |
| E — QA / delivery | Test fixtures, minimal caregiver summary, deployment, pitch evidence | Test log, local fallback and rehearsed demo. |

| Time | Shared milestone and decision |
|---|---|
| 0:00–0:30 | Confirm rules and access; freeze two-medicine scope, schema, state transitions and ownership. Define test cases before implementation. |
| 0:30–1:00 | Establish one manual approved-plan path. D assesses training viability and starts only an affordable, permitted run. |
| 1:00–3:00 | Independent patient/reviewer/backend work against fixed contracts. Add extraction and approved audio. No dashboard expansion. |
| 3:00–4:00 | Integrate scan, show-me and event recording. Check wrong-package and missing-frequency cases. Freeze custom-model dependency at hour 4. |
| 4:00–5:00 | Complete one end-to-end journey, including caregiver summary. If behind, cut all P1 work. |
| 5:00–6:15 | Run safety and accessibility cases, check mobile/browser permissions, fix integration failures. |
| 6:15–7:00 | Freeze features. Deploy if reliable, prepare local backup, record actual test counts and screenshots. |
| 7:00–8:00 | Rehearse the three-minute demo and judge questions. Test the final device/network once. |

Training, data creation and application implementation begin only within the rules organizers confirm. No schedule assumes unapproved prebuilt components.

## 12. Testing and measurable success

All numbers below are **proposed acceptance targets**, not results. Record a test ID, input, expected behavior, observed behavior and pass/fail. Keep safety-engine tests separate from model evaluations.

| Area | Proposed test and target |
|---|---|
| Extraction | 30 fictional images with annotated ground truth. Report per-field exact match and complete-item match. Target ≥90% field match on supported legible inputs; every result still needs review. Report ambiguous images separately. |
| Publication gate | 30 missing/conflicting/unsupported cases. Target 30/30 blocked. Also test complete supported drafts, which still require approval. Passing this finite suite does not establish universal safety. |
| Tag association | 20 cases: correct, mismatched, unknown, revoked and old-version tags. Target expected acceptance/rejection in all 20. Include a copied-valid-tag limitation demonstration. |
| Consistency | Duplicate submit, old screen after revision, revoked plan after scan, wrong patient/session. Target no duplicate or unauthorized event. |
| Patient UI | Inspect every state at mobile width; zero visible words/numerals in app-owned patient screens. Verify large targets, grayscale distinction, audio replay and help path. |
| Model | Locked 300-case comparison, macro F1 ≥0.85 and seek-help recall ≥0.95 as goals; report invalid labels and baseline differences. No benefit claim without a fair comparison. |
| Speech | Fluent review of every demo phrase and plan-specific script. Any meaning error blocks use of that asset. |
| Performance / cost | Measure extraction, scan response and cached playback on the actual demo device. Report median and slow cases with sample counts. Record per-plan API usage and tag cost; do not invent savings. |

### Optional mock usability exercise

If permitted and practical, recruit up to 10 consenting adults for fictional tasks. Use two matched regimens and counterbalance order: pictograms plus approved audio versus the same plan with show-me and recovery. Measure first-attempt package/quantity/timing choices, errors remaining after recovery, time and requests for help. Use different task instances to reduce memorization.

Convenience volunteers are not representative of patients who cannot read. Do not simulate illiteracy by merely hiding text from educated teammates and call it target-user validation. Report descriptive counts and limitations, with no clinical outcome or adherence claim. If recruitment would compromise the core build, keep this as a post-event study plan.

## 13. Shortlisting, presentation and live pitch

### Round 1 strategy

Make the idea understandable without a demo link. Show the patient interaction early, explain why existing accessible labels are insufficient to establish comprehension, and make the eight-hour scope credible. Show model training as a bounded experiment with a fallback. Avoid “world first,” “prevents medication errors” or “clinically accurate.”

### Slide outline for later production

Preserve official branding, master/layout structure and order. Duplicate only the Extra section. Suggested total: 12 slides.

1. **Cover:** MediBridge; “Medication plans that need no reading”; team/college placeholders; Track 02.
2. **Problem:** a prescription can leave the patient uncertain about package, quantity and time. Cite AHRQ and pictogram-comprehension research. Define the initial user narrowly.
3. **Solution:** verified prescription → wordless plan → show-me recovery → enrolled-package association → reported event. Explain that professional approval remains mandatory.
4. **Impact:** planned mock study, bounded safety tests and cost measurement. Label all counts as proposed, all percentages as targets.
5. **Adaption:** 1,800 proposed cases, 1,200/300/300 split, controlled labels, small-model instruction training, fair baseline comparison and runtime fallback.
6. **Architecture:** show the approved plan as the source of truth, with the model outside clinical approval and package-validation decisions.
7. **Tech stack:** React/TypeScript, FastAPI, SQLite demo storage, sponsor adapters, QR scanning and local fallback. Supabase only if justified by the team's skills.
8. **Gemini / ElevenLabs:** extraction with evidence and nulls; checked Tamil speech with cached fallback.
9. **Extra — safety storyboard:** unclear prescription blocks publication; wordless show-me supports retry; wrong tag blocks confirmation. Put explanatory captions outside patient screens.
10. **Extra — competition:** name ScripTalk, Medisafe and relevant hackathon prior art. State the proposed integrated workflow without unsupported feature-absence claims.
11. **Extra — feasibility:** owner map, hour-5 end-to-end milestone, release gates and training fallback.
12. **Team:** lead first, actual names and registration numbers, college, roles; remove fifth row for a four-person team.

Keep detailed sources and limitations in speaker notes, with short readable source references on evidence slides. The later deck must be rendered and visually inspected slide by slide before being called ready.

### Three-minute finale demonstration

| Time | Show | Message |
|---|---|---|
| 0:00–0:20 | Two similar fictional packages and a prescription | “Receiving an instruction does not tell us whether it was understood.” |
| 0:20–0:55 | Missing frequency, blocked publication, simulated professional clarification | “The system cannot invent the missing instruction.” |
| 0:55–1:35 | Wordless Tamil plan and a deliberately wrong show-me answer | “We change the explanation and check again.” |
| 1:35–2:10 | Wrong tag rejected, intended tag accepted | “This checks the enrolled association, not the contents or ingestion.” |
| 2:10–2:35 | Reported event and unresolved-issue summary | “The caregiver sees what was reported and what still needs help.” |
| 2:35–3:00 | Actual test counts and model comparison, if completed | “Here is what we measured, and what remains unvalidated.” |

Backup: local app, fictional images, mock tags and checked audio. If showing a recording or fixture, identify it. Let a judge choose the wrong package if time allows. Avoid a long dashboard tour.

### Short pitch

“MediBridge helps a patient who cannot read move from a prescription to an understandable medication plan. A professional verifies the instructions before publication. The patient hears Tamil guidance, uses pictures to show what they understood, and receives another explanation when needed. An enrolled package tag then checks whether the selected package matches that plan. Our eight-hour prototype focuses on these failure cases. We will measure comprehension tasks and rejected invalid associations, without claiming clinical validation or proof of ingestion.”

## 14. Judge questions and answers

| Question | Answer |
|---|---|
| Why not just use OCR and text-to-speech? | They deliver information but do not establish understanding. We add structured review, show-me recovery and an association check at use time. |
| Is this new? | The ingredients have prior art. Our proposed contribution is their integrated workflow for a narrow wordless use case, with explicit failure states and evaluation. |
| Why use AI for a five-label task? | It is an experiment, not an assumption. We compare it with deterministic rules and keep the simpler solution if tuning adds no measurable value. |
| What prevents hallucinated doses? | AI produces a draft. Missing fields remain unresolved, and every published instruction requires professional verification. A model cannot approve or modify a clinical plan. |
| Does QR prove the right medicine? | No. It checks a recorded package association. Incorrect enrollment, moved stickers and copied tags remain risks. |
| What if the patient cannot interpret the icons? | Assisted onboarding, audio and show-me tasks reveal some misunderstandings. Repeated difficulty leads to human help. Target-user validation is still needed. |
| Can a correct tap be a lucky guess? | Yes. We separate dimensions and vary option positions, but do not equate quiz success with clinical competence. |
| Why Tamil first? | It provides a focused local demonstration and a manageable audio-review scope. Other languages require their own review and usability work. |
| Can it work offline? | The initial prototype prioritizes current-version checks. Cached reference material is a later feature; offline confirmation cannot safely assert current validity. |
| What can you build in eight hours? | One two-medicine fictional workflow, three failure scenarios and a minimal report view. Training is independent and has a deterministic fallback. |
| Will pharmacies use it? | Unverified. We need interviews and a pilot measuring review/enrollment time before making adoption claims. |
| Is it clinically safe? | It is a bounded prototype with designed safeguards. It has no clinical validation and is not ready for independent treatment use. |

## 15. Risks, open decisions and completion checklist

**Highest risks:** reviewer bottleneck; ambiguous icon meaning; incorrect package enrollment; false confidence from correct taps; audio meaning errors; sponsor availability; training overhead; an overly broad demo. The scope and fallbacks above reduce these risks but do not eliminate them.

**Open decisions:** actual team identities and skills, organizer prebuilding rules, portal deadline/upload limits, sponsor account entitlements, available training/serving models, fluent Tamil reviewer and access to a qualified professional for future validation. Do not imply these are already secured.

### Before preliminary submission

- [x] Reassess the proposal against primary sources and public prior art.
- [x] Correct the Adaption dataset-size assumption and narrow the model task.
- [x] Define P0 workflow, architecture, safety boundaries, evaluation and eight-hour ownership.
- [ ] Produce the editable v0.2 deck from the supplied official template; deferred by user.
- [ ] Fill team name, members, registration numbers and college.
- [ ] Render and inspect every slide; verify wordless mockups and readable citations.
- [ ] Confirm portal deadline and upload requirements; submit and retain the acceptance receipt.

### Before the finale build

- [ ] Obtain organizer clarification on preparation and prebuilding.
- [ ] Check credentials, sponsor quotas, model availability and actual training limits.
- [ ] Assign owners using real skills; confirm a Tamil audio reviewer.
- [ ] Build only within permitted timing; use fictional data and packages.

**Next highest-priority action:** finish the official-template presentation from section 13, fill team details, and submit it before the confirmed deadline. Application implementation and model training remain deferred.
