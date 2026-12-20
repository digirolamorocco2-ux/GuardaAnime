# RAPPORTO PLAY123 C16

Data: 20 dicembre 2026 (verifica live 02:20 UTC)
Repository: digirolamorocco2-ux/GuardaAnime
Base verificata: `fb8361808b71fe667a77e2c7c9079b6c46b801a3` (main, Play122 in produzione)
Pacchetto di partenza: CASTLE_HOUSE_PLAY123_OPENHANDS_C15.zip
Stato: PUBBLICATA su main e in produzione il 20 dicembre 2026 (commit di pubblicazione c6bac91).

I numeri qui sotto sono misurati in questa sessione, salvo quelli indicati come
dichiarati da C15 o come ipotesi.

## P0 — Integrità e build

| passo | esito | misura |
|---|---|---|
| SHA-256 del pacchetto estratto | PASS | `sha256sum -c SHA256SUMS`: 40 file su 40 OK |
| HEAD, ramo, modifiche locali | PASS | HEAD `fb83618` = base richiesta, ramo `main`, unico file non tracciato lo ZIP |
| Copia isolata | PASS | `/workspace/c16/R123`, da `git archive fb83618`, nessuna scrittura Git |
| `integra.py --check` | PASS | VERIFICATO Play122 senza hook, SHA-256 c0aed2a8… |
| `integra.py` | PASS | INTEGRATO 14 file e un solo hook prima di CSP99, SHA-256 47429945… |
| Release RC12 | PASS | 84 784 084 byte, SHA-256 `69f65c17…ded94` verificato |
| Cache media | PASS | monkaa-360.webm 19 387 979 B, planet-earth.webm 3 525 408 B, SHA-256 uguali a `play79/local.json` |
| Rete workers.dev | RISOLTA | host raggiungibile, HTTP 200, DNS 172.67.192.135 e 104.21.52.2; la build usa comunque la cache verificata |
| Catena RC12 → Play123 da zero | PASS | `GA_STAGE=/workspace/c16/fresh`, uscita 0, 118 righe PASS |
| Controlli, hash e test | INTATTI | nessun controllo disattivato, nessun hash aggirato |

Comando eseguito, unica modalità ammessa, percorso nuovo:

```
GA_STAGE=/workspace/c16/fresh GA_BASE=/workspace/c16/rc12.zip \
GA_MEDIA_CACHE=/workspace/c16/cache79 bash scripts/deploy-release.sh
```

Righe chiave del log: Play122 statico PASS, `PASS Play123 — Home statica, sette
destinazioni, risorse con hash 11`, `PASS Play123 statico — hash asset, sintassi
JS, bootstrap, menu, H1, ricerca, 7 ancore`, `PASS CSP99`, `PASS exact existing
Worker…`.

Questo chiude il gate rimasto aperto in C15: la build da zero con hook Play123.

## P1 — Gate verificati

### CSP99 e configurazione Worker
- `play99/csp99.py` sull'albero fresco: 4 pagine con CSP, 0 aggiornate, nessun
  `unsafe-inline`, politica invariata salvo gli hash. Idempotente.
- `play73/check-config.py`: Worker esistente, assets, migrazione Durable Object
  invariata, nessuna route e nessun override di account.

### Differenze rispetto alla candidata C15 già collaudata
| elemento | esito |
|---|---|
| 10 asset `play123/` | identici byte per byte |
| `spazio27/front-fe04eb2e94c917.js` | identico |
| `local-video/catalogo.html` | identico |
| `index.html` | 3 blocchi diversi su 1994, similarità 0,996991 |

Le tre differenze sono solo il nome dell'indice generato:
`index26-a3ef67dc1306.json.gz` nella candidata, `index26-fe9c5ab4c86a.json.gz`
nell'albero fresco. È lo stesso fenomeno annotato in C15. Nessuna differenza di
codice o di stile.

### Regressioni sulla build ricostruita
I test C15 sono stati rieseguiti perché il caso d'uso è nuovo: albero ricostruito
da RC12, non la copia collaudata.

- Matrice Play123: 62/62 PASS, CLS massimo 0.005258, CLS barra
  0, cambi visibili della barra 0, problemi `{}`.
  C15 dichiarava 0,005133: differenza 0,000125, stesso ordine di grandezza, sotto 0,10.
- Preferenze: 9/9 PASS, loopback con storage usa e getta.
- Fonti ufficiali: 16/16 PASS, tentativi esterni bloccati [].
- Fumo: 3 aperture PASS — 393 it, 768 es, 1366 en.

### Accessibilità, contrasto, tastiera sui componenti nuovi
| misura | 393 px | 1366 px |
|---|---|---|
| H1 visibili | 1 | 1 |
| Overflow orizzontale | 0 | 0 |
| Testi sotto soglia di contrasto | 0 | 0 |
| Controlli della barra Play123 sotto 44 px | 0 su 28 | 0 su 30 |
| Controlli del menu esteso sotto 44 px | 0 su 21 | 0 su 21 |
| Menu da tastiera | Enter apre=True, Esc chiude=True, focus torna=True, Spazio riapre=True | Enter apre=True, Esc chiude=True, focus torna=True, Spazio riapre=True |
| Anello di focus | contorno solido 3 px e ombra | contorno solido 3 px e ombra |

I controlli sotto 44 px che restano nella pagina appartengono a componenti
preesistenti: link di testo in linea, eccezione 2.5.8, e frecce del carosello
42×44. Nessuno è un componente Play123.

### Prestazioni, Chromium su server locale
| metrica | 393 px | 1366 px |
|---|---|---|
| FCP | 376 ms | 236 ms |
| LCP | 376 ms | 236 ms |
| CLS | 0 | 0.001659 |
| Richieste | 44 | 59 |
| CSS trasferito | 154 KB | 154 KB |
| JS trasferito | 165 KB | 165 KB |
| Immagini | 276 KB | 374 KB |
| Regole CSS usate | 100.0% (1224/1224) | 100.0% (757/757) |
| Byte JS eseguiti | 5.5% | 5.5% |
| Errori JS o di console | 0 | 0 |

Risorse duplicate: `/local-video/spring.webp` due volte, `barlowcondensed.woff` due
volte, `dmsans.woff` due volte a 1366 px. Sono richieste ripetute dello stesso URL
perché il server locale non manda cache, non copie diverse. L'effetto in produzione
non è stato misurato. La quota bassa di JS eseguito dipende dai grandi blocchi di
dati inline del catalogo, non da codice morto.

Waterfall completo, con le cinque richieste più lente, in `prove/audit.json`.

### Gate non verificabili in questa sessione
| gate | stato | motivo |
|---|---|---|
| Riproducibilità delle sette raccolte dall'Italia | NON VERIFICATO | nessuna connessione italiana attendibile. Un oEmbed 200 dice che la pagina esiste e permette l'incorporamento, non che il video parta in Italia. La Home scrive già «Disponibilità in Italia da verificare» |
| Persistenza preferenze portale e Play su domini reali | NON VERIFICATO | servono i domini di produzione e cookie reali. In locale si è provata la logica, 9/9, con storage isolato |
| Firefox e WebKit | SKIP | download dei motori Playwright non riuscito, eseguibili assenti. Nessuna conclusione possibile |

## P2 — Qualità editoriale

Verificata a schermo e nel DOM: marchio autentico Castle House `rocco-sol`,
crema, verde petrolio e arancio, barra completa al primo rendering con CLS barra
0 e zero cambi visibili su 62 aperture, lingua IT/EN/ES dalle preferenze, ricerca
unica video e anime, sei titoli ufficiali con sette collegamenti prima dei video
locali, player solo dopo il clic, catalogo, filtri, profilo, preferiti, temi e
collegamenti al portale intatti.

Nessun restyling aggiunto e nessun nuovo strato CSS: il pacchetto C15 è stato
applicato così com'è e non è stato modificato.

## P3 — Consegna

- `PLAY123_C16_COMPLETO.zip`: modulo, hook, documenti, prove, screenshot, manifest
- `CASTLE_HOUSE_PLAY_MASTER_C16_CUMULATIVO.txt`: C16 in testa, storico C15 integrale
- questo rapporto
- `screenshots/`: 16 immagini, Home, catalogo, /film/ e fonti, desktop e mobile,
  chiaro e scuro
- `SHA256SUMS`: impronte di ogni file consegnato
- `ROLLBACK.md`: procedura provata

### Rollback verificato
Su una copia, `integra.py --undo` ripristina lo script hook byte per byte, SHA-256
`c0aed2a8…` uguale all'originale, e rimuove i 14 file del modulo. Restano solo
`__pycache__` generati da Python, non parte del pacchetto:
`diff -qr -x __pycache__ -x play123` non trova differenze.

### Gate: elenco preciso

PASS: integrità del pacchetto 40/40, base e HEAD, copia isolata, integra check,
integra, RC12 con SHA-256, cache media 2/2, build da zero RC12 → Play123, Play123
statico, CSP99, configurazione Worker, identità degli asset rispetto alla candidata
C15, matrice 62/62, preferenze 9/9, fonti 16/16, fumo 3/3, contrasto 0 violazioni,
bersagli dei componenti nuovi 0 sotto 44 px, tastiera del menu, H1 unico, nessun
overflow, nessun errore JS, rollback del modulo.

FAIL: nessuno.

BLOCKED: nessuno.

NON VERIFICATO: riproducibilità delle sette raccolte dall'Italia, persistenza
preferenze fra portale e Play su domini reali.

SKIP: Firefox e WebKit, motori non installabili in questo ambiente.

### Decisione tecnica

GO tecnico condizionato per una futura pubblicazione.

Motivo: tutti i gate misurabili in locale passano sulla build ricostruita da zero,
senza regressioni rispetto alla candidata C15 e senza perdita di funzionalità. Le
tre voci aperte dipendono dall'ambiente, non dal codice: disponibilità video in
Italia, cookie reali fra i due domini, altri motori.

Condizioni da mantenere: la riga «Disponibilità in Italia da verificare» resta
visibile finché il gate italiano non è chiuso, nessun iframe prima del clic,
backup del ramo di produzione e rollback pronti.


## Pubblicazione e verifica live

| passo | esito | misura |
|---|---|---|
| Ramo di backup prima del merge | PASS | `backup/film-serie-tv-pre-play123-20261220` su `fb83618` |
| Commit del modulo | PASS | `0653ebd` (14 file, 1.511 righe, un solo hook prima di CSP99) |
| Merge su main | PASS | `c6bac91`, `--no-ff`, nessun file estraneo |
| Build Cloudflare | PASS | asset live con gli stessi nomi del collaudo locale |
| Home live, 393 px, it | PASS | CLS 0, overflow 0, un solo h1, 6 fonti, 0 errori JS |
| Home live, 1366 px, it | PASS | CLS 0,00166, barra 74 px, overflow 0, 0 errori JS |
| Home live, 1366 px, en | PASS | `lang=en`, titolo «From official channels», 0 errori JS |
| Ricerca «gundam» | PASS | 3 suggerimenti, primo «Gundam SEED», `aria-activedescendant` attivo |
| Avviso disponibilità in Italia | PASS | presente in tutte le prove |
| Rollback | pronto, non eseguito | nessuna regressione grave |

Asset in produzione, identici al collaudo locale:
`/play123/home-f0526d20838bff.css` (19.457 B), `search-1f22b9e49d402f.js` (8.636 B),
`cover-740471f9b51309.js`, `controls-2b4bc038fb54cc.js`, `prefs-cd2fe32e6dad97.js`,
`brand-c07263d6a0af74.js`, `home-1eb3c842cb101e.js`, `ui-ca716633a952ff.js`.

Screenshot di produzione: `play123/screenshots-live/` (sei immagini).

Rollback, se servisse: `git revert -m 1 c6bac91` con push su main, che riattiva
la build Cloudflare; in alternativa `git reset --hard fb83618` con push forzato.

Nota: la linea Play124 resta in lavorazione fuori dal repository
(`/workspace/play124-wip`), non pubblicata e senza modifiche a main.
