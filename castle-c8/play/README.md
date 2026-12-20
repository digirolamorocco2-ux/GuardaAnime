# Castello e ricerca nella Home Play

La patch riguarda la Home, con immagine da 34 px e suggerimenti aggiuntivi solo se il motore esistente non ha trovato nulla. La prima barra e le pagine secondarie mantengono le proprie funzioni.

La base di verifica è il modulo play73-entry.js della versione Worker 119, SHA-256 eae16fd5431103768eaf7b7933c8462bb13152dec01c927e633b9af440d19c36. Il numero Worker è distinto dalla versione del catalogo. L'originale completo resta nell'archivio privato di ripristino. Disporlo in ../play119.mjs per ripetere python3 make.py e node --test check.mjs. Il suffisso viene accodato al solo modulo originale. Non applicarlo due volte. Il modulo finale ha SHA-256 85f53ef3d8b4c97719245fd68d70fc851db4d9f9d332cfcb5a8d9d32971bf4f0.

Nessuna variazione al Durable Object, alle sorgenti o alla configurazione del catalogo. Per il ripristino usare la precedente versione Worker 119 se non vi sono modifiche successive. Il ramo non configura un rilascio automatico da main. Riportare la stessa modifica nella prossima build ricostruita dopo averne verificato la base.

## Rilascio del 20 dicembre

Worker 122, versione ea50998a-53af-4be8-9612-0c0ebc79d42a. La 120 ha aggiunto le risorse ma la pagina statica aveva la precedenza. La 121 non ha ricevuto traffico. Con la 122 il Worker gestisce anche i due percorsi esatti / e /index.html, aggiunti in coda alle 42 regole esistenti, e legge la Home da ASSETS direttamente. Si evita così di applicare le vecchie riscritture editoriali alla testata corrente. Preservare _headers e le altre regole. In una nuova build aggiungere questi due percorsi senza duplicarli oppure integrare direttamente gli stessi riferimenti nella Home statica. La patch non ricostruisce l'intero catalogo.

Controllati in produzione la Home canonica, la marca, il campo unico, la ricerca di Gundam, il refuso gundma con tre risultati, il focus con la freccia verso il basso ed Esc.
