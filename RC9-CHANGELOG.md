# RC9 — Professional Discovery Experience

Data: 11 dicembre 2026

## Interventi preparati sui sorgenti RC8
- Tema cinematografico professionale con palette scura predefinita e tema chiaro alternativo.
- Migliorata la presentazione delle copertine: proporzione 2:3, ritaglio coerente, caricamento differito, fallback e layout responsive.
- Ricerca locale estesa a titoli, alias, generi e sinossi disponibili.
- Schede dei record locali aperte immediatamente usando i metadati inclusi, senza chiamata remota obbligatoria.
- Corretto il pulsante che richiamava un vecchio modal non presente.
- Aggiornato il test mobile per la scheda dedicata attuale.

## Verifiche eseguite
- Node --check: worker.mjs, anime-pages.mjs, one-piece.mjs e functions/api/catalog.js superati.
- Chromium mobile 390×844: test_mobile.py superato; 75 schede iniziali, ricerca italiana, apertura scheda, reset filtri, 77 risultati locali con 24 per pagina, filtro genere, dialogo streaming, nessun overflow e zero errori JavaScript.
- Chromium desktop 1440×1000: importati 64 record Dragon Ball dal dataset autentico in un test isolato; ricerca e apertura della scheda Dragon Ball riuscite, nessun overflow e zero errori JavaScript.
- Archivio ZIP: 178 file; catalogo gzip verificato con 41.537 record e SHA-256 JSON 395be786fb2f98f1fca9e963911b9332110098a080e7e2569902bbc5641d1a41.

## Limiti
- test_release.py non è stato completato: il runner blocca localhost e file con ERR_BLOCKED_BY_ADMINISTRATOR. Test automatico di preproduzione non certificato.
- test_persistence.py non è stato completato per il blocco del protocollo file; test_import.py contiene un'asserzione legata a una precedente esposizione delle variabili JS.
- Test live su Cloudflare non eseguito. La riproduzione effettiva dei video esterni non è certificata.
- Il pacchetto RC9 completo è stato creato localmente ma non caricato integralmente nella repository tramite il connettore; GitHub contiene README, roadmap e changelog.
- Nessuna spesa, nessun deploy, nessuna pubblicazione.