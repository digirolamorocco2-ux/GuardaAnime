# Castello e ricerca nella Home Play

La patch riguarda la Home, con immagine da 34 px e suggerimenti aggiuntivi solo se il motore esistente non ha trovato nulla. La prima barra e le pagine secondarie mantengono le proprie funzioni.

La base di verifica è il modulo play73-entry.js della versione Worker 119, SHA-256 eae16fd5431103768eaf7b7933c8462bb13152dec01c927e633b9af440d19c36. Il numero Worker è distinto dalla versione del catalogo. L'originale completo resta nell'archivio privato di ripristino. Disporlo in ../play119.mjs per ripetere python3 make.py e node --test check.mjs. Il suffisso viene accodato al solo modulo originale. Non applicarlo due volte. Il modulo finale ha SHA-256 6364170bf59dff374ebcbf76dd8691bb8a1a03aadb96dd79edef946b419cace6.

Nessuna variazione al Durable Object, alle sorgenti o alla configurazione del catalogo. Per il ripristino usare la precedente versione Worker 119 se non vi sono modifiche successive. Il ramo non configura un rilascio automatico da main. Riportare la stessa modifica nella prossima build ricostruita dopo averne verificato la base.
