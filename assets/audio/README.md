# Candidate audio workflow

## Fictional rehearsal recordings

[English](rehearsal/en) and [Tamil](rehearsal/ta) contain 12 ElevenLabs WAV clips each. The [manifest](rehearsal/manifest.json) maps each file to its transcript, symbol, dimension, purpose and SHA-256 digest. These are the clips used in the two-package rehearsal. The circle exercise uses one object at 08:00 and the square uses two at 20:00. The symbols are package stickers.

For another plan version, open the reviewer audio panel, select the matching item, language, dimension and base or retry purpose, then load its WAV and matching script. Listen and check against the current fictional plan before confirming. Never bulk approve. Files in Git do not populate Render or authorize playback.

[Recorded three-minute walkthrough](../../docs/demo/MediBridge-Demo.mp4) combines local manual approval with a separate hosted example. The recorded cues were added during editing. Package scans used QR images.

## Preparing new clips

1. A reviewer supplies an explicit fictional approved plan version/item and a Tamil script; a fluent teammate checks wording against it. No generated doses or advice.
2. Record a local PCM WAV, or explicitly authorize a bounded ElevenLabs call. `AudioRequest` requires script, version_id, item_id, dimension (package/quantity/time), language=ta, voice_id and model_id. `ElevenLabsSpeech.synthesize` returns a candidate WAV and pending manifest, never a published asset. No calls run at startup or in tests. Model and voice must be chosen from the authorized account; availability/credits are unverified.
3. `candidate_manifest(request, wav_bytes, source='local_recording')` validates duration/encoding and hashes the audio and script scope. Cache key changes for script, voice, model, language, version or item. Keep candidate files out of the public patient bundle.
4. A fluent reviewer listens to the **actual WAV**, checks pronunciation, meaning, quantity/time and scope. Record their real name/date and any corrections outside the generated pending manifest. Simulated review must be labeled simulated.
5. Only after review, use A's authenticated reviewer asset upload (`audio/wav`) then `/variants` with the real version/item/dimension, reviewed script, uploaded asset ID and explicit confirmation. The server remains the publication authority. A replacement plan or script requires a fresh scoped asset/review.
6. B loads authorized assets through the API, not files or session-token URLs. Missing audio must show the existing help/fallback state, not fabricated speech.

Official API reference checked 14 Dec 2026: https://elevenlabs.io/docs/api-reference/text-to-speech/convert . The adapter requests PCM 22050 and wraps it as WAV for A's upload contract. No live provider, Tamil quality, account entitlement, physical-phone playback or clinical validation is claimed.

Offline command (with `backend` on PYTHONPATH):

```
python -m app.providers.audio_candidate request.json clip.wav candidate.json
```

`request.json` contains the eight `AudioRequest` fields above; use `voice_id=local` and `model_id=local-recording` for human recordings. The command refuses to overwrite an existing manifest and never calls a provider or publishes audio.
