# C42 — Provenienza Worker e necessità GA_ROOM (sola lettura)
Data: 19 dicembre 2026.

## Prove autentiche
- GitHub `worker.mjs` branch staging: 1166 caratteri, usa ASSETS; non contiene FilmRoom o GA_ROOM.
- `scripts/deploy-release.sh` non distribuisce direttamente quel file: scarica RC12 (SHA-256 dichiarato 69f65c173eccca8afdc3c4da07d3a25f2a1b3246514385e0fe65dab8534ded94), estrae la base e applica patch; poi usa Wrangler nella modalità di produzione. Non eseguito.
- Cloudflare GET read-only `/accounts/{account_id}/workers/scripts/guardaanime/content/v2`: risposta multipart di 67.639 caratteri; bundle contiene `env.GA_ROOM.get(env.GA_ROOM.idFromName(token)).fetch(req)` e `var FilmRoom = class extends DurableObject`. Non si tratta di semplici metadata: è codice distribuito.
- Metadata versione LIVE 103: binding `GA_ROOM` (Durable Object class `FilmRoom`) e `ASSETS`.

## Conclusione tecnica
Il Durable Object GA_ROOM **è effettivamente utilizzato dal bundle Cloudflare letto**, per richieste di stanza WebSocket. Non è lecito affermare che sia superfluo per la build candidata. La divergenza col `worker.mjs` del repository deriva dal fatto che il deploy ricostruisce un albero a partire da RC12, non usa direttamente il solo entrypoint visibile.

## Limiti
L'endpoint content/v2 legge il Worker corrente; non è una prova di uguaglianza byte-per-byte con una versione storica specifica né un collegamento verificato allo SHA commit GitHub. Non è stato scaricato il pacchetto RC12 nel runtime e non è stata ricostruita la build candidata.

## Implicazioni per staging
Prima di uno staging funzionante occorrono una configurazione isolata e un DO separato con migrazione e binding propri, senza condividere namespace/dati produzione. La bozza C40 è volutamente non distribuibile. Nessuna risorsa creata.

## Stato
PASS C31-FST e C36-C38 preservati. Login PIN locale verificato, SSO online non verificato. LIVE NO-GO. Nessun deploy, Secret, spesa o workflow.
