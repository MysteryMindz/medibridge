# Provider rehearsal and Tamil audio review

## Safe default

Activate the project virtual environment, then run from the repository root:

```sh
python evaluation/gemini_rehearsal.py
python -m pytest backend/tests/providers/test_gemini_rehearsal.py -q
```

The default is a local mock. It needs no account, ignores real keys, makes zero network requests and incurs no provider cost. Its output is not proof of live connectivity or extraction accuracy.

## Optional operator-run live check

Only the account owner/operator should run this after confirming authorization and possible provider charges. Set `MEDIBRIDGE_GEMINI_API_KEY` (or legacy `GEMINI_API_KEY`) and an explicit `MEDIBRIDGE_GEMINI_MODEL` in your local environment. Do not paste keys into chat, terminal arguments, recordings or source control. The canonical key takes precedence. No model name or free allowance is assumed.

```sh
python evaluation/gemini_rehearsal.py --live --authorize-provider-request
```

Both flags are mandatory. This sends one generated, explicitly fictional PNG to Gemini, never a user-selected file. It has no patient/clinician identifiers. It uses the production extraction adapter with no retry, a 100-second HTTP timeout and a 105-second total deadline. A failed check exits nonzero and prints only sanitized guidance. A successful check prints counts and review-gate status, not provider text or secrets. The command does not create a plan, write a database, approve anything, or publish extracted output. Every subsequent application draft still needs professional review. Each deliberate re-run is another possible billable request; there is no loop or automatic retry.

Live service availability, quota, model compatibility and output fidelity must be checked by the authorized operator. This repository's tests use mocked transport, including the opt-in test.

## Tamil cue review checklist (unreviewed until completed)

Use this checklist for each candidate clip; it is not a claim that any Tamil audio has been reviewed.

- Record plan version, item, dimension, `ta` language, exact script, voice/model, clip hash and candidate ID.
- Have an appropriate Tamil-speaking reviewer independently compare the exact script and entire clip with the professionally approved fictional plan. Do not infer missing dose/timing/duration.
- Check meaning, pronunciation, negation, quantity and time, pace, silence/truncation, and whether package/quantity/time guidance matches the displayed task. Reject instructions that add clinical advice.
- Listen on the target phone at ordinary volume with the actual output route; verify replay and help controls, not merely file decoding.
- Record reviewer identity, date, corrections and decision using the application's authenticated review workflow. A generated manifest remains pending and is not approval.
- Only publish after a matching current-version WAV asset is uploaded and the reviewer explicitly confirms the candidate. Never change an approved variant in place; submit a new ID.
- Repeat review after any script, audio, language, scope or plan-version change. Missing/unapproved/mismatched audio must yield help rather than invented speech.

No human recruitment, clinical validation, Tamil review, real-device test or live provider execution was performed by these automated checks.

### Use the fictional image in the reviewer UI

`python evaluation/gemini_rehearsal.py --write-fixture fictional-demo.png` writes a new PNG offline without overwriting any existing file. It cannot be combined with live flags. Upload this image through the reviewer UI if needed. Its printed dates use the current Asia/Kolkata calendar day and tomorrow; the script only labels a fictional item, never a real prescription. Review/correct all fields before release. A printed 08:00 slot may already be in the past: select an appropriate current-day fictional rehearsal time during professional review, rather than treating the generated image as approved.

## Generate a pending ElevenLabs candidate

After explicitly authorizing provider usage, put an AudioRequest JSON in ignored .local with script, version_id, item_id, dimension, language=ta, stock voice_id and Tamil-capable model_id. The script must match the exact approved fictional plan. Model and voice availability alone do not prove Tamil quality.

`python evaluation/elevenlabs_rehearsal.py .local/request.json .local/NEW-candidate --authorize-provider-request --max-characters 500`

The command makes at most one synthesis request, with no retry. It creates a new directory, WAV and pending manifest; it never publishes or approves anything. The character bound is not a credit-price guarantee: use the account/key credit limit and approved budget. A failed request may still consume credits. Listen and obtain fluent/professional review before using reviewer publication. Existing outputs are never overwritten. Do not commit request/output files containing private material.

Read-only account checks on 14 December succeeded for Gemini configured model metadata, ElevenLabs voices/models and Adaption models. No live generation or training is implied by those checks.
