# Play98 — Social Experience (Film e Serie TV)

## Verifica iniziale (2026-12-17, Claude) — solo lettura
- **Account:** Play non ha account sul server. Esistono fino a 6 profili **locali** per browser (`spazio27/session.js`),
  con spazio dati separato (`window.gaStore27`) e blocco facoltativo con PIN/recupero. Il portale digirolamorocco.com
  su main non ha autenticazione; il lavoro account è su branch non uniti (`ultimate-auth-accounts-69`, `ultimate-oauth-validation-68`).
- **Database:** Play usa solo il Durable Object `FilmRoom` (stanze). Il portale ha D1 per catalogo, newsletter e
  commercio: nessuna tabella utenti o social.
- **Funzioni social esistenti:** preferiti, cronologia e ripresa locali (profilo); stanze di visione condivisa con
  invito firmato a scadenza ≤61 min, massimo 8 persone, 1 messaggio ogni 1,25 s, **solo** 4 emoji e posizione di un
  film locale (`signals.mjs`): niente testo libero, quindi niente moderazione necessaria oggi.
- **Conclusione:** recensioni pubbliche, discussioni, ricerca utenti, notifiche e segnalazioni richiedono account sul
  server, database, moderazione e base giuridica privacy: **non esistono** → non attivabili ora (regola: niente social
  pubblico senza moderazione e controlli).

## Aggiornamento 1 — completato e collaudato: social privato locale (`play98/`)
- Pannello su `/profilo/`: avatar (12 tinte originali con iniziale), bio ≤280, liste personali (≤20 × ≤200 titoli),
  valutazioni 1–5 con nota e **spoiler nascosto** (`<details>` chiuso), tutto in `ga.social98` dentro il profilo attivo
  tramite `gaStore27` (rispetta il blocco PIN; in profilo bloccato il pannello è in sola lettura).
- Raccolte condivisibili: `/play98/raccolta/#d=…` (pagina `noindex`). Il link contiene **solo** nome lista, percorsi
  interni e titoli; mai nome profilo, bio, voti o note. Validazione: solo percorsi del sito (`/…`), niente
  `javascript:` o altri domini, testi tagliati, max 100 voci; resa solo con `textContent`. "Salva nelle mie liste" copia in locale.
- Nessuna chiamata di rete (verificato dal test statico: niente fetch/XHR/WebSocket/beacon/innerHTML/eval).
- Test: `play98/static-test.py`; `play98/browser-test.py` (15 controlli: salvataggio, percorsi ostili scartati,
  spoiler chiuso, chiavi esistenti invariate, link senza dati personali, import, HTML ostile mostrato come testo,
  link rotto gestito, IT/EN/ES, nessun overflow a 360 px, nessun nuovo errore JS).
- Bug preesistente notato (non introdotto): `/profilo/` genera 6 errori JS (`$`, `openDetail`, `E` non definiti), identici in Play97.

## Piano successivo (non attivo)
2. Pulsanti "★ Valuta" e "+ Lista" nelle schede film/serie/episodio (API `window.drSocial98`), stessa base locale.
3. Esportazione/importazione del social privato insieme al backup esistente del profilo.
4. Social pubblico — solo dopo: account server (riuso del lavoro `ultimate-auth-*` dopo revisione), D1 dedicato
   (profili pubblici opt-in, recensioni, thread per titolo/stagione/episodio, segnalazioni, blocchi), moderazione
   preventiva per i nuovi utenti, limiti di frequenza, filtro spam, blocco utenti, cancellazione e esportazione dati
   (GDPR), informativa privacy aggiornata, età minima. Ogni passo con revisione di sicurezza e approvazione di Rocco.
5. Stanze di visione: restano limitate a contenuti autorizzati e senza testo libero; un'eventuale chat richiede il punto 4.

## Play99 (2026-12-17, Claude) — completato e collaudato in laboratorio
- **Errori della pagina Profilo — causa reale:** non variabili mancanti, ma la CSP della pagina (`<meta>` con hash
  `sha256` degli script inline). In Play91 (produzione) 3 script inline erano già bloccati (8 errori JS); Play97, cambiando
  testo dentro gli script, li ha portati a 9. `play99/csp99.py`, ultimo passo della catena, ricalcola per **ogni** meta CSP
  gli hash dagli script inline effettivamente presenti, senza `unsafe-inline` e senza toccare le altre direttive.
  Risultato: /profilo/ 0 errori JS (prima 6–8), 0 script bloccati su 10 pagine. Restano 2 avvisi solo in laboratorio:
  su `localhost` la pagina chiama Jikan direttamente (in produzione usa `/api/jikan/`, consentito da `connect-src 'self'`).
- **Profili secondari e PIN:** `play99/profiles-test.py` 14/14 (isolamento tra profili, prefisso `ga27.p.<id>.`, PIN 6–12
  cifre, blocco, dati nascosti e intatti, PIN errato rifiutato, sblocco, profilo principale intatto). Il test ha trovato un
  bug di Play98, corretto: in profilo bloccato le modifiche venivano scartate in silenzio; ora il social è in sola lettura e lo dice.
- **Pulsanti "Valuta" e "Aggiungi a lista"** nelle 24 schede film locali autorizzate (`/local-video/*.html`) e nelle pagine
  serie anime generate (`anime-pages.mjs`): voto 1–5 con nota e spoiler, scelta o creazione di una lista; stessi dati del
  pannello Profilo. `play99/titlebar-test.py` 14/14 (anche EN/ES, 360 px senza overflow, player presente, nessun errore JS).
- **D20 (da decidere):** le schede hanno già il pulsante nativo "+ Lista" (La mia lista/Preferiti). Le liste personali di
  Play98 sono separate; valutare se unificarle.

## Staging
- `scripts/apply-play92-97.sh <albero>` applica Play92→Play99 (CSP99 per ultimo) e verifica tutto.
- `.github/workflows/manual-release-staging.yml`: su branch diversi da main ora applica la catena dopo la ricostruzione con
  media reali e poi esegue il test browser esistente. Nessun deploy. **Da avviare a mano** su GitHub → Actions →
  "Manual release staging" → branch `staging/film-serie-tv-play92-play97-recovery` (Claude non può: `gh` non autenticato;
  la rete di questa sessione blocca Wikimedia/Blender, quindi i media reali non sono scaricabili qui).
