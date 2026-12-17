# Play105 C1 — Authentication discovery and verification gate

Status: READ-ONLY AUDIT / NO AUTH CHANGES.

Search of the GuardaAnime repository on 2026-12-17:
- Code search for 'login'+'session' returned Roadmap.txt, GuardaAnime_3.0_RC10_Master.txt, tests/profile_recovery.py.
- Code search for 'auth' scoped to worker.mjs returned no results (not proof that no auth exists).
- No verified authentication endpoint, shared cookie scope, or OAuth client has yet been established.

DO NOT create a fake login UI or claim shared sign-in between play.digirolamorocco.com and digirolamorocco.com. First identify the actual account backend, supported origin and CSRF/session security, and confirm whether cross-site sign-in is intended. Then test: unauthenticated, login success/failure, session refresh, logout, mobile and browser reload. Never log tokens or secrets.

Play104 portal return is an ordinary link to https://digirolamorocco.com/ and is NOT SSO.

Release rule: three independently completed and browser-tested updates (Play104, Play105, Play106) before LIVE consideration; no automated deployment from staging.

## C8 — Findings from authentic source
- `tests/profile_recovery.py` exercises `session27`, `gaStore27`, a PIN gate, backup encryption and a local guest profile; it runs against a local static HTTP server, not a remote login API.
- `play98/social98.src.js` explicitly describes private data staying only on the current device and profile, with no server account. Its `isLocked()` consults `session27`.
- `play97/brand97.src.js` handles presentation and language; no auth backend integration in the inspected code.
- Therefore the available evidence supports **local PIN profiles**, not a verified cross-origin account login. Existing PIN UI must not be relabeled as online login.
- To implement real login, locate the portal's authenticated endpoint/provider and establish secure origin/session rules; until then mark online login blocked and preserve local profiles.
- No production backend or account credentials were changed in C8.

## C28 — Real browser verification of local PIN profiles (Claude)
- Test `play106/qa-c28/strumenti/auth_reale.py` on the real Worker build, 393×851 and 1280×800: 22/22 PASS each (PIN validation, salted PBKDF2 600k digest only, per-tab session, cross-tab lock, 5-failure backoff, 15-min inactivity lock, persistence after browser restart, no external auth requests).
- Found and fixed a pre-existing layout defect that made «Attiva PIN» and «Backup cifrato» unclickable (sticky header covering the viewport): see `play105/play105-nav.css` rule 3.
- Still no online login, account backend or SSO. None was created or simulated.
