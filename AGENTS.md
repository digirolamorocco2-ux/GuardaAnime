# Castle House — Film e Serie TV: shared agent instructions

This file is for ChatGPT, Claude, OpenHands and other coding agents.

1. Read `film-serie-tv-recovery/HANDOFF.json` and `film-serie-tv-recovery/README.md` before work.
2. Verify the current branch and HEAD against HANDOFF.json. If they differ, inspect Git history and reconcile; never overwrite another agent's work.
3. Main is production: never write, merge, dispatch deployment, or publish LIVE without a separate explicit authorization and completed gates.
4. Work only on `staging/film-serie-tv-play92-play97-recovery` until instructed otherwise. Avoid concurrent edits to the same files.
5. The public product name is Film e Serie TV (EN: Movies & TV Series; ES: Películas y Series). Keep technical identifiers until safe migration.
6. Source provenance matters: distinguish verified GitHub code, locally claimed Claude artifacts, newly reconstructed code and unverified tests. Never invent ZIPs, hashes, rights, or passing tests.
7. Do not copy or host copyrighted video without verified rights. Rights Desk approvals require evidence.
8. Preserve IT/EN/ES, themes, player, account, preferences, cookies and local saves. Test changes before proposing release.
9. Update the handoff record and Master after every verified cycle. If write access fails, export patches/bundle and a manifest with SHA-256; do not bypass restrictions.
10. Misure CSS/CLS in locale: `python3 play120/lab.py build <stage> <labdir>` ricostruisce `/play93/r.css` nell'ordine di DESIGN93 (senza, ogni misura ignora lo strato grafico principale), `snapshot` misura CLS/contrasto/stili e `compare` confronta due build. `play120/static-test.py` verifica palette, H1 e dimensioni immagini.
11. No spending. Prepare releases only after three tested updates; LIVE requires separately verified authorization, backup, staging and rollback.

For the next agent: inspect `film-serie-tv-recovery/HANDOFF.json` first. Claude imported its original Play92–Play97 sources (play92/…play97/, scripts/apply-play92-97.sh) on this branch; see HANDOFF.json `claude_import` and open decisions D18/D19.
