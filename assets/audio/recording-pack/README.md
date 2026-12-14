# Fictional Tamil recording pack — UNREVIEWED DRAFT

No audio recordings, human approval, or clinical/linguistic validation are supplied. This is a recording worksheet for `contracts/fixtures/complete-draft.json`: `item-circle`, circle package, one fictional tablet, 08:00. It does not authorize care. Do not use it for another item, quantity, time or real patient. Dates in that fixture are fixed; the reviewer must explicitly approve the actual rehearsal version and dates.

`cues.json` contains six Tamil drafts, the English meaning, and distinct explanation strategies. A fluent Tamil reviewer must check whether each phrase is natural and accurate, not simply trust the English gloss. The time retry assumes the real UI has an analog clock with long/short hands. Verify the actual UI first; if that description does not match, reject/rewrite and re-review it. AM/PM is not proven by analog hands alone; the script explicitly says morning. Quantity cues refer to the app’s dots and plus/minus controls, never ingestion.

## Prepare and record locally

From the repo root with the project Python environment active:

```sh
python assets/audio/recording-pack/prepare.py --version ACTUAL_APPROVED_VERSION --output .local/tamil-candidates
```

Replace the placeholder with the actual professionally approved fictional plan version. The parent `.local` directory must exist. The output directory must be new: existing recordings/requests are never overwritten. No network request, account or payment is needed. Generated requests are drafts, not a registry import. The tool does not query/verify the version: the reviewer must compare its scope to the current approved plan.

1. Read the six cue entries and English meanings. A fluent reviewer corrects the script before recording. Keep corrections in the individual request JSON; do not silently replace a previously approved clip.
2. Record each exact corrected script as the correspondingly named local PCM WAV. Prefer mono 16-bit 22050 Hz; the validator supports 8–96 kHz, mono/stereo, PCM 1–4-byte samples, up to 180 seconds and 8 MiB. Silence is not a usable cue.
3. Listen to the entire actual recording and compare it with the request. Use the existing offline CLI to prepare a **pending** manifest, for example (POSIX shell):

```sh
PYTHONPATH=backend python -m app.providers.audio_candidate .local/tamil-candidates/package-01-base.request.json .local/tamil-candidates/package-01-base.wav .local/tamil-candidates/package-01-base.pending.json
```

On PowerShell set `$env:PYTHONPATH='backend'` then run the same `python -m ...` command without the `PYTHONPATH=backend` prefix. Repeat for each cue. Existing manifests are not overwritten.
4. Record actual reviewer/date, script comparison, pronunciation/meaning, scope and phone playback findings separately. Pending manifest metadata and an audio hash are not review evidence. Never mark a silent test WAV approved.
5. Only after professional + fluent Tamil review, use **Reviewer → Review Tamil audio**. Match item/topic, select **Initial explanation** or **Different cue after an incorrect answer**, add the corrected transcript and WAV, listen, and confirm. For authenticated API-only rehearsal, use the generated IDs and the exact current version/item/dimension/language. `index.json` proposes variant IDs; it does not publish anything. Follow `assets/audio/README.md` and `docs/PROVIDER_REHEARSAL.md`.

## Ordering and limitations

Initial patient playback excludes retry-only cues. For the same approved version, item, dimension and Tamil scope, the default deterministic rules select a reviewed `-02-retry` explanation first after an incorrect answer. When no unused alternate remains, they can replay an unused approved initial cue; on the third wrong attempt or when no usable cue remains, the app offers help. Legacy variant IDs still work as regular explanations. No model output changes the approved plan.

Verify the actual six clip/script pairs, playback and error paths on the target phone before signoff. No actual recording or human review is in this pack.
