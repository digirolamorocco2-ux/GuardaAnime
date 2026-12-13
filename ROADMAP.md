# GuardaAnime · Roadmap del 12 dicembre 2026

Il primo obiettivo è trovare rapidamente qualcosa da vedere. Per ogni titolo bisogna distinguere il video ospitato, il link al distributore e la sola scheda. Le tappe future sono proposte, senza scadenze o spese approvate.

## Percorso di sviluppo aggiornato · 12 dicembre

| Priorità | Area | Intervento | Verifica |
|---|---|---|---|
| 1 | Profili e accesso | Sei profili sul browser, Ospite, PIN, blocco fra schede, copie cifrate | RC27 e RC27.1 pubblicate. Mantenere separati cataloghi, segnalibri e cronologie |
| 2 | Home | Dati corretti già nel primo HTML, copertina interattiva, animazione ridotta, caratteri più piccoli da scaricare | Confrontare caricamento e stabilità del layout su telefono e desktop a ogni modifica |
| 3 | Catalogo locale | Aggiungere i capitoli 21–27 di Pepper & Carrot in sei lingue | Controllare le 396 immagini, le attribuzioni e le 42 combinazioni di capitolo e lingua |
| 4 | Lettura | Cerca, salva, filtra e riprendi. Modalità Solo tavola e selettore pagina | Passare dalla home al capitolo, cambiare lingua, tornare all’indice filtrato e aprire la versione animata del capitolo 6 |
| 5 | Divertimento | Durata e atmosfera personali, scaletta riordinabile, cinque traguardi | Verificare che un cambio profilo separi progressi e programmi. Lasciare manuale il passaggio al prossimo titolo |
| 6 | Player | Stato, tempo trascorso, buffer e recupero dopo errori. Gestire anche i server che inviano il file intero | Provare ripresa, salti, interruzione e fine video. Controllare il comportamento HTTP sul dispositivo reale |
| 7 | Performance | Ridurre il lavoro iniziale del browser e la memoria usata dai profili. Conservare il caricamento su richiesta | Misurare separatamente primo contenuto, immagine principale, comandi e fine inizializzazione |
| 8 | Prossimi contenuti | Verificare i diritti dei capitoli dal 28 e di nuove opere animate. Ampliare i link ufficiali per lingua e regione | Pubblicare solo dopo verifica di fonte, licenza, lingua e funzionamento |

### Tre direzioni per la prossima versione

1. **Catalogo locale** — nuovi corti con diritti di distribuzione, altri capitoli e raccolte per durata.
2. **Lettura e continuità** — anteprime leggere, modalità a scorrimento e ritorno al punto preciso nella pagina.
3. **Account facoltativo** — progettare prima un servizio lato server, il recupero verificato e le regole di cancellazione. Per ora profili e accesso sono locali.

Le verifiche in Chromium con larghezza da smartphone sono simulazioni. Il collaudo sul Redmi Note 9 Pro e su Safari iOS resta separato. Per le prestazioni indicare sempre il contesto della misura.

## RC19 · Catalogo e navigazione

| Area | Risultato della build | Verifica |
|---|---|---|
| Video locali | 13 video, tra cui tutti e tre gli episodi di Caminandes | Avvio, avanzamento, ripresa, riavvio e crediti |
| Episodi | 30 serie, 3.636 schede e 23 link ufficiali già presenti | Ricerca per numero e titolo, cambio serie, intervalli, visti e ritorno |
| Scoperta | Sorprendimi per atmosfera e tempo, con priorità ai video ancora da vedere | Nessuna ripetizione prima di esaurire il gruppo scelto |
| Navigazione | Menu Guarda, Scopri e La tua area. Cinema e Serie TV usano i formati del catalogo di animazione | Apertura diretta, ricarica, tasto indietro e chiusura del menu |
| Ricerca | Titoli italiani e alternativi, video locali, filtri comprimibili, ordinamento, accesso alle guide | Frieren, Caminandes e combinazione fantascienza, film e voto minimo |
| Profilo | Nome, copertina, iniziali, preferiti, La mia lista, visti e ripresa | Persistenza sullo stesso browser |
| Home | Tre schede delle fonti ufficiali e locandine scorrevoli per le serie | Selezione episodio, apertura player e scorrimento su desktop e mobile |
| Player | Salti di 10 s, velocità, modalità Cinema, gestione Range e recupero tramite file intero | Controlli Chromium e risposte simulate 206 e 416 |

La RC18 resta il punto di ripristino sul ramo backup/rc18-8313f09. Verificare sempre la versione del Worker pubblico dopo ogni aggiornamento.

## Prossime tappe proposte

| Priorità | Tappa | Criterio di completamento |
|---|---|---|
| 1 | RC20 · Affidabilità della visione | Provare richieste parziali, salti in avanti e ripresa sotto rete lenta. Verificare su Redmi Note 9 Pro e su un secondo browser. Controllare i 23 link dall’Italia e segnalare restrizioni o scadenze. |
| 2 | RC21 · Titoli e stagioni | Controllare alias italiani, copertine mancanti e ordinamento delle saghe. Riconciliare la numerazione di One Piece con le fonti e separare speciali, stagioni e titoli mancanti. |
| 3 | RC22 · Altri video autorizzati | Privilegiare animazione giapponese e indipendente. Aggiungere solo film con fonte, licenza verificata, attribuzione, lingua e prova audio/video. Valutare sottotitoli italiani autorizzati. |
| 4 | RC23 · Raccolta personale | Liste personalizzate ed esportazione dei progressi con importazione verificata, senza cancellare preferiti o cronologia. |
| 5 | RC24 · Cinema e serie oltre l’animazione | Aggiungere fonti distinte per film e serie non anime, con generi, cast, stagioni e disponibilità. Integrare la ricerca soltanto con dati e diritti verificati. |

## Criteri per ogni pubblicazione

- Conservare una versione ripristinabile e confrontare il catalogo con quello in produzione.
- Eseguire i test di navigazione, filtri, player e progressi da 320 a 1440 px. Distinguere le simulazioni dai test su dispositivi fisici.
- Verificare sul sito pubblico Home, Catalogo, Video, Episodi, Cinema, Serie TV, Profilo e le nuove risorse.
- Evitare servizi a pagamento e pubblicazioni prive di autorizzazione.

## Storico

RC9–RC12 hanno introdotto ricerca, franchise, riproduzione e controlli di qualità. RC13–RC16 hanno migliorato navigazione, sezioni e importazione delle schede episodio. RC17 ha portato i video a sei e le guide a trenta serie. RC18 ha introdotto il tema Cinema.

## Aggiornamento RC19 · Visione e raccolte personali

- La guida salva le serie seguite e consente di ripartire dalla prima scheda ancora da vedere. I visti sono manuali per gli episodi esterni. L’opzione anti-spoiler nella guida nasconde i titoli non visti.
- Per gli episodi Yamato indicizzati, il player YouTube si apre nella guida su richiesta. Il link originale resta disponibile anche se il canale limita la riproduzione incorporata.
- Nei video locali i filtri di durata e atmosfera si combinano con ricerca, lista, stato e ordinamento. Il ritorno dal player conserva la selezione.
- Il player mostra il tempo residuo alla velocità scelta, la lista e un invito a proseguire o rivedere il video. Nessuna riproduzione automatica del successivo.

## Opzioni di sviluppo per il prossimo ciclo

1. **Catalogo giapponese**. Verificare nuovi corti e serie giapponesi, recuperare permessi scritti o licenze esplicite e provare i link ufficiali dall’Italia. Tenere separati i contenuti ospitati dai collegamenti.
2. **Accessibilità del player**. Aggiungere sottotitoli italiani autorizzati, preferenze per dimensioni e contrasto e controlli su telefono fisico, connessioni lente e secondo browser.
3. **Profilo portatile**. Esportare preferiti, lista, serie seguite e progressi in un file locale. Mostrare un’anteprima prima di importare e preservare i dati esistenti.

## RC20 · Tema e affidabilità dei dati

Il tema e la navigazione sono stati anticipati rispetto alla roadmap iniziale. Il collaudo su dispositivo fisico e su un secondo browser rimane da eseguire.

| Direzione successiva | Primo risultato da verificare |
|---|---|
| 1 · Catalogo giapponese | Nuovi episodi con provenienza, permessi, durata e disponibilità in Italia verificati. |
| 2 · Player | Sottotitoli italiani autorizzati, resa su reti lente e prova Android fisica. |
| 3 · Database e ricerca | Titoli italiani verificati, deduplicazione delle stagioni e suggerimenti per personaggi, studi e autori. |
| 4 · Schede e saghe | Ordine di visione, spin-off, speciali e collegamenti tra stagioni senza anticipazioni. |
| 5 · Profilo | Esportazione e ripristino dei progressi con controllo dei duplicati e anteprima. |
| 6 · Scoperta | Serata a tema con più corti entro il tempo disponibile e proposte basate sui gusti salvati sul dispositivo. |
| 7 · Interfaccia | Tema giorno completo, accessibilità da tastiera, contrasto e controlli da telecomando. |

## Dopo RC21

1. Priorità al catalogo locale. Documentare i diritti di ogni nuova opera, traduzione e colonna sonora prima della pubblicazione.
2. Revisionare le tracce con madrelingua, ampliare le descrizioni delle scene e collaudare un Redmi fisico.
3. Per la verifica email servono un mittente autorizzato e un servizio transazionale. Prevedere codici monouso con scadenza, limiti ai tentativi, cancellazione e consenso marketing separato.
4. Aggiungere importazione sicura del backup e raccolte condivisibili su richiesta.

## Dopo RC22

- Altri episodi animati locali con permessi di distribuzione documentati e crediti.
- Revisione linguistica, guida completa dei cartelli giapponesi, supporto per lettori di schermo.
- Verifica email dopo la configurazione di un mittente autorizzato. Test su dispositivi Android fisici.

## Dopo RC23

- Mantenere separati i contenuti originali di Digirolamorocco.
- Proseguire con capitoli e corti distribuibili, distinguendo lettura locale, video ospitati ed episodi disponibili tramite servizi esterni.
- Ampliare i link verificati oltre il primo episodio. Rivedere periodicamente la disponibilità regionale.

## Dopo RC24

1. Aggiungere altri capitoli locali in sei lingue dopo controllo di licenze, traduzioni e attribuzioni. Cercare nuove serie animate distribuibili.
2. Verificare episodio per episodio la destinazione italiana di altre stagioni, iniziando da Jujutsu Kaisen e Spy × Family. Distinguere le lingue dei video da quelle delle pagine.
3. Ampliare le trame originali italiane e le schede personaggio. Raggruppare le stagioni senza perdere i preferiti.
4. Alleggerire la ricerca su telefoni con poca memoria e misurare i tempi a catalogo appena installato.

## Dopo RC25

- Proseguire la raccolta dei capitoli dal 17, verificando le sei traduzioni e le attribuzioni.
- Cercare altre serie animate distribuibili con licenza esplicita, dando priorità alle opere giapponesi.
- Ampliare le guide ufficiali di Demon Slayer e Chainsaw Man, verificando numerazione e varianti linguistiche.

## Dopo RC26

- Valutare nuove serie animate con distribuzione autorizzata, poi proseguire con i capitoli di Pepper & Carrot dal 21.
- Ampliare le guide ufficiali di Naruto e My Hero Academia. Controllare numerazione, regioni e lingue disponibili.
- Misurare i tempi su rete mobile e valutare un Web Worker per evitare pause durante la digitazione immediata.

## RC27 · Profilo e accesso locale

- Verificare su dispositivi condivisi il blocco, il cambio profilo e il ripristino protetto.
- Ampliare le proposte per il tempo disponibile e le preferenze personali.
- Valutare strumenti di gestione dei profili secondari e cancellazione selettiva dei dati.

## RC27.2 e RC27.3 · Risultati del collaudo

- Verificati in locale i 23 capitoli, il passaggio dal capitolo 6 al corto e il ritorno, le lingue dei tre nuovi capitoli, i filtri e la ripresa della lettura.
- Controllato il riordino della scaletta a 320, 390 e 1366 pixel. Il prossimo corto si avvia solo su richiesta.
- Controllati il ripristino da interruzione, la selezione del punto di riproduzione e i timer a 5, 15 e 30 minuti. Rimane da completare una prova video ininterrotta di 30 minuti in un ambiente stabile.
- Il prossimo ampliamento del catalogo richiede verifica della fonte e dei diritti per ogni nuova opera. Il conteggio dei fumetti va mantenuto separato da quello dei corti.

## Navigazione e lettura · RC28

1. Aprire Plunderer e Fire Force in una pagina dedicata e conservare la posizione della home al ritorno.
2. Verificare su desktop e telefono la visibilità del player, il ritorno alla selezione e il collegamento al distributore.
3. Controllare le azioni da tastiera, il menu su schermi bassi e i percorsi tra serie, guida e catalogo.
4. Ridurre le ripetizioni nelle schede. Rendere modificabile la fila dei contenuti da riprendere.
5. Collaudare prestazioni iniziali e blocco dopo la pausa video. Tenere separati i dati del browser e le funzioni che richiedono un account remoto.

### RC28.1
Menu nella pagina e gestione reversibile di Riprendi. Riferimenti consultati per le scelte di navigazione e le liste

- [W3C · Visibilità dei controlli raggiunti con la tastiera](https://www.w3.org/WAI/WCAG22/Techniques/failures/F110)
- [Netflix · Gestire Continua a guardare](https://help.netflix.com/en/node/115312/)
- [Crunchyroll · Watchlist e Crunchylist](https://help.crunchyroll.com/hc/en-us/articles/18184740052628-How-do-I-add-shows-to-my-Watchlist-Crunchylist)

Prossima priorità. Rendere la home indipendente dall’indice completo per diminuire il costo del ritorno dal player e conservare l’accesso a tutte le schede in ricerca.

### RC28.2
La home ora usa una selezione di 51 schede. L’indice completo si apre su richiesta e viene letto a blocchi. Verificare su Cloudflare il passaggio da Plunderer alla stessa posizione della home, la ricerca con cache vuota e la navigazione su smartphone in orizzontale.

### RC28.3
Le serie con link ufficiali sono raccolte in una pagina con filtri. YouTube viene caricato solo dopo la scelta dell’utente. Il pulsante di condivisione copia un collegamento senza avvio automatico.

- [Parametri del player YouTube e preferenze dei sottotitoli](https://developers.google.com/youtube/player_parameters)
- [web.dev · Caricamento dei componenti esterni](https://web.dev/articles/efficiently-load-third-party-javascript)

### RC28.4 e controlli successivi

1. Ricontrollare la riproduzione effettiva di Plunderer su dispositivo fisico in Italia. Mantenere sempre visibile Apri su YouTube e la possibilità di scollegare il player.
2. Portare il catalogo locale oltre 27 capitoli solo dopo aver verificato le attribuzioni, le pagine e la disponibilità in ciascuna lingua. Valutare nuove serie animate con distribuzione autorizzata.
3. Proseguire con ricerca e navigazione su reti lente, misurando anche il tempo di risposta della prima ricerca e il consumo di memoria.
4. Ampliare i test di accessibilità con tastiera, ingrandimento, lettori di schermo e orientamento orizzontale.

### RC28.5
Il filtro conserva il titolo inserito durante il caricamento. Ripetere la prova a ogni modifica dei percorsi di navigazione con cache vuota, digitando prima dell’arrivo dello script. Verificare anche la selezione della piattaforma e la possibilità di azzerare il filtro.

## RC29 · Film dal vero e archivio diritti · 12 dicembre 2026

### Priorità per l’ora di lavoro, 21:56–22:56 italiane

1. **Diritti e fonti — implementato nel codice.** Conservare le 12 schede storiche. Sospendere la proiezione di *L’arrivo del treno a La Ciotat* finché le indicazioni discordanti sulla specifica copia non sono chiarite. Escludere video e anteprima dalla distribuzione del titolo sospeso. Per le altre 11 copie, associare nome e impronta SHA-256 all’elenco controllato. Limitare a 15 MB le copie remote. Se l’impronta differisce, bloccare il player.
2. **Accesso del proprietario — implementato nel codice.** Aprire Archivio diritti sotto la griglia, selezionare il file chiave personale e scaricare il registro o la singola scheda. Richiudere con Blocca, dopo dieci minuti o all’uscita. Conservare separatamente chiave e ZIP. Le fonti pubbliche restano consultabili. Nessun contratto privato acquisito.
3. **Navigazione — implementata nel codice.** Provare il filtro Sul sito, gli ordinamenti per anno, titolo e durata, Azzera filtri e Prossimo corto. Il pulsante passa al successivo film locale nei risultati correnti. Nessun avvio remoto automatico.
4. **Collaudo pubblico — da confermare sulla distribuzione.** Annotare conteggio locale, avvio effettivo, cambi di titolo, chiusura e gestione degli errori. Controllare archivio bloccato, schermo stretto, tastiera e orizzontale. Confrontare 4 e 5 copie confermate. Ripetere con una copia alterata e con rete assente. Controllare le eventuali copie locali mancanti senza cambiare le impronte.
5. **Fine sessione.** Aggiornare questo elenco e MASTER.txt con prove riuscite, problemi residui e orario. Non confondere commit, distribuzione e verifica sul dispositivo.

### Prossimi inserimenti

- Privilegiare film non violenti di famiglia, musica, viaggio e commedia. Verificare integralmente contenuto e versione proposta, compresi restauri, audio, sottotitoli e anteprime. Documentare la fonte, condizioni, territori e scadenza prima di ogni pubblicazione.
- Aggiungere i nuovi riferimenti al registro cifrato senza inserire la chiave nel codice. Prevedere un controllo delle scadenze se saranno disponibili contratti a termine.
- Completare la revisione editoriale dei corti storici finora controllati a campione. Ripetere i test su Android fisico, anche su rete mobile.

### RC29.1 · Archivio del proprietario

- Confermata la presenza online dell’archivio bloccato alle 22:00. In assenza della chiave appare il selettore del file. Il test di decrittazione è locale.
- Aggiunti nel codice un indice ricercabile senza avviare i film, i download singoli, un registro HTML stampabile e un PDF di 13 pagine. Il PDF è cifrato separatamente e viene richiesto solo al clic.
- Controllare sul sito /film/#archivio, l’assenza di pulsanti di esportazione prima dello sblocco e il ritorno al catalogo. Non digitare o trasmettere la chiave durante il collaudo pubblico.

### RC29.2 · Prove sul sito e prossimi controlli

Il 12 dicembre alle 22:06 italiane il sito con RC29 ha mostrato 12 schede, 11 copie locali riproducibili e 1 sospesa. Per tutti gli 11 video sono stati osservati avanzamento del tempo e disponibilità di fotogrammi in Chrome desktop. Verificati chiusura, cambio titolo, ordinamento breve, ricerca senza accenti e filtro locale. La verifica di avvio è distinta dalla visione integrale.

- **Player.** Mostrare l’attesa di rete, consentire di riprovare, proporre Rivedi solo alla fine e indicare il nome del prossimo film nei risultati. Il primo corto segue i filtri. Testare la riproduzione fino al termine e il riavvio.
- **Accessibilità.** Controllare da tastiera la chiusura e il ritorno alla scheda. Confermare il contrasto della ricerca, il titolo a due righe e il passaggio verticale/orizzontale su telefono.
- **Documenti.** Conservare il PDF cifrato di RC29.1 e la chiave separata. Il link diretto /film/#archivio deve aprire la sezione senza sbloccarla.

#### Candidati da valutare, esclusi dal catalogo attivo

| Opera | Interesse per il catalogo | Controllo mancante |
| --- | --- | --- |
| [Assiettes tournantes](https://commons.wikimedia.org/w/index.php?oldid=1067092239) | Spettacolo, 1896 | Esaminare tutto il film e controllare la traccia sonora. |
| [Partie d’écarté](https://commons.wikimedia.org/w/index.php?oldid=1000741877) | Vita quotidiana, 1896 | Verificare che questa edizione non contenga aggiunte e che sia adatta al pubblico previsto. |
| [Viaggio in Italia](https://commons.wikimedia.org/wiki/File:Visual_tour_of_Italy-_Milan,_Venice_and_visit_with_Pope_Leo_XIII,_Summer_1896.webm) | Milano e Venezia | La fonte cita sonoro aggiunto. Cercare copie mute distinte e controllare i singoli spezzoni prima di procedere. |

Nessuna di queste segnalazioni autorizza in automatico una nuova proiezione.

## RC30 · Film in home e direzione artistica di Digirolamo Rocco

- **Trovare i film.** Fascia Film dal vero in home e Cinema, sei generi con filtro esplicito, orari locali per le città e rimandi a mappe e guide turistiche. Le schede sospese restano escluse dalle proposte.
- **Scegliere.** Suggerimenti basati su tema, titolo, tempo disponibile e voti della sessione. Fino a tre corti, un quiz facoltativo per titolo e domande originali. La guida non usa un servizio generativo esterno.
- **Guardare.** Player con cornice blu notte, firma DR, controlli nativi, salti di dieci secondi, velocità, scorciatoie J K L C F, schermo intero, finestra mobile e trasmissione nei browser compatibili. Il comando CC mostra una descrizione introduttiva della scena in italiano. Nessuna trascrizione di dialoghi per questi corti muti.
- **Riprendere.** Continua nella pagina e, se si sceglie il salvataggio, nella stessa sessione del browser. Verificare revoca, Dimentica, ricaricamento e isolamento dei profili.
- **Privacy.** Cookie e privacy, Solo necessari, Salva scelta, termini e diritti. Prima di dichiarare la conformità completa, verificare i flussi delle altre pagine, i contatti del titolare, i tempi di conservazione dei fornitori e le basi giuridiche.
- **Sala con amici.** Invito di un’ora per otto connessioni, reazioni e invio facoltativo del punto di visione. Testare tra due schede, uscita e mancato avvio automatico. Evitare identificativi di profilo e messaggi liberi.

## RC30.2 · Cinema di Digirolamo Rocco

- La sala RC30.1 ha superato la prova su due schede online. Invito, applausi, proposta al secondo 4, avvio volontario e uscita verificati.
- Aggiunta «Una partita a carte» di Louis Lumière nel genere Vita quotidiana. La copia muta ha cinque descrizioni italiane sincronizzate oltre al titolo. Estendere questo lavoro agli altri corti dopo la visione.
- 13 schede nel registro cifrato, 12 copie ammesse e una sospesa. Per «Assiettes tournantes» verificare la colonna sonora prima di qualunque distribuzione della copia sonora.
- Prossimo collaudo su Redmi Note 9 Pro e televisore compatibile. Controllare i comandi in orizzontale, la leggibilità dei sottotitoli e il ritorno dal Cast.

## RC31 · Schede interattive

Il 12 dicembre sono visibili in produzione 12 corti in sette generi. Verificata la traccia descrittiva di Una partita a carte durante la visione. La scheda RC31 separa la regia dalla direzione artistica, affianca informazioni e video sugli schermi ampi e porta avanti le scelte di visione. Sulle schede anime con dati sufficienti provare tempo disponibile, salto a dati e fonti e ordinamento dei titoli collegati. I collegamenti esterni restano separati dalla disponibilità interna.

## RC32 · Ultimi aggiunti e player

Il filtro /film/?ordine=recenti#count mostra per primi gli ultimi inserimenti. Quattro copie mute del 1896 hanno superato i controlli locali su formato e integrità. Verificare online la presenza dei 16 video ammessi e la sospensione del diciassettesimo titolo. Il player esterno apre la copia già scelta in una scheda del browser, mentre Video su Wikimedia apre il file ospitato dal fornitore. I collegamenti di visione richiedono almeno cinque copie confermate. La fonte resta consultabile.

## RC32.1 · Collaudo del 12 dicembre

- Sul sito risultano 16 corti disponibili, 7 generi e una scheda sospesa. Verificati il percorso dalla home a Vita quotidiana e l’ordine dei cinque ultimi arrivi.
- Risolto il taglio dell’immagine dopo il tocco su CC nelle prove orizzontali 740×360 e 851×393. A 320 px la firma resta separata dal pulsante di chiusura. Rimosso il doppio pulsante delle preferenze e aggiunto lo stato esplicito di blocco.
- Su Chrome desktop verificati la selezione degli episodi per tempo e l’ordine cronologico nelle schede anime. Restano da verificare un telefono fisico, Cast e AirPlay con ricevitore, accessibilità con lettore di schermo e revisione dei testi legali.

## RC32.2 · Salto e ripresa

Durante il collaudo di Partenza in carrozza il browser ha esposto un intervallo ricercabile pari a zero. Il recupero usa il file locale completo verificato tramite SHA-256 per Continua e per i salti personalizzati fuori dall’intervallo disponibile. Il Cast richiede l’URL diretto. Verificare nuovamente questo caso in produzione al termine della distribuzione. Gli ultimi quattro titoli sono arrivati ai rispettivi quiz in produzione.

## RC33 · Scopri e player nativo

- Home con animazione in primo piano e cineteca storica dopo la selezione locale. Scopri separa i servizi esterni dai contenuti ospitati.
- Ricerca per nomi e personaggi, sette serie esterne e tre nuove copie mute ammesse per nome e impronta. Solo barra temporale nativa nei video locali.
- Registro stampabile e TXT estesi dopo sblocco. PDF storico limitato alle prime 17 schede.
- Recupero dell’indice in parti verificate se il caricamento intero fallisce. Da controllare su rete mobile reale insieme a Cast.

- Calcio su servizi esterni separato dal player locale. Verificare sempre la licenza di riprese e telecronaca prima di ospitare una partita.

- RC34 · Passaggio dalla ricerca parziale a Scopri. Rimane aperta la verifica di caricamento completo su rete reale.

## RC35 · 13 dicembre 2026
- [x] Filtri genere e durata in Scopri, ricerca per parole, ripristino dei filtri e collegamenti One Piece 3 e 4.
- [x] Firma del player locale e schede Calcio leggibili su schermi stretti.
- [x] Verifica delle singole parti dell’indice, recupero selettivo e prove locali con dati sintetici.
- [ ] Confermare caricamento delle 41.546 schede in produzione, anche dopo ricarica. Continuare la ricerca di diritti espliciti per riprese e telecronaca.

## RC36 · 13 dicembre
- [x] Mostrare la fase di errore del catalogo, evitare trasferimenti ripetuti in caso di errore di preparazione e separare l’avvertenza 13+ dal genere.
- [ ] Controllare dal vivo quale fase impedisce l’accesso all’indice completo.

## RC36.1 · Scopri
- [x] Collegamenti a singoli episodi, ricerca per numero e distinzione fra amichevole e campionato. Nessun nuovo video locale senza autorizzazione.
- [ ] Verificare la traccia audio di Inter – Monaco sulla registrazione integrale, distinta dalla differita TV.

## RC37 · Ricerca
- [x] Confermate 41.546 schede indicizzate in produzione attivando la ricerca e ricaricando /anime. Il limite di 75 segnalato nella home riguardava un avviso separato, rimasto obsoleto dopo il caricamento.
- [x] Collegare l’avviso allo stato effettivo del database e conservare la riprova e i risultati. Test con quattro larghezze e simulazione di errore successivo.
- [ ] Resta da controllare la disponibilità della fonte online distinta dal catalogo locale.

## RC38 · Player locale e ricerca per episodio
- [x] Rimuovere la seconda barra individuata su Spring e controllare sia .timeTrack27 sia il cursore aggiuntivo. Provare il selettore TV simulato, la disconnessione e il limite delle copie in memoria.
- [x] Accompagnare Spring con una guida visiva italiana facoltativa, 15 descrizioni e sei capitoli. Verificare caricamento WebVTT e dimensione del testo in Chromium.
- [x] Filtrare i singoli link per numero, anche con zero iniziale. Ampliare a 23 gli episodi esterni e rendere esplicito il limite di sola visione su Inter.it.
- [ ] Provare Cast con ricevitore e telefono fisici, sia con sorgente diretta sia dopo un salto. Verificare la resa delle descrizioni sulla TV.

## RC38.1 · Leggibilità in pausa
- [x] Confermare in produzione la rimozione della barra, la selezione del capitolo e i risultati per singolo episodio. Riscontrata sovrapposizione fra CC e comandi in pausa a 0:30 e 3:50.
- [x] Spostare le descrizioni nella parte alta del quadro. Test WebVTT in Chromium locale sulle quattro larghezze.
- [ ] Per Assiettes tournantes cercare una fonte muta documentata. La versione VP8/Vorbis resta esclusa.

## RC39 · Cineteca e classici
- [x] Aggiungere I fabbri di Louis Lumière con copia muta controllata, crediti, impronta, sei descrizioni, quiz e suggerimenti per mestiere.
- [x] Separare i classici giapponesi in Scopri mantenendoli tra i video locali. Collocare il cinema storico prima degli episodi esterni.
- [x] Ricerca per parole in qualsiasi ordine nella cineteca e descrizioni sopra i comandi nativi. Collaudo dei filtri e della riproduzione in Chromium con larghezze da 320 a 1366 px.
- [ ] Verificare sul telefono fisico la leggibilità dei testi e la trasmissione alla TV. Mantenere sospeso il titolo in verifica.

## RC40 · 13 dicembre 2026 · Dal catalogo al player
- [x] Mettere in evidenza tre animazioni locali in Scopri con cambio manuale, separare i classici e mantenere il ritorno alle raccolte con il tasto Indietro.
- [x] Riconoscere i titoli giapponesi delle sette serie, aggiungere tre collegamenti ufficiali agli episodi 6 e riprovare il caricamento della cineteca senza perdere i filtri.
- [x] Collegare i generi della home al conteggio dei film e offrire la ricerca in Scopri quando l’indice è parziale o senza risultati.
- [x] Aggiungere La barca esce dal porto con copia muta verificata, descrizioni, quiz e La Ciotat. Verificare Continua dopo la ricarica e la rimozione della preferenza.
- [x] Riconoscere tempi composti nella guida, rendere reversibili i voti, mostrare le scorciatoie da tastiera nel player.
- [ ] TV fisica, telefono reale e sala con utenti remoti restano prove separate. Conservare il blocco del titolo sospeso. Per il calcio serve un’autorizzazione di riuso che includa la telecronaca.

### RC40.1 · Affidabilità della cineteca
- [x] Riprovare i trasferimenti non riusciti con connessioni separate e meno richieste simultanee. Scartare le copie con impronta diversa anche dopo un tentativo fallito.
- [x] Verificare in produzione la sala con due connessioni temporanee e una reazione, senza pubblicare inviti. Verificare la copia pubblicata di La barca esce dal porto.
- [ ] Controllare il conteggio dopo ogni distribuzione. L’indisponibilità di una fonte non autorizza sostituzioni.

### RC40.2 · Cinema storico in home
- [x] Integrare i sette generi sotto le scorciatoie della home, evitare il doppio collegamento al cinema e mantenere Spring in copertina.
- [x] Dare precedenza ai film locali nell’ordine In evidenza, senza cambiare gli ordinamenti scelti dall’utente.

### RC40.3 · Conservazione delle copie verificate
- [x] Cercare la stessa copia nella distribuzione pubblica precedente, con nome derivato dall’impronta ammessa e confronto dell’intero SHA-256 prima dell’uso. Se manca o non corrisponde, richiedere la fonte originale autorizzata.
- [x] Collaudare tutti i 21 file ammessi nella build di prova e controllare che il titolo sospeso non abbia un URL di riproduzione.

## RC41 · 13 dicembre 2026 · Recupero dei profili locali
- [x] Consentire di preparare, sostituire e disattivare un codice di recupero monouso con conferma del PIN attuale.
- [x] Reimpostare il PIN dal blocco senza perdere i progressi. Revocare il codice e le sessioni precedenti del profilo.
- [x] Consentire il ripristino di un backup cifrato da Ospite in un nuovo profilo con PIN facoltativo e senza sovrascrivere quello esistente.
- [x] Tenere chiusa la schermata se i dati della protezione risultano corrotti e chiarire i limiti del salvataggio locale.
- [ ] Verificare su Android fisico la tastiera, il blocco in background e il ripristino da un altro dispositivo tramite file .ga27.

## RC42 · 13 dicembre 2026 · Cercare una scena
- [x] Aggiungere ai classici del genere Famiglia il corto muto Pranzo in famiglia con fonte, impronta verificata, sei descrizioni, quiz e guida a Lione. Lasciare in testa la selezione dei video locali.
- [x] Indicizzare il testo delle scene in Film e Scopri. Offrire un filtro e un elenco con orari selezionabili in 11 schede. Conservare la pausa e la sola barra nativa.
- [x] Riconoscere S01E07, E07 e 1x07 nella selezione parziale di Scopri. Aggiungere tre episodi ufficiali e Lugano–Inter tra i collegamenti esterni.
- [x] Provare in Chromium il passaggio da una ricerca alla scena su quattro dimensioni di schermo, la ripresa e la verifica di integrità.
- [ ] Verificare su telefono e ricevitore fisici i comandi nativi e la trasmissione. Per il calcio resta necessaria una licenza esplicita per immagini e audio prima di qualsiasi copia.

## RC43 · 13 dicembre 2026 · Selezioni locali ed esterne in Scopri
- [x] Aggiungere Colonia vista dal Reno al genere Viaggi, con copia 480p verificata, descrizioni, domanda e luogo. Includere il solo collegamento ufficiale all’episodio 8 di Yu-Gi-Oh!.
- [x] Distinguere i conteggi sul sito e fuori, chiarire la copertura parziale, filtrare per testi italiani, scene e servizio. Contare i singoli episodi e scartare duplicati e percorsi storici incoerenti.
- [x] Controllare le schede locali, le tracce italiane e le destinazioni ufficiali. Provare filtri combinati, ricaricamento e riproduzione a quattro larghezze. Verificare su Profilo, Film e Scopri la CSP pubblicata da 7d8cff1 prima dell’aggiornamento.
- [ ] Prossimo punto del catalogo — verificare le singole disponibilità regionali che il fornitore lascia indeterminate e proseguire la selezione di opere con provenienza e riuso dimostrabili. Nessuna copia di partite senza autorizzazione su video e telecronaca.

## RC44 · 13 dicembre 2026 · Catalogo e fonti italiane in Scopri
- [x] Aggiungere Il varo di una nave (1896) a Vita quotidiana. Verificare fonte, integrità, scene, quiz, ripresa e luogo.
- [x] Indicizzare quattro nuovi episodi esterni. Offrire due fonti ufficiali per Dragon Ball 2 e contare l’episodio una sola volta. Chiarire quali informazioni sulle lingue derivano dalle schede italiane dei servizi.
- [x] Provare ricerca per numero di episodio, volume dei corti Caminandes, servizio e combinazioni di filtri. Confermare i controlli CSP su Profilo, Film e Scopri.
- [ ] Prossimo riscontro entro le 09 del 13 dicembre — solo riepilogo. Tenere separati i dati sul catalogo, sui collegamenti e sulla disponibilità regionale effettiva. Restano aperti la verifica su dispositivi fisici e il riuso delle partite con audio autorizzato.
