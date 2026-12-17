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
