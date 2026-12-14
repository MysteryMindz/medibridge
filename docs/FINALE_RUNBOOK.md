# Finale runbook: rehearse, then freeze

Use fictional inputs only. This is an internal rehearsal plan, not an organizer-confirmed presentation length or proof of production readiness.

## Before the team leaves

1. Confirm the organizer's check-in, venue, submission cutoff, and presentation slot from its direct notice. Confirm that teammates can pull the same branch/commit.
2. On PRK, build one tested copy and make a fresh, isolated rehearsal database. Run once from a clean reset and back it up. Keep the original working copy untouched. Use the dates in the fictional input to cover rehearsal day in the plan's timezone.
3. Verify one opt-in Gemini extraction on a synthetic image with an authorized key/model and approved quota. The reviewed plan should stay unpublished until a reviewer confirms it. If unavailable, label the demo as manual fallback and stop retrying the provider. Never use actual prescriptions.
4. Start with the two quantity clips in the [unreviewed Tamil recording pack](../assets/audio/recording-pack/README.md). Use its exact fictional scope or rewrite the lines to match your approved plan. Have a fluent teammate listen to the Tamil WAVs against the approved fictional plan. Upload and approve the clips in the reviewer screen. Play the uploaded versions on the device. Keep a local copy of the clips, not a live ElevenLabs dependency.
5. On the actual phone, use the intended approved HTTPS origin. Check playback, camera permission, wrong-tag rejection, right-tag association, and the separate self-report. A laptop's plain HTTP LAN address is not the phone's localhost. If the phone/camera cannot be verified, run the tested laptop demo with the reviewer-only **Manual tag fallback**, or play the labeled backup recording. Do not put credentials or raw tags in the recording.
6. Once those checks are signed off, freeze the exact tested commit and record the successful version. Save a three-minute backup recording; label it as recorded. Do not claim a release tag, live provider, human review, or successful phone test unless you have the evidence.

## Quick commands on PRK

From an isolated copy of this branch with its virtual environment active:

```powershell
npm ci
npm run build
python scripts/rehearse.py check
python scripts/rehearse.py prepare
python scripts/rehearse.py serve "<new rehearsal directory shown above>"
```

This server binds to loopback and strips provider keys so the fallback rehearsal is genuinely offline. Open `/reviewer`, `/patient`, and `/caregiver` on port 8000 with their separate credentials from the new directory's `sessions.json`. That file stays local. When the fictional plan is ready, run `python scripts/rehearse.py backup "<same rehearsal directory>"` in another terminal to make a non-overwriting SQLite backup. The backup does not copy credentials.

For the separate Gemini check, see [Provider rehearsal](PROVIDER_REHEARSAL.md). A successful CLI request does not certify UI extraction accuracy; inspect its actual reviewer draft before making a demo claim.

## Three-minute practice order

| Time | Show | Explain |
| --- | --- | --- |
| 0:00–0:45 | Fictional image → draft with an unresolved field | “It doesn't publish what it cannot verify. A reviewer resolves the gap first.” |
| 0:45–1:40 | Publish, open wordless screen, play Tamil, answer incorrectly once and retry | “Teach-back checks whether the instruction was understood; it doesn't change the approved plan.” |
| 1:40–2:35 | Wrong tag rejected, right tag associated, then record separately | “The tag checks enrollment, not the contents or whether the medicine was taken.” |
| 2:35–3:00 | Caregiver view and what remains unknown | “This is a fictional prototype. No report means unknown; we don't infer a missed dose.” |

**Stop rule:** if audio, phone scan, or provider access fails, show the rehearsed fallback and say what changed. Don't switch configurations mid-judging or claim a trained Adaption model without a run and comparison.

### Recover a fictional rehearsal
Keep the backup beside its fictional marker. Use only your own trusted rehearsal backup from this build. Run python scripts/rehearse.py restore ".local/demo/backup-EXAMPLE.db" ".local/recovered" with the actual filename and a new destination. Read the new sessions.json locally, then run python scripts/rehearse.py serve ".local/recovered". Check the active plan, dates and enrollment before continuing. Recovery preserves the snapshot and issues new credentials. Never use a recovered copy alongside a live session for reporting. An incompatible schema can leave an incomplete destination without a marker. Choose a fresh directory on retry.
