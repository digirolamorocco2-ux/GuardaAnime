# Play105 C1 — Authentication discovery and verification gate

Status: READ-ONLY AUDIT / NO AUTH CHANGES.

Search of the GuardaAnime repository on 2026-12-17:
- Code search for 'login'+'session' returned Roadmap.txt, GuardaAnime_3.0_RC10_Master.txt, tests/profile_recovery.py.
- Code search for 'auth' scoped to worker.mjs returned no results (not proof that no auth exists).
- No verified authentication endpoint, shared cookie scope, or OAuth client has yet been established.

DO NOT create a fake login UI or claim shared sign-in between play.digirolamorocco.com and digirolamorocco.com. First identify the actual account backend, supported origin and CSRF/session security, and confirm whether cross-site sign-in is intended. Then test: unauthenticated, login success/failure, session refresh, logout, mobile and browser reload. Never log tokens or secrets.

Play104 portal return is an ordinary link to https://digirolamorocco.com/ and is NOT SSO.

Release rule: three independently completed and browser-tested updates (Play104, Play105, Play106) before LIVE consideration; no automated deployment from staging.
