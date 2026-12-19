#!/usr/bin/env python3
"""Play122: ferma il CLS del catalogo riservando lo spazio della fascia filtri.

Il catalogo costruisce i filtri (queue19, order20, switch23, quick23,
night21) con il JavaScript, dopo il primo disegno: le schede scendevano di
oltre 200 px. Qui il segnaposto .p122-tools-space riserva l'altezza finale
e play122/catalog-cls.js lo accorcia man mano che i blocchi arrivano.
Senza JavaScript il segnaposto è nascosto da <noscript>.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LINK = '<link rel="stylesheet" href="/play122/catalog.css">'
NOSCRIPT = ('<noscript><style>#play87-search>.p122-search-space,'
            '#play91-local>.p122-tools-space{display:none}</style></noscript>')
SCRIPT = '<script src="/play122/catalog-cls.js"></script>'
HOOK = '<script src="./discover.js'
TOOLS_SPACE = '<div class="p122-tools-space" aria-hidden="true"></div>'
TOOLS_ANCHOR = '<div class="ga17" id="play91-local">'
SEARCH_SPACE = '<div class="p122-search-space" aria-hidden="true"></div>'
SEARCH_ANCHOR = '</h1>'
NAV_BARE = '<header><nav>'
NAV_READY = '<header><nav class="play91-nav">'
BRAND_BARE = '<a href="../" class="brand18">'
BRAND_READY = '<a href="../" class="brand18 play91-brand">'


def public_dir(arg: str) -> Path:
    base = Path(arg)
    return base / "public" if (base / "public").is_dir() else base


def section_span(text: str, ident: str) -> tuple[int, int]:
    start = text.find('<section id="%s"' % ident)
    if start < 0:
        return -1, -1
    depth = 0
    pos = start
    while True:
        m = re.search(r"<section\b|</section>", text[pos:])
        if not m:
            return -1, -1
        depth += 1 if m.group(0).startswith("<section") else -1
        pos += m.end()
        if depth == 0:
            return start, pos


SOURCES_NOTE = (
    '<p class="p122-sources-note" '
    'data-play78-it="Verifica del 19/12/2026: sette raccolte su sei titoli, incorporate dai canali '
    'dei titolari e risultano incorporabili. La riproducibilità dall\'Italia resta da confermare da '
    'un collegamento italiano. Le altre diciannove voci del report restano nel registro, senza player: '
    'mancano identificativo, permesso di incorporamento o disponibilità in Italia." '
    'data-play78-en="Checked on 19 December 2026: seven collections across six titles, embedded from '
    'the rights holders&#x27; channels, and they can be embedded. Playback from Italy still has to be '
    'confirmed on an Italian connection. The other nineteen report entries stay in the register with '
    'no player: an identifier, an embed permission or availability in Italy is missing." '
    'data-play78-es="Verificación del 19/12/2026: siete colecciones de seis títulos, incrustadas desde '
    'los canales de los titulares, y se pueden incrustar. La reproducción desde Italia sigue por '
    'confirmar en una conexión italiana. Las otras diecinueve entradas del informe quedan en el '
    'registro sin reproductor: faltan identificador, permiso de incrustación o disponibilidad en '
    'Italia.">Verifica del 19/12/2026: sette raccolte su sei titoli, incorporate dai canali dei '
    'titolari e risultano incorporabili. La riproducibilità dall&#x27;Italia resta da confermare da un '
    'collegamento italiano. Le altre diciannove voci del report restano nel registro, senza player: '
    'mancano identificativo, permesso di incorporamento o disponibilità in Italia.</p>'
)


def sources_note(public: Path) -> int:
    """Una riga di stato sopra le fonti: dice quando sono state controllate e
    cosa manca ancora, così nessun titolo sembra approvato per sbaglio."""
    done = 0
    for page in public.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        if 'class="play113Intro"' not in text or "p122-sources-note" in text:
            continue
        i = text.find('class="play113Intro"')
        j = text.find("</p>", i)
        if i < 0 or j < 0:
            continue
        j += 4
        page.write_text(text[:j] + SOURCES_NOTE + text[j:], encoding="utf-8")
        done += 1
    return done


def editorial_order(public: Path) -> int:
    """Le fonti ufficiali prima del player per file locali, e un titolo
    distinto per il riquadro in evidenza: la Home si legge dall'alto in
    basso come un sommario, non come un elenco di strumenti."""
    page = public / "index.html"
    text = page.read_text(encoding="utf-8")
    moved = 0
    a0, a1 = section_span(text, "direct")
    b0, b1 = section_span(text, "featuredLegal")
    if a0 >= 0 and b0 >= a1:
        text = text[:a0] + text[b0:b1] + text[a0:a1] + text[b1:]
        moved = 1
    title = '<h2 id="local-streaming-title">Guarda qui</h2>'
    if title in text:
        text = text.replace(title, '<h2 id="local-streaming-title">In evidenza dal catalogo</h2>', 1)
        moved += 1
    if moved:
        page.write_text(text, encoding="utf-8")
    return moved


def install(public: Path) -> tuple[int, int, int, int]:
    page = public / "local-video" / "catalogo.html"
    text = page.read_text(encoding="utf-8")

    space = 0
    if TOOLS_SPACE not in text and TOOLS_ANCHOR in text:
        text = text.replace(TOOLS_ANCHOR, TOOLS_ANCHOR + TOOLS_SPACE, 1)
        space += 1
    if SEARCH_SPACE not in text and SEARCH_ANCHOR in text:
        head, sep, tail = text.partition('id="play87-title"')
        if sep:
            cut = tail.find(SEARCH_ANCHOR)
            if cut >= 0:
                tail = tail[:cut + len(SEARCH_ANCHOR)] + SEARCH_SPACE + tail[cut + len(SEARCH_ANCHOR):]
                text = head + sep + tail
                space += 1

    linked = 0
    if LINK not in text:
        text = text.replace("</head>", LINK + NOSCRIPT + "</head>", 1)
        linked = 1

    scripted = 0
    if SCRIPT not in text and HOOK in text:
        text = text.replace(HOOK, SCRIPT + HOOK, 1)
        scripted = 1
    nav = 0
    if NAV_BARE in text:
        text = text.replace(NAV_BARE, NAV_READY, 1)
        nav = 1
    if BRAND_BARE in text:
        text = text.replace(BRAND_BARE, BRAND_READY, 1)
        nav += 1

    page.write_text(text, encoding="utf-8")

    editorial_order(public)
    sources_note(public)

    target = public / "play122"
    target.mkdir(parents=True, exist_ok=True)
    for name in ("catalog.css", "catalog-cls.js", "sources122.json"):
        shutil.copyfile(ROOT / name, target / name)
    return space, linked, scripted, nav


if __name__ == "__main__":
    pub = public_dir(sys.argv[1] if len(sys.argv) > 1 else ".")
    s, l, c, n = install(pub)
    print(f"PASS Play122: segnaposto {s}, foglio {l}, script {c}, classi testata {n}")
