# Play112 — contenuto statico subito, CLS < 0.1 (WORK IN PROGRESS)

Stato: ambiente di sviluppo preparato, nessuna correzione CLS ancora applicata.

- `offline-build.sh <repo> <stage>`: build di staging senza rete verso gli host media
  (wikimedia/blender/archive.org irraggiungibili dalla sandbox). Copia il repo in /tmp/ga-repo,
  disattiva solo i controlli size/sha256 dei .webm e usa `offline-curl-stub.sh` come `curl`.
  Solo per misure di layout locali: NON fa parte della pipeline di deploy.
- Da fare: `install.py` idempotente + `static-test.py` + `cls-audit.py` (swap/CLS), aggancio in
  `scripts/apply-play92-97.sh` prima di `play99/csp99.py`; pagine di sezione rc14 statiche,
  riserve template player a 768, fix .s98-bar/catalogo/home.
