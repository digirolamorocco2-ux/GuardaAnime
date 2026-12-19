# C47 — Fingerprint del modulo Worker Cloudflare (sola lettura)

Data: 19 dicembre 2026.

Endpoint Cloudflare autenticato: GET /accounts/{account_id}/workers/scripts/guardaanime/content/v2.

Risposta multipart: una parte Content-Disposition name="play73-entry.js"; filename="play73-entry.js".
Estratto corpo modulo tra separatore intestazioni e boundary finale, senza boundary multipart.

- Lunghezza corpo JS estratto: 67376 caratteri.
- SHA-256 del corpo codificato UTF-8: `23db97a82556c05b45b47a2665fa282354dbe4a8f39b70af251828de0437581e`.
- Inizio: `var __defProp = Object.defineProperty;`
- Fine: `//# sourceMappingURL=play73-entry.js.map`
- Presenza FilmRoom e GA_ROOM già verificata in C42.

**Limiti:** l'endpoint restituisce il contenuto corrente, non una versione storica scelta esplicitamente; non si può attribuire questo hash con certezza a uno specifico commit GitHub né a un version_id storico senza ulteriore attestazione. Il digest riguarda il corpo JavaScript estratto, non l'intero pacchetto Worker, gli asset o il source map. Il confronto con la build RC12 ricostruita resta aperto.

Tutti i PASS precedenti sono preservati. Nessun deploy, Secret, spesa o workflow. LIVE NO-GO.
