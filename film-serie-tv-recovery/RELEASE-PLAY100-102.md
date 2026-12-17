# Release candidate Play92–Play102 — backup, rollback, rischi (preparato 2026-12-17, NON eseguito)

## Stato
- Base: branch `staging/film-serie-tv-play92-play97-recovery` @ `3183f5114cf5f9f17eeab64156212ed76e579d48`
  (staging reale 50031586345 PASS 21/21). main @ `2724bacb7507444a36279274a94c1feaea72666d` (Play91, produzione).
- Patch locali Play100–102: NON committate, NON pushate. Richiedono autorizzazione per commit/push sul branch e un
  nuovo staging manuale sul commit risultante.

## Play100 — rilascio
`scripts/deploy-release.sh` esegue `scripts/apply-play92-97.sh "$PWD"` prima del ramo GA_STAGE: staging e produzione
applicano la stessa catena, una sola volta. Il workflow di staging non la riapplica più: verifica solo che sia stata applicata.
Guardie di produzione invariate (WORKERS_CI=1, branch main, SHA esatto, RC12 pinnato, dry-run e lettura deployments prima dell'upload).

## Backup (prima di qualsiasi LIVE)
1. Annotare: `git ls-remote https://github.com/digirolamorocco2-ux/GuardaAnime refs/heads/main` → atteso `2724bacb…`.
2. Creare un riferimento immutabile del backup (con autorizzazione): branch `backup/play91-2724bac` puntato a `2724bacb…`
   (convenzione già usata: `backup/rc16-…`, `backup/rc17-…`).
3. Conservare il log dello staging del candidato e la lista hash degli asset generati.

## Rollback
- Ripristinare main a `2724bacb…` (revert del merge, non force-push), lasciando che la build Cloudflare di main
  ripubblichi Play91 con `scripts/deploy-release.sh` (che su `2724bacb` non applica Play92–102).
- Verifica post-rollback: `scripts/verify-live91.sh` (sola lettura) e controllo manuale della Home.
- Dati utenti: nessun rischio di perdita (salvataggi solo nel browser; chiavi tecniche invariate da Play97).

## Rischi aperti
- **R1 (alto impatto, umano):** il workflow "Deploy GuardaAnime to Cloudflare Workers" pubblica se avviato sul branch
  `play-editorial-73` con conferma `DEPLOY` (versione Play73). Mitigazione proposta (decide Rocco): eliminare o
  archiviare `play-editorial-73`, oppure aggiungere un Environment con revisore obbligatorio.
- **R2 (sconosciuto):** configurazione Cloudflare Workers Builds (dashboard) non visibile da Claude: verificare che solo
  `main` faccia deploy e che i branch non-main non carichino versioni.
- **R3:** azioni GitHub non pinnate a SHA (`actions/*@v4`, avviso Node.js 20 deprecato) — basso, senza segreti.
- **Prestazioni:** Home +7% lavoro totale e +6% ricalcolo stili Play99→Play102 (mediana di 3, entro la variabilità ±8%):
  rimisurare in staging; probabile causa la rotazione automatica durante la misura.
