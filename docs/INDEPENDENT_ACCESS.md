# Independent access · Track 02
Proposed changes from 3677fc6. Fictional demo only.

## Goal
After one pharmacist-assisted scan a patient can close the browser, return after 30 minutes and independently identify the right package, quantity and time. No patient email, password, ID entry, role picker or caregiver required.

Today reviewer and caregiver credentials represent demo roles. A three-minute invitation creates a 30-minute patient credential held in memory for one plan version. Keep this temporary route. Separate permission to return from permission to act on a specific version.

## 1. Personal phone return first
- A proposes additive changes in docs/CONTRACTS.md for B to review. Keep temporary mode as the default. The reviewer offers personal pairing with patient agreement. Explain that anyone who can open that browser profile could see the plan. Use temporary access on borrowed phones.
- Bind mode to the server-issued invitation. Redeem once against the active plan. For personal mode set an opaque, host-only Secure HttpOnly SameSite=Strict cookie. SQLite stores only a token digest, device ID, patient, expiry and revocation state. Proposed rehearsal limit is seven days absolute. Never store tokens in local storage or logs.
- Add same-origin POST /api/v1/patient/resume. Validate pairing and current approved plan before issuing a fresh 30-minute version-specific credential in memory. Check device revocation on every request and again inside reporting transactions. A package QR never grants access.
- B opens /patient directly from a bookmark or home-screen shortcut. Resume on launch, foreground and session expiry. Hide old data pending validation. Show wordless retry on connection loss, scan/help on expiry and stop/help if the plan is withdrawn. Never resend interrupted reports automatically.
- A adds reviewer device listing and revoke. B adds wordless disconnect with confirmation. One patient per browser profile. Require disconnect before switching. Clear audio and patient state. Exclude private responses from service-worker caches.
- Pass when a personal browser reopens after simulated 31 minutes without scanning. Test temporary reload denial, expired and reused invites, concurrent redemption, lost phone, revoked active sessions, cleared browser storage and restart with the same database.

## 2. Individual reviewers and patient isolation
- Pharmacists and doctors share reviewer permissions. Give each an individual email/password account. Provision privately through an operator command. No public reviewer signup. Use Argon2id password hashing, login throttling, generic errors, session rotation, logout and operator-assisted reset with session revocation.
- A adds versioned SQLite migrations for accounts, sessions, patient directory, assignments and audit events. Preserve existing patient IDs and immutable versions. Use opaque IDs internally. Restrict static credentials to isolated demo mode.
- Reviewer selects an assigned patient and confirms identity before publication, printing or pairing. Server checks assignment on every operation including drafts, images, audio, exports and device actions. Clear previous state on patient switch and discard delayed responses.
- Pass with two fictional patients and two reviewers. Cross-patient reads and writes must fail even with known IDs. Test multiple tabs, logout, reset and account disable.

## 3. Optional caregiver
- After patient agreement the reviewer privately hands over a single-use expiring invitation tied to one patient. Require caregiver account creation or sign-in and explicit acceptance. No paid messaging service required.
- A checks the link on every read. B shows practice, requests for help and self-reports only. Unlink clears the view and denies further reads. No prescription approval, device pairing or reporting permissions.
- Reject reused invitations, unrelated patients and write attempts. Confirm the entire patient journey works without a caregiver.

## 4. Plan changes and release checks
- On replacement deny old versions immediately. Resume the latest reviewed plan for the same patient and repeat practice for changed instructions. Recheck package associations and block stale or duplicate reports. Offline, suppress outdated guidance and reporting. Replace the wordless paper reference after changes. Paper cannot receive updates or verify tags.
- A owns backend, reviewer, contracts and integration. B owns patient and caregiver UI and browser tests. C checks approved English and Tamil cues. No training required. Run targeted tests per milestone then backend suite, frontend build, contract diff and browser journeys before integration.
- Test migrations on a fictional backup. Restore with a compatible build and invalidate restored grants. Check restart and redeploy separately. Free ephemeral storage can lose pairings. Re-seed and pair again after database loss. Keep the live rehearsal unchanged until reviewed.
- On a physical HTTPS phone test actual shortcut reopening, denied camera permission, audio, swapped package rejection and correct reporting. If the shortcut uses separate storage, pair inside the installed app. Verify all patient screens including errors have zero visible words or numerals. Record operating-system prompts separately.
- With permission, ask a first-time participant to match two packages, quantities and times unaided. Record first attempts out of six, corrections, time and help requests. Repeat with paper. Report observed results separately from browser simulations.
- For judges show a post-consultation mix-up, the Gemini draft and human review, an adaptive correction, independent return and swapped-tag rejection. Label deterministic retries and self-reports accurately. Prioritize milestone 1 and recovery checks before account expansion.