# CLAUDE.md — continuità Castle House Play / Film e Serie TV (per Claude, ChatGPT e altri agenti)

1. Fonte di verità: GitHub `digirolamorocco2-ux/GuardaAnime`, branch `staging/film-serie-tv-play104`. Mai fidarsi solo di allegati in chat.
2. Leggere per primo l'ultimo `play104/MASTER_CUMULATIVO_C*.txt` (oggi C26), poi `play104/README.md`, `play105/AUTH_AUDIT_C1.md`.
3. Regole: nessuna spesa, commit, push, workflow, merge o LIVE senza autorizzazione esplicita di Rocco. LIVE solo dopo tre
   aggiornamenti completamente collaudati nel browser reale. Non inventare risultati; non ripetere ricerche RC12 già fallite.
4. Test reali: costruire l'albero (RC12 + `scripts/apply-play92-97.sh`, oppure lo staging manuale di GitHub), servirlo con il Worker
   (`node --import tools/cf-stub.mjs tools/devserver.mjs <albero> 8787`) e lanciare:
   `QA_OUT=<cartella> python3 play106/mobile_qa.py http://127.0.0.1:8787` · `python3 tests/profile_recovery.py <albero>/public <chrome>` ·
   `python3 play101/browser-test.py http://127.0.0.1:8787`. Un server statico NON produce il DOM reale della Home.
5. Login: esistono solo profili PIN locali (`session27`/`gaStore27`). Non presentarli come login online; la richiesta ad
   accounts.google.com viene dall'SDK Chromecast. Nessun SSO tra play.digirolamorocco.com e digirolamorocco.com.
6. A fine ciclo: nuovo Master cumulativo append-only su questo branch, evidenze QA in `play106/qa-*`, patch e SHA-256.
7. Misura del CLS per larghezza (360/393/768/1280/1920, 3 caricamenti): `python3 play106/qa-c19/cls5.py http://127.0.0.1:8787/ 3`.
8. Tracciamento fotogramma per fotogramma: `python3 play106/qa-c23/trace.py <larghezza> <altezza>`; CLS a 7 larghezze: `play106/qa-c23/cls5.py`.
9. Layout shift con sorgente «null»: verificare gli pseudo-elementi (::before/::after) con getComputedStyle(el,"::before") prima e dopo JS; attribuzione DOM: `play106/qa-c26/attrib.py`.
