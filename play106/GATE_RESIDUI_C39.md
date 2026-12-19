# Play C39 — Gates residui e criterio di attestazione (senza deploy)

## Evidenza verificata
- `wrangler.toml` attuale: Worker `guardaanime`, `preview_urls=false`, assets `./public`, `ASSETS`.
- C38: fingerprint locale e verificatore indipendente disponibili, ma nessun ID di versione Cloudflare attestato nel manifest.
- C31-FST: test laboratorio e PIN locale 22/22 PASS conservati; non ripetuti in C39.
- Cloudflare C34: nessuna preview isolata elencata. La versione LIVE 103 è distinta dalla build candidata da verificare.

## Gate A — staging isolato
- Creare in futuro `guardaanime-staging` soltanto con consenso esplicito, nome separato, nessuna route di produzione.
- Prima della creazione, verificare binding necessari da codice e configurazione; `GA_ROOM` e ogni storage non devono riutilizzare dati produzione.
- Conservare `wrangler.toml` di produzione invariato; un file di configurazione staging separato deve avere preview e domini esplicitamente autorizzati.
- Nessun deploy o creazione di risorse in C39.

## Gate B — commit → build → Worker
- Fissare SHA commit sorgente e RC12 autentico; registrare SHA del file RC12, parametri build e versioni strumenti.
- Ricostruire in directory pulita; produrre manifest fuori dal tree; verificare con `verify_manifest_c38.py`.
- La prova locale **non** basta a dimostrare la versione Cloudflare. In futuro acquisire metadati di upload/versione/deployment dal canale ufficiale, confronto hash asset e prova HTTP di file statici.
- Non impostare `verified_cloudflare_match=true` senza attestazione indipendente. Registrare versione, timestamp, route, ambiente e rollback id.

## Gate C — login
- Decisione funzionale necessaria: PIN locale soltanto o vero account online condiviso col portale?
- Se account online, identificare provider reale e flusso sicuro prima di scrivere UI. Testare sessione, logout, CSRF, cookie scope, errori, reload e mobile.
- Non equiparare i 22/22 PASS PIN a un SSO.

## Gate D — rilascio
- Dopo staging isolato: QA sul pacchetto realmente caricato, regression test su sette larghezze e controllo di rollback.
- Rilascio soltanto dopo autorizzazione esplicita, anche se tre aggiornamenti sono collaudati.

**Stato C39: NO-GO.** Questo file è solo una procedura, non un Worker staging.
