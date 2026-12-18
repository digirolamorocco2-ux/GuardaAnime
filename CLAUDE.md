# CLAUDE.md — continuità Castle House Play / Film e Serie TV (per Claude, ChatGPT e altri agenti)

1. Fonte di verità: GitHub `digirolamorocco2-ux/GuardaAnime`, branch `staging/film-serie-tv-play104`. Mai fidarsi solo di allegati in chat.
2. Leggere per primo l'ultimo `play104/MASTER_CUMULATIVO_C*.txt` (oggi C31FST), poi `play104/README.md`, `play105/AUTH_AUDIT_C1.md`.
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
10. Play105 (C28): `play105/install.py` va dopo Play104 e prima di CSP99. Il link al portale sulle pagine secondarie è disattivato di default (`PLAY105_LINK_PAGINE=1` solo per prove).
11. Autenticazione = profili locali con PIN (`spazio27/session.js`). Non esiste login online: non crearlo né simularlo. Test reale: `play106/qa-c28/strumenti/auth_reale.py BASE CHROME [W H]`.
12. Prima di dichiarare risolto un problema di layout, misurare anche dopo lo scorrimento (`scroll_cover.py`) e su una pagina secondaria (`cls_pagina.py`), non solo la Home appena caricata.
13. CLS delle pagine secondarie (C29): confrontare la geometria con JS disattivato e attivo (`play106/qa-c29/strumenti/geometria.py`). Lo script inline rc14 inserisce il titolo (62 px) e trasforma il contenuto principale in modo diverso per ogni pagina: non usare riserve uniche per il contenuto.
14. C30: le riserve di layout valgono solo con `@media (scripting: enabled)`; senza JavaScript la barra statica deve restare navigabile. Le pagine di sezione sono marcate `data-p105-sezione="vista|extra"` da `play105/install.py`. Traccia per fotogramma: `play106/qa-c30/strumenti/trace_main.py`.
15. C31: per salti intermittenti su mobile ritardare preferences58.js (`play106/qa-c31/strumenti/freddo.py`): riproduce il primo caricamento a freddo. Una regola senza beneficio dimostrato va rimossa (vedi regola 9 C31).
16. C31-FST: CLS 1920 sulle pagine «vista» risolto con regola 11 (nascondere subito sezione rapida/filtri; paginazione invisibile 0,9 s con visibility). Per battere editorial.css (:is con un id) servono selettori con id: body:not(#p106-x). Misurare il contrasto delle schede con play106/qa-c31fst/strumenti/card_contrast.py in entrambi i temi.
