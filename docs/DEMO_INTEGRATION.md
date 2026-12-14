# MediBridge demo integration

This is a fictional-data demo, not a treatment or adherence tool. Use the existing loopback instructions in [DEPLOYMENT.md](DEPLOYMENT.md).

## Rehearse the path

1. Open `/reviewer` with the local reviewer credential. Save a fictional example with one required field missing and show that approval is blocked. Complete it from the agreed fictional source, approve it, and generate the package label. Set the fictional example dates to include rehearsal day in the plan timezone.
2. In **Review Tamil audio**, select the approved item and explanation topic, add the matching transcript and a PCM WAV, and listen before marking it reviewed. Publish only after an actual fluent review. Publish one clip for each available topic; after a plan replacement, review the new version's audio independently. With no clip, show the visual and help fallback honestly.
3. Open `/patient` with the patient credential. Check the visual plan, try a wrong quantity, replay the available reviewed alternative, and retry. Choose an explicit scheduled slot, then try an incorrect mock tag before the correct one. Show that the confirmation is a **self-report**, not evidence of ingestion or package contents.
4. Open `/caregiver` with its separate credential. Show the report and the limitations. A missing report is unknown. Help requests are recorded in the app, not sent externally.
5. On the actual demo phone and intended secure origin, test audio playback, camera permission, and the complete scan. Native QR detection varies by browser; keep the masked manual tag fallback and a tested laptop route. Rehearse your reset and backup before freezing.

## Automated checks

- `python -m pytest -q`: combined backend tests including the fictional multi-role story.
- `npm run build` and `npm run contracts`: typecheck/build and unchanged generated API contracts.
- `python evaluation/release_boundaries.py`: measured outcomes for 11 synthetic failure fixtures, not a provider or clinical benchmark.
- `tests/e2e/seed_fictional.py` and `tests/e2e/demo_browser.mjs`: optional Chromium software smoke. Keep Playwright in a separate temporary directory, copy the browser script there, and run `npx playwright install chromium` there. From the repository, run `PYTHONPATH=backend python tests/e2e/seed_fictional.py /path/to/new/synthetic-dir`. Start `python scripts/serve.py` with `MEDIBRIDGE_DATA_DIR` pointing to that same fresh directory. Run the copied script with `MB_SMOKE_FIXTURE=/path/to/new/synthetic-dir/smoke.json` and, if needed, `MB_SMOKE_ORIGIN` pointing to the loopback port. Repeat with a new directory. The synthetic audio is silence; never use these fixtures in the live presentation and never expose their test credentials.

The browser smoke checks wrong-answer retry, text and numeral absence in sampled 390 px patient states, unavailable-camera fallback, reject/accept tag paths, self-report retry with the same key, and reviewer/caregiver screens. It does not certify physical camera support, Tamil pronunciation, human usability, live model access or external deployment.
