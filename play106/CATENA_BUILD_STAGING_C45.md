# C45 — Verifica catena build e staging senza risorse

## Verifiche autentiche
- `scripts/deploy-release.sh`: la build candidata nasce dall'archivio RC12 verificato SHA-256, non dal solo `worker.mjs` presente nel checkout. La modalità `GA_STAGE` copia l'albero ricostruito e termina prima delle operazioni Cloudflare.
- La modalità di produzione contiene `wrangler deploy` e non deve essere eseguita per un audit.
- `play106/wrangler-staging-C43-DO-DRAFT.toml`: nome guardaanime-staging, `GA_ROOM` → `FilmRoom`, migrazione nuova classe SQLite, `workers_dev=false`, `preview_urls=false`; configurazione deliberatamente non pubblicabile.
- Il Worker Cloudflare v103 letto in C42 esporta `FilmRoom` e usa `GA_ROOM`. Non equivale a prova SHA del candidato GitHub.

## Attestazione minima richiesta
1. Ottenere l'archivio RC12 autentico, verificare SHA-256 `69f65c173eccca8afdc3c4da07d3a25f2a1b3246514385e0fe65dab8534ded94`.
2. Ricostruire da SHA commit fissato usando GA_STAGE in ambiente senza Secret e senza permessi deploy; eseguire controlli sull'albero reale.
3. Produrre e verificare manifest C35/C38 con SHA dei file, conservandolo fuori dal tree.
4. Verificare export `FilmRoom` e binding/migrazione tramite compilazione Wrangler `--dry-run` su configurazione staging separata, quando l'artefatto sarà disponibile.
5. Solo con autorizzazione futura: ambiente staging isolato con storage DO proprio, acquisizione identificativi Cloudflare e confronto asset effettivamente serviti.
6. Preparare rollback e test di login PIN locale; per SSO serve un backend verificato.

## Stato
Non è stato possibile chiudere il gate della build candidata: RC12 autentico non disponibile in questo ambiente. Nessuna ricerca ripetitiva, nessuna prova simulata. I PASS C31-FST e C36-C43 restano preservati. NO-GO LIVE.
