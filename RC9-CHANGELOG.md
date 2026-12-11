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
- Chromium mobile 390×844: 75 schede iniziali, nessun overflow, ricerca italiana, apertura scheda, reset filtri, genere e dialogo streaming; zero errori JavaScript.
- Archivio ZIP: 178 file; catalogo gzip verificato con 41.537 record e SHA-256 JSON 395be786fb2f98f1fca9e963911b9332110098a080e7e2569902bbc5641d1a41.

## Limiti
- Test live su Cloudflare non eseguito. Il runner blocca la navigazione localhost/file e non consente il collaudo di produzione.
- La riproduzione effettiva dei video esterni non è certificata.
- Questo changelog documenta le modifiche locali distribuite nel pacchetto RC9; l'intero ZIP binario non è stato caricato nella repository tramite il connettore.
- Nessuna spesa, nessun deploy, nessuna pubblicazione.