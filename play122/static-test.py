#!/usr/bin/env python3
"""Play122: verifiche statiche su catalogo e Home."""
import sys
from pathlib import Path

FAIL = []


def check(ok, msg):
    if not ok:
        FAIL.append(msg)


def main(public: Path) -> int:
    page = (public / "local-video" / "catalogo.html").read_text(encoding="utf-8")
    home = (public / "index.html").read_text(encoding="utf-8")
    css = public / "play122" / "catalog.css"
    js = public / "play122" / "catalog-cls.js"

    check(css.is_file(), "manca public/play122/catalog.css")
    check(js.is_file(), "manca public/play122/catalog-cls.js")
    check('<div class="ga17" id="play91-local"><div class="p122-tools-space"' in page,
          "il segnaposto dei filtri non è il primo figlio di #play91-local")
    check('</h1><div class="p122-search-space"' in page,
          "il segnaposto della ricerca non segue il titolo del catalogo")
    check(page.count('class="p122-search-space"') == 1, "segnaposto ricerca duplicato")
    check(page.count('class="p122-tools-space"') == 1, "segnaposto filtri duplicato")
    check('<link rel="stylesheet" href="/play122/catalog.css">' in page, "manca il foglio catalog.css")
    check('<script src="/play122/catalog-cls.js"></script><script src="./discover.js' in page,
          "catalog-cls.js non precede discover.js")
    check("p122-search-space,#play91-local>.p122-tools-space{display:none}" in page,
          "manca la protezione senza JavaScript")
    check('<header><nav class="play91-nav">' in page, "la testata non è già nella forma finale")
    check('<a href="../" class="brand18 play91-brand">' in page, "il marchio non è già nella forma finale")

    if css.is_file():
        text = css.read_text(encoding="utf-8")
        check(text.count("p122-search-space") >= 3, "mancano le altezze della barra di ricerca")
        check(text.count("p122-tools-space") >= 5, "mancano le altezze della fascia filtri")
    if js.is_file():
        code = js.read_text(encoding="utf-8")
        check("MutationObserver" in code, "lo script non osserva gli inserimenti")
        check(":scope >" in code, "lo script non distingue i due segnaposto")

    check('class="p122-sources-note"' in page, "manca la riga di stato delle fonti")
    reg = public / "play122" / "sources122.json"
    check(reg.is_file(), "manca public/play122/sources122.json")
    if reg.is_file():
        import json as _json
        data = _json.loads(reg.read_text(encoding="utf-8"))
        check(data["confronto"]["righe_report"] >= 26, "registro fonti incompleto")
        check(data["confronto"]["fonti_integrate"] == 7, "il registro non conserva le sette fonti")
        check(not any(i["verdetto"] == "integrato" and not i["id"] for i in data["items"]),
              "una voce integrata senza identificativo")

    legal = home.find('id="featuredLegal"')
    direct = home.find('id="direct"')
    check(legal >= 0 and direct >= 0, "mancano le sezioni fonti ufficiali o player locale")
    check(legal < direct, "le fonti ufficiali non precedono il player per file locali")
    check('<h2 id="local-streaming-title">In evidenza dal catalogo</h2>' in home,
          "il riquadro in evidenza non ha un titolo proprio")
    check(home.count('id="featuredLegal"') == 1 and home.count('id="direct"') == 1,
          "sezioni duplicate nella Home")

    if FAIL:
        for f in FAIL:
            print("FAIL", f)
        return 1
    print("PASS Play122: due segnaposto riservati, script prima di discover.js, "
          "testata già nella forma finale, Home con fonti ufficiali prima del player locale")
    return 0


if __name__ == "__main__":
    base = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    sys.exit(main(base / "public" if (base / "public").is_dir() else base))
