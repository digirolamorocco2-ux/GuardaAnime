# Play122 — CLS del catalogo, caricamento, ordine editoriale della Home

Data: 19 dicembre 2026
Ramo: `staging/film-serie-tv-play120-editorial`
Base: Play121 (`3cfa2e9`), a sua volta su Play120 (`53f729c`), backup `7b9b92b` = `main`.
Stato: candidata alla pubblicazione. Nessun merge su `main`, nessun deploy LIVE.

## 1. CLS di `/local-video/catalogo.html`

| larghezza | prima | dopo |
|---|---|---|
| 360 | 0,110–0,123 | **0,0041** |
| 393 | 0,114–0,126 | **0,0041** |
| 720 | 0,109 | **0,0080** |
| 768 | 0,178 | **0,0076** |
| 800 | 0,182 | **0,0087** |
| 1280 | 0,150 | **0,0161** |
| 1366 | 0,179 | **0,0170** |
| 1920 | 0,193 | **0,0144** |

Misura: Chromium headless, locale `it-IT`, attesa `load` + 2,5 s, minimo di tre carichi.

### Cause accertate

1. **Barra social98 dentro `#play87-search`.** `play98/social98-*.js` inserisce
   `.s98-bar` (104 px più margini, 118 px in totale) subito dopo il titolo,
   dopo il primo disegno: il testo «In evidenza», le raccolte e il modulo di
   ricerca scendevano di 118 px, e con loro tutto il catalogo. Era il
   contributo maggiore (0,13–0,19).
2. **Fascia filtri dentro `#play91-local`.** `local-video/discover.js` crea
   `.queue19` e `.order20`, `local-video/cinema21.js` crea `.night21`,
   `spazio27/interface.js` crea `.switch23` e `.quick23`: in due ondate,
   dopo il primo disegno, per 228 px (1366), 256–262 px (720–800),
   293 px (393), 342 px (360 in spagnolo).
3. **Classi della testata applicate a runtime.** `play91/nav.js` aggiunge
   `play91-nav` al `<nav>` e `play91-brand` al marchio: padding e
   interlinea cambiano, la testata passa da 73 a 65 px e la pagina scende
   di 8 px. Il difetto pesava soprattutto a 768–800 px (0,08–0,11).
4. **Crescita del modulo di ricerca.** `play87-form` guadagna una riga
   (+20 px) a circa 600 ms: residuo di 0,004–0,007, accettato.
5. **Voci del menu inserite dal JavaScript.** `play91/nav.js` aggiunge voci
   alla navigazione: gli altri link si spostano in orizzontale
   (0,005–0,010). È il residuo principale rimasto.

### Rimedio

- `play122/catalog.css`: due segnaposto (`.p122-search-space` dentro
  `#play87-search`, `.p122-tools-space` come primo figlio di `#play91-local`)
  che riservano l'altezza che i blocchi occuperanno, con valori per cinque
  fasce di larghezza.
- `play122/catalog-cls.js`: un `MutationObserver` accorcia il segnaposto
  della stessa quantità inserita, prima del disegno; a spazio esaurito il
  segnaposto viene rimosso. Si spegne dopo sei secondi. È inserito prima di
  `discover.js`, cioè prima delle inserzioni.
- La testata del catalogo nasce già con `play91-nav` e `play91-brand`:
  `classList.add` è idempotente, quindi lo script non cambia più nulla.
- Senza JavaScript i segnaposto sono nascosti da `<noscript>`: nessuno
  spazio vuoto per chi non esegue script.

Scartate, con prova: `:has()` in CSS (gli inserimenti arrivano in ordine
variabile, gli scatti tornavano 0,15–0,28), `ResizeObserver` (avvisa dopo il
disegno, 0,16–0,28), `min-height` sui contenitori (i figli interni si
muovono lo stesso).

## 2. Caricamento, cascata, risorse bloccanti, cache

Misure su `/local-video/catalogo.html`, Chromium headless, 5 carichi, mediana,
server locale senza rete.

| voce | prima | dopo |
|---|---|---|
| richieste | 64 | 63 |
| trasferito | 1 572 KB | 1 431 KB |
| FCP | 216 ms | **212 ms** |
| LCP | 216 ms | 212 ms |
| DOMContentLoaded | 407 ms | 524 ms |
| load | 524 ms | 567 ms |

Ripartizione dopo: immagini 20 richieste / 778 KB, fogli di stile 16 / 233 KB,
script 22 / 187 KB, documento 123 KB, font 2 / 79 KB, fetch 31 KB.

- Fogli di stile bloccanti: 15 prima, 16 dopo (si aggiunge `catalog.css`,
  1,0 KB). Script bloccanti nel `<head>`: uno solo, `session.js`.
- Il calo di byte e di immagini non è un risparmio: i segnaposto cambiano
  l'altezza iniziale della pagina e quindi quali immagini `loading="lazy"`
  entrano prima del `load`. A parità di scorrimento il totale è lo stesso.
- Il costo vero è **+117 ms di DOMContentLoaded**: lo script legge una volta
  la posizione del riferimento (`#play114Lead`, `.films`) quando il layout è
  ancora da calcolare, e quella lettura forza un passaggio in più. FCP e LCP
  non peggiorano. Alternative provate per togliere il costo (misura in
  `requestAnimationFrame`, misura pigra alla prima mutazione) hanno ridotto
  il costo ma hanno riaperto gli scatti: 0,12–0,18. Scelta: tenere il CLS.
- Cache: nessuna modifica. Gli asset restano serviti dal Worker Cloudflare
  con le intestazioni già configurate; Play122 aggiunge un foglio e uno
  script statici, quindi ereditano la stessa politica.
- CSS e script esistenti: **nessuno rimosso**. Non è stata dimostrata
  l'inutilità di alcun foglio o script, quindi restano tutti.

## 3. Ordine editoriale della Home

- Le fonti ufficiali (`#featuredLegal`, «Guarda gli anime») passano prima
  del player per file locali (`#direct`): la Home si legge come un sommario
  editoriale, gli strumenti di collaudo restano in fondo.
- Il riquadro in evidenza prende un titolo proprio, «In evidenza dal
  catalogo», invece del terzo «Guarda qui» della pagina.
- Nessun'altra modifica: temi, ricerca, filtri, player, PIN, catalogo e
  fonti ufficiali restano come sono.

Verifica: matrice Home 7 larghezze × 2 temi, 14 casi su 14 OK (fascia dentro
il viewport, controlli 44/44 px, navigazione 17–20 voci, contrasto 0,
nessun overflow); ponte `?q=` e ricerca del catalogo invariati.

## 4. Regressioni verificate

- Catalogo: 22 schede, 22 immagini, barra social98 104 px, 5 filtri su 5,
  39 bersagli (nessuno sotto 44 px salvo i segnalibri 40×40 già esistenti),
  un solo H1, nessun overflow, temi chiaro e scuro a 393 e 1366 px.
- Funzioni: ricerca «spring» 1 risultato, ordinamento A–Z, coda «La mia
  lista», serata su misura, segnalibro che torna allo stato iniziale.
- Test statici Play119, Play120, Play121, Play122: PASS.
- `/film/` (Play121) e Home Play120 non toccati.

## 5. Backup e rollback

- Backup del ramo precedente: `backup/film-serie-tv-pre-play122-20261219`
  (punta a `3cfa2e9`, Play121).
- Rollback completo: `git checkout staging/film-serie-tv-play120-editorial &&
  git reset --hard 3cfa2e9` oppure ripristino del ramo di backup.
- Rollback parziale: togliere le due righe di `play122` da
  `scripts/apply-play92-97.sh` e ricostruire; i file aggiunti restano
  innocui perché nessuna pagina li richiama.

## 6. File

| file | ruolo |
|---|---|
| `play122/catalog.css` | altezze riservate per la barra di ricerca e la fascia filtri |
| `play122/catalog-cls.js` | compensazione degli inserimenti prima del disegno |
| `play122/install.py` | segnaposto, collegamenti, testata, ordine della Home |
| `play122/static-test.py` | controlli statici |
| `play122/verify.py` | CLS, funzioni, temi, screenshot |
| `play122/perf.py` | richieste, byte, tempi, risorse bloccanti |
| `play122/screenshots/` | 12 immagini: catalogo, Home, `/film/` × desktop/mobile × chiaro/scuro |

## 7. Report Claude «Fonti legali da incorporare»

### Confronto con `play113/sources.json`

Il documento contiene 26 righe di contenuto (11 in italiano, 11 in inglese, 4 di
pubblico dominio) e 12 righe di identificativi. Il testo parla di 39 righe in un
foglio «Catalogo fonti incorporabili» che nel documento non c'è: le righe
presenti sono 38, tutte confrontate.

| esito | righe | cosa sono |
|---|---|---|
| integrate | 6 titoli, 7 raccolte | Holly e Benji (due playlist, una sola scheda), Fire Force stagione 1, Esplorazioni Pokémon ep. 1, Gundam SEED e SEED Destiny (due digest), Gundam SEED ECLIPSE |
| senza identificativo | 13 | Pokémon stagione 11 ep. 20, Archivio Luce, Pokémon stagioni 1 e Oro/Argento, Mewtwo contro Mew, Gundam SEED e Destiny serie, Gundam Wing e After War X, Gundam Build Real, Gundam Breaker Battlogue, The Final Test, Gundam SEED doppiato, Gundam 00, i tre film muti |
| escluse | 7 | VIZ Media, Muse Asia, Ani-One Asia, Char's Counterattack (bloccati in Italia), Pokémon 2 – La forza di uno (finestra chiusa), i cinque titoli Yamato senza raccolta, Nosferatu (protezione tedesca fino al 2029) |

Registro completo: `play122/sources122.json`, pubblicato su `/play122/sources122.json`.

### Verifica eseguita il 19/12/2026

Per ognuna delle sette raccolte: `oEmbed` pubblico (esistenza e permesso di
incorporamento) e pagina del video con `gl=IT`. Script: `play122/verify-sources.py`,
esito: `play122/sources-verifica.json`.

- Tutte e sette rispondono `200` a oEmbed: esistono e sono incorporabili.
- L'autore restituito è quello atteso (Yamato Animation, Il Canale Pokémon
  Italiano Ufficiale, GUNDAM CHANNEL INTL): canale del titolare confermato.
- La riproducibilità dall'Italia **non è verificabile da qui**: le richieste
  partono da un data center e YouTube risponde `LOGIN_REQUIRED` («accedi per
  confermare che non sei un robot»), non un blocco geografico. Le playlist non
  espongono `playabilityStatus`. Resta quindi il limite che il report stesso
  dichiara, e la riga di stato pubblicata sul catalogo lo dice apertamente.

### Nessun contenuto nuovo incorporato

La regola applicata è quella richiesta: si incorpora solo ciò che ha
identificativo, canale del titolare, permesso di incorporamento e
riproducibilità in Italia. Le 13 voci senza identificativo non possono
produrre un player, le 7 escluse non devono. Il tentativo di ricavare gli
identificativi mancanti dalle pagine dei canali (`@GundamInfo/playlists`,
`@PokemonUfficiale`) è stato bloccato da YouTube con una pagina di consenso,
quindi non ci sono ID nuovi da verificare. Il risultato utile di questo ciclo è
il registro: quando un identificativo arriva, la verifica è già scritta.

### Fonti nella Home editoriale

- Il catalogo mostra ora una riga di stato sopra le fonti, in italiano, inglese
  e spagnolo: data della verifica, sette raccolte su sei titoli, cosa resta da
  confermare e perché le altre diciannove voci non hanno un player.
- Nessun player è stato aggiunto: i sette esistenti restano identici, senza
  duplicati, e la seconda playlist di Holly e Benji resta una raccolta della
  stessa scheda.
- Nessun download, nessun riuso dei file: il player a facciata resta l'unico
  modo di guardare i contenuti.

## 8. Pubblicazione in produzione (19/12/2026)

Autorizzazione esplicita dell'utente al commit `b579057`. Merge su `main`
`44f6220` (merge --no-ff). Il deploy è partito da solo: **Cloudflare Workers
Builds** costruisce `main` con `scripts/deploy-release.sh`, che ricostruisce
l'albero dalla release RC12 verificata per sha256 e applica tutti i Play.
Nessuna credenziale Cloudflare è stata usata da questa sessione.

- Pubblicato osservato alle 22:59 UTC del 19/12/2026 su
  https://play.digirolamorocco.com
- Marcatori: `/play122/catalog.css` 200 (ETag `36d8b69adee428be2d55a433b20634c4`),
  `/play122/sources122.json` 200, Home con «In evidenza dal catalogo».
- Home 1440 e 393, chiaro e scuro: un H1, nessun overflow, nessun contenuto
  misto, zero errori in console.
- Catalogo 1366 in produzione: **CLS 0,0170**, riga di stato delle fonti,
  undici schede di fonte, sette player, nessun iframe prima del clic.
- Ricerca «spring»: 1 su 22. Ponte `?q=spring`: campo compilato e un risultato
  a 393 e 1366.
- Nessuna regressione grave: rollback non eseguito.
- Immagini di produzione: `play122/screenshots-live/`.

