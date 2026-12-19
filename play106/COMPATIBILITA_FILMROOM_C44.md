# C44 — Compatibilità statica FilmRoom / GA_ROOM

## Sorgenti verificati (GitHub)
- `rc30/rooms.mjs`: esporta `FilmRoom extends DurableObject`, importa `DurableObject` da `cloudflare:workers`, usa `env.GA_ROOM.get(env.GA_ROOM.idFromName(token)).fetch(req)` per `/api/sala-film/`.
- La classe utilizza WebSocket hibernation (`ctx.acceptWebSocket`, `ctx.getWebSockets`, serializeAttachment), **non** storage SQL o `ctx.storage.sql` nel sorgente esaminato.
- `tests/room_behavior.mjs` contiene test logici di messaggi, presenza, inviti, limiti e uscita.
- Il Worker corrente Cloudflare contiene FilmRoom e il binding GA_ROOM; il file GitHub `worker.mjs` di partenza non è il bundle ricostruito.
- Bozza C43: `new_sqlite_classes = ["FilmRoom"]` e nome Worker distinto.

## Valutazione
La migrazione `new_sqlite_classes` è **coerente come proposta per una classe Durable Object nuova** in un Worker staging distinto. L'assenza di accesso SQL nel codice non la rende incompatibile: il tipo di storage e l'uso applicativo sono questioni diverse. Tuttavia, non è stata validata tramite Wrangler su un bundle RC12 ricostruito né contro Cloudflare. Non chiamarla PASS di deploy.
La separazione dei dati richiede Worker e namespace DO separati, non una semplice route differente. La bozza resta intenzionalmente senza esposizione pubblica.

## Gate ancora aperti
1. Ricostruzione dell'artefatto da RC12 autentico e verifica che esporti FilmRoom.
2. Controllo di compatibilità Wrangler sul bundle reale, senza upload.
3. Identificazione indipendente del bundle e versione Cloudflare; staging isolato autorizzato.
4. Login online condiviso: backend non verificato; PIN locale 22/22 PASS conservato.

Nessuna risorsa, migrazione, workflow, deploy, Secret o spesa. NO-GO LIVE.
