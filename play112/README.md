# Play112 — contenuto statico subito, CLS < 0.1

## Cosa c'è
- `install.py`: inserisce `.drPrefs58Slot` (slot preferenze con altezza riservata, 52 px) nelle
  pagine che caricano `preferences58.js`, così la nav non cresce più dopo il primo paint.
- `static-test.py`: verifica un solo slot per pagina e le regole su header/nav.
- `cls-audit.py`: misura CLS, overflow orizzontale, `swap` (altezze di header/main/footer cambiate
  tra primo paint e pagina assestata) e il maggiore shift con i nodi sorgente.
  Uso: `python3 play112/cls-audit.py <url> [run] [larghezza altezza]`.
- `offline-build.sh` + `offline-curl-stub.sh`: build di staging **senza rete** verso gli host media.
  Copia il repo in /tmp/ga-repo, disattiva solo i controlli size/sha256 dei .webm e usa lo stub
  come `curl`. Serve solo a misurare il layout in locale: NON fa parte della pipeline di deploy e
  i video prodotti non sono validi.
- Aggancio in `scripts/apply-play92-97.sh` prima di `play99/csp99.py`.

## Stato
Applicato: slot preferenze riservato, `video{aspect-ratio:16/9}` sul template `local18`, form di
ricerca del catalogo visibile da subito.

Misure (build statica, 3 run, massimo, prima -> dopo): home 768 0.302 -> 0.208, 1280 0.136 -> 0.086;
episodi 1280 0.291 -> 0.258; bunny 1280 0.235 -> 0.137; catalogo 1920 0.123 -> 0.095.

## Da fare
1. Pagine di sezione rc14 (`/anime/`, `/cinema/`, `/serie-tv/`, `/novita/`, `/prossimamente/`,
   `/calendario/`, `/preferiti/`, `/profilo/`): servono l'HTML della home e lo sostituiscono via JS
   (`swap=True`, CLS 0.9-2.3). Vanno generate statiche come `/guarda/` e `/serie-locali/`.
2. Template player a 768: riserve per il contenuto sopra il video (titolo, azioni, rail).
3. `.s98-bar` (episodi), raccolte del catalogo, cambio vista della home a ~636 ms.
4. Overflow orizzontale del catalogo a 768/1280.
