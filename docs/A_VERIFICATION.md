# Developer A milestone evidence

14 December 2026. This records implementation evidence, not a clinical evaluation.

| Check | Result |
|---|---|
| Backend suite | 27 passed, including approval failures, immutable revisions, role scope, duplicate races, version/report races, revoked/expired tags, persistence, source validation, extraction draft-only behavior, changes, selector whitelist/fallback, retries/help and all-slot time checks |
| Approved audio manifest | Targeted integration test passed after adding active-version variant/audio references |
| Frontend | TypeScript check and Vite production build passed |
| Contracts | Pydantic/OpenAPI exports and generated TypeScript types produced successfully |
| Browser, built app served by backend | Reviewer session, fictional example, structured save, explicit approve, QR generation, replacement quantity and quantity-only diff, audit timeline passed |
| One-command development | npm.cmd run dev started both loopback servers; temporary test stack stopped afterwards |
| Backup/reset | Isolated browser-test DB backup and archive each retained two plan versions; new DB had zero plans; credentials preserved |
| Remote CI | Earlier manual-workflow commit 5761557 passed GitHub Actions; latest commit status is recorded in PR checks |

One harmless httpx/Starlette deprecation warning remains with pinned versions. No repeated dependency migration was attempted.

Not verified: actual Tamil content/clinical review, live AI, a trained model, B's wordless patient UX, physical phone camera, full patient journey, actual printing, production deployment. Source upload and help/attempt authority have API-test coverage; not every reviewer UI control received a separate browser pass.

No real patient information or credentials were committed. Source/example/test data are fictional.
