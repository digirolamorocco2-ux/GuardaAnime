#!/usr/bin/env python3
"""Play121: verifiche statiche sulla cineteca /film/."""
import re
import sys
from pathlib import Path

FAIL = []


def check(ok: bool, msg: str) -> None:
    if not ok:
        FAIL.append(msg)


def main(public: Path) -> int:
    page = (public / "film" / "index.html").read_text(encoding="utf-8")
    css_path = public / "play121" / "film-cls.css"
    check(css_path.is_file(), "manca public/play121/film-cls.css")
    css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""

    check('<header><a class="drPlayWordmark" href="/">' in page,
          "il marchio della cineteca non ha la classe drPlayWordmark in HTML")
    check(page.count('class="drPlayWordmark"') == 1, "classe drPlayWordmark duplicata")

    link = '<link rel="stylesheet" href="/play121/film-cls.css">'
    check(link in page, "manca il collegamento a film-cls.css")
    check(page.find(link) > page.find('/play118/contrast.css'),
          "film-cls.css deve venire dopo contrast.css")

    check("#cin #guide[hidden]" in css, "manca la riserva di spazio per #guide")
    check("#cin #ideas" in css, "manca la riserva di spazio per #ideas")
    check("#cin details#room[hidden]" in css, "manca la riserva di spazio per #room")

    css_no_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for rule in re.findall(r"([^{}]+)\{", css_no_comments):
        for sel in rule.split(","):
            sel = sel.strip()
            if not sel or sel.startswith("@"):
                continue
            check("#cin" in sel, f"selettore non confinato alla cineteca: {sel[:60]}")

    for asset in ("film.js", "catalog.json", "sala.js", "accesso.js", "guida.js"):
        check((public / "film" / asset).is_file(), f"manca /film/{asset}")

    if FAIL:
        for f in FAIL:
            print("FAIL", f)
        return 1
    print("PASS Play121: marchio pre-marcato, foglio CLS dopo contrast.css, "
          "spazio riservato a guida/idee/sala, selettori confinati a #cin")
    return 0


if __name__ == "__main__":
    base = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    sys.exit(main(base / "public" if (base / "public").is_dir() else base))
