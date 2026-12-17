# Film e Serie TV — controlled recovery (new work, not recovered ZIPs)

Baseline: main commit 2724bacb7507444a36279274a94c1feaea72666d (Play91). This recovery branch was created at that exact commit. Original Play92–Play97 ZIPs are unavailable; never describe this directory as their original source.

## Current new patch
- `brand.py` changes exactly one HTML title in an **isolated, already-built Play91** `public/local-video/catalogo.html`.
- Precondition: exact title `<title>Catalogo video | Play</title>`; refuses unexpected markup.
- Idempotent; no changes to video, player, rights, catalog records, CSS, URLs, accounts, or storage.
- Does not execute during normal deployment; do not wire it into `scripts/deploy-release.sh` before reviewing and testing the full release chain.

## Local validation
1. Generate a Play91 staging tree with the repository's existing, documented offline process, if all prerequisites are available.
2. Copy the tree to a disposable directory; run `python3 film-serie-tv-recovery/brand.py /path/to/disposable/public`.
3. Compare all files before and after: only `local-video/catalogo.html` may change; verify the exact title change.
4. Run a second time to verify idempotence; test missing file and changed baseline title fail closed.
5. Verify the page in IT/EN/ES and on mobile before any staging or release.

## Pending, not implemented
Play92/93: authenticated artifacts and dependencies; Play94: visual tokens and CPU profiling; Play95: film/series catalog management; Play96: Rights Desk and licensing checks; Play97: final editorial alignment. Do not fabricate test results, hashes or video licenses.

## Safety
Never alter main, trigger LIVE, download unlicensed video, or spend money. Keep an immutable baseline SHA and reversible branch-only changes. No staging workflow has been triggered.

## Continuation 2026-12-17
- New independent `verify_handoff.py` checks checkout, expected repository, documented public translations and verified Play91/deploy paths. Run only on a local clone of the recovery branch.
- Claude's reported v2 bundle (tip `ff54a18`) is not imported: preserve its history when authentic artifacts become available. Do not invent Play92–Play97.
- D18: do not wire `brand.py` after Play97. D19: IT Film e Serie TV; EN Movies & TV Series; ES Películas y Series.
- No staging or LIVE. Test script committed but not executed in a complete clone here.
