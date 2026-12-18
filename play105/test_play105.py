"""Play105 C28 — controlli strutturali (non sostituiscono i test browser in play106/qa-c28).
Uso: python3 play105/test_play105.py [ALBERO_COSTRUITO]
Senza argomento controlla solo i sorgenti; con un albero costruito (dopo play104 + play105 + csp99) controlla anche l'installazione."""
from pathlib import Path
import re, sys

here = Path(__file__).parent
css = (here / "play105-nav.css").read_text(encoding="utf-8")
inst = (here / "install.py").read_text(encoding="utf-8")
mob = (here.parent / "play104" / "play104-mobile.css").read_text(encoding="utf-8")

assert "form#search:focus-within" in css and "var(--pe-focus" in css, "anello di focus della ricerca mancante"
assert re.search(r"header\.mast18:has\(> \.spot18\)\{position:relative!important", css), "correzione intestazione sticky mancante"
assert ':not([data-ga-home]) body>header.mast18:not(:has(.rc14-page))>.spot18{margin-top:62px' in css, "riserva titolo C29 mancante"
assert ':not([data-ga-home]) body>header.mast18:not(:has(.bar18)) :is(nav>:not(:first-child),form){display:none' in css, "scheletro barra C29 mancante"
assert re.search(r"max-width:899px\)\{\s*html\[data-dr-play=true\]:not\(\[data-ga-home\]\) body \.spot18:not\(\.hero101\)\{border-top-width:0", css), "bordo banner C29 mancante"
codice = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
assert codice.count(":not([data-ga-home])") >= 3 and "html[data-ga-home]" not in codice, "le regole C29 non devono toccare la Home"
assert "(scripting: enabled)" in css and "(scripting: none)" in css, "C30: regole legate a JavaScript mancanti"
assert '[data-p105-sezione] body:not(:has([data-view="top"][aria-current="page"])) :is(#ga17home,#home-collections){display:none}' in css, "C30 regola 5 mancante"
assert "#browseView{margin-top:87px}" in css and ".filters:not([hidden])" in css and "min-height:62px" in css, "C30 regole 7-8 mancanti"
assert "@media (max-width:600px) and (scripting: enabled)" in css and "body:not(:has(.drPrefs58Slot)) main{margin-top:52px}" in css, "C31 regola 10 mancante"
assert "/* 9. C31" not in css, "C31: la regola 9 è stata rimossa (beneficio non dimostrato)"
assert '[data-p105-sezione="vista"] body:not(:has([data-view="search"][aria-current="page"])) :is(section.quick,.filters){display:none}' in css and "@keyframes p106reveal" in css, "C31-FST regola 11 (CLS 1920) mancante"
assert "body:not(#p106-x) .card:has(img.posterUnavailable) .info :is(.meta,.source75,small){color:#c0e0d9!important}" in css and "h3>button.open{background:transparent!important" in css, "C31-FST regola 12 (schede) mancante"
assert ".line>a" in css and "min-height:24px" in css, "bersaglio minimo 24 px mancante"
assert "spot18:not(.hero101)::before" in mob, "correzione CLS C26 di Play104 non preservata"
assert 'PLAY105_LINK_PAGINE") == "1"' in inst, "il link sulle pagine secondarie deve restare disattivato di default"
for vietato in ("session27", "gaStore27", "localStorage", "fetch(", "cookie"):
    assert vietato not in css + inst, f"Play105 non deve toccare l'autenticazione ({vietato})"

if len(sys.argv) > 1:
    root = Path(sys.argv[1]); pub = root / "public"
    entry = (root / "play73-entry.mjs").read_text()
    d = re.search(r"const DESIGN93=\[([^\]]*)\];", entry).group(1)
    assert d.index("/play104/mobile-") < d.index("/play105/nav-"), "Play105 deve venire dopo Play104 nel bundle"
    assert len(list((pub / "play105").glob("nav-*.css"))) == 1
    home = (pub / "index.html").read_text(encoding="utf-8")
    assert home.count("play104-portal-link") == 1 and 'id="search" role="search"' in home
    anime = (pub / "anime" / "index.html").read_text(encoding="utf-8")
    assert "play104-portal-link" not in anime and '<html data-p105-sezione="catalogo"' in anime
    assert '<html data-p105-sezione="vista"' in (pub / "novita" / "index.html").read_text(encoding="utf-8")
    assert '<html data-p105-sezione="extra"' in (pub / "cinema" / "index.html").read_text(encoding="utf-8")
    assert "data-p105-sezione" not in home and "data-p105-sezione" not in (pub / "profilo" / "index.html").read_text(encoding="utf-8")
print("PASS Play105 strutturale" + (" + installazione" if len(sys.argv) > 1 else "") + "; test browser reali: play106/qa-c28")
