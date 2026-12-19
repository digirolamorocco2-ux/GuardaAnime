#!/usr/bin/env python3
"""Play121: toglie il CLS residuo della cineteca /film/ senza toccare la logica.

Due soli interventi, entrambi di presentazione:
  * il collegamento del marchio riceve in HTML la classe che play97 gli
    aggiunge dopo ~150 ms, così la tipografia è quella definitiva fin dal
    primo disegno e l'intestazione non cresce di 20 px;
  * /film/index.html carica play121/film-cls.css, che riserva lo spazio dei
    blocchi rivelati dal catalogo (guida, idee, sala);
  * le pagine con il carosello #name18 caricano play121/h1-guard.js, che
    abbassa a H2 il titolo del carosello quando un secondo H1 compare a
    runtime (caso /profilo/).
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LINK = '<link rel="stylesheet" href="/play121/film-cls.css">'
H1 = '<script defer src="/play121/h1-guard.js"></script>'


def install(public: Path) -> tuple[int, int, int]:
    page = public / "film" / "index.html"
    text = page.read_text(encoding="utf-8")

    branded = 0
    if 'class="drPlayWordmark"' not in text:
        new, n = re.subn(r'(<header><a) href="/"', r'\1 class="drPlayWordmark" href="/"', text, count=1)
        if n:
            text, branded = new, n

    linked = 0
    if LINK not in text:
        anchor = '<link rel="stylesheet" href="/play118/contrast.css">'
        if anchor in text:
            text = text.replace(anchor, anchor + LINK, 1)
        else:
            text = text.replace("</head>", LINK + "</head>", 1)
        linked = 1

    page.write_text(text, encoding="utf-8")

    guarded = 0
    for html in sorted(public.rglob("index.html")):
        body = html.read_text(encoding="utf-8")
        if 'id="name18"' not in body or H1 in body:
            continue
        body = body.replace("</body>", H1 + "</body>", 1)
        html.write_text(body, encoding="utf-8")
        guarded += 1

    target = public / "play121" / "film-cls.css"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "film-cls.css", target)
    shutil.copyfile(ROOT / "h1-guard.js", target.parent / "h1-guard.js")
    return branded, linked, guarded


def public_dir(arg: str) -> Path:
    base = Path(arg)
    return base / "public" if (base / "public").is_dir() else base


if __name__ == "__main__":
    pub = public_dir(sys.argv[1] if len(sys.argv) > 1 else ".")
    b, l, g = install(pub)
    print(f"PASS Play121: marchio pre-marcato {b}, foglio CLS {l}, guardia H1 su {g} pagine")
