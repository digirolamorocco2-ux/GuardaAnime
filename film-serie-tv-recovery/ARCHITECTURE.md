# Portable development map

- Source repository: digirolamorocco2-ux/GuardaAnime.
- Production branch: main; recovery branch: staging/film-serie-tv-play92-play97-recovery.
- Verified existing Play91 installer: `play91/install.py`.
- Verified deploy entrypoint: `scripts/deploy-release.sh`; guarded Cloudflare main build, RC12 archive verification, GA_STAGE offline build path.
- New reconstruction files: `film-serie-tv-recovery/brand.py`, `test_brand.py`.
- Original Play92–Play97 from Claude: `play92/`…`play97/` (play95 does not exist yet), applied by `scripts/apply-play92-97.sh` on a built Play91 tree; not wired into deploy.
- Do not commit credentials, session tokens, customer data or unlicensed video.
- Read `AGENTS.md` and `HANDOFF.json`; reconcile Git HEAD before any write.
- Safe local fixture test: `python3 film-serie-tv-recovery/test_brand.py`. Full Play91 build and browser regression remain separate gates.
