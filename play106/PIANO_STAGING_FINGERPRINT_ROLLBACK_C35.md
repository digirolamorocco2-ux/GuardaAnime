# Film e Serie TV — C35: staging, fingerprint, rollback e login
Data: 19 dicembre 2026. SOLO PIANO, nessun deploy.

## Stato accertato
- `wrangler.toml`: name=guardaanime, workers_dev=true, preview_urls=false; [assets] directory=./public.
- Cloudflare API: Workers Builds preview per guardaanime = 0; build records in endpoint specifico = 0.
- Produzione: deployment ca3f5cad-71b7-4784-ba60-8315ba2a8251; version 8f5d1565-9105-49e2-ba9b-58ff21983988, 100%, 18/12/2026 10:55 UTC.
- `scripts/deploy-release.sh`: GA_STAGE esce prima di Cloudflare; modalità produzione verifica branch main e commit, ma contiene `wrangler deploy`. **Non eseguire senza autorizzazione**.
- PIN locale: 22/22 PASS da C31-FST. Login online condiviso: non provato.

## Staging isolato (proposta non eseguita)
1. Scegliere Worker separato `guardaanime-staging` con URL workers.dev dedicato, nessuna route di produzione.
2. Non copiare binding di produzione `GA_ROOM`, Secret, dati reali, cookie o account. Se il codice richiede Durable Objects, creare un binding staging separato con test data e migrazioni esplicitamente autorizzate.
3. Ricostruire da commit GitHub fissato e ZIP RC12 SHA verificato, usando `GA_STAGE` per uscire prima del deploy; controllare CSS, assets, worker, HTML.
4. Generare `play106/fingerprint_c35.py BUILD_DIR SHA manifest.json` e archiviare manifest su GitHub assieme al commit sorgente. Il campo `verified_cloudflare_match` resta false finché non viene attestata la corrispondenza.
5. Solo dopo autorizzazione esplicita, pubblicare staging isolato; confrontare file e hash del pacchetto realmente caricato con manifest; registrare version_id, deployment_id, commit SHA, URL, timestamp e test.
6. QA finale: Home 360/393/720/768/800/1280/1920, CLS <=0.10, overflow, link al portale, navigazione, accessibilità, temi, player, PIN, guest, logout, sessioni e reload. Non ripetere test di laboratorio già conclusi finché il candidato non cambia.

## Fingerprint e catena di custodia
Il fingerprint SHA256 del tree compilato è riproducibile, ma **non prova da solo** che Cloudflare serva quei byte. Serve attestazione del processo di upload, confronto manifest e riscontro sulla versione distribuita. Evitare di pubblicare dati privati nel manifest.

## Rollback (solo piano)
Prima di un eventuale rilascio, salvare versione e deployment correnti e testare rollback su staging. In caso di problemi, usare il meccanismo ufficiale di rollback Workers solo con approvazione, verificando i binding e la persistenza dati; mai eseguire rollback produzione automaticamente.

## Gate login
Definire se il requisito è solo PIN locale o account online condiviso. Il PIN locale non è SSO. Per login online: identificare provider e endpoint reali, origin, CSRF, cookie, logout, refresh e gestione errori. Nessun OAuth inventato.

## Decisione
NO-GO LIVE. Tutti i PASS C31-FST preservati. Nessun Worker staging creato, nessuna credenziale, spesa o deploy.
