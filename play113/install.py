"""Play113: pubblica le fonti esterne verificate come video embed, senza toccare
quello che c'è già.

Il report del 19/12/2026 elenca canali dei titolari e opere di pubblico dominio,
ma solo una parte ha ID verificati. Questo passo aggiunge una sezione al catalogo
(`/local-video/catalogo`) con quei soli ID:

- player a facciata: nell'HTML statico c'è solo il pulsante, l'iframe
  youtube-nocookie nasce al clic e la cornice riserva 16/9 (nessuno spostamento
  al caricamento);
- link diretto alla fonte, così la scheda funziona anche senza JavaScript;
- canali ufficiali come link, senza player;
- i canali della lista da bloccare non vengono mai scritti nella pagina.

`frame-src` viene aggiunto alla CSP in `_headers` solo per youtube-nocookie e
archive.org. Idempotente.
Uso: python3 play113/install.py <release_root>
"""
import html
import json
import shutil
import sys
from pathlib import Path

src = Path(__file__).parent
root = Path(sys.argv[1])
pub = root / "public"
page = pub / "local-video" / "catalogo.html"
data = json.loads((src / "sources.json").read_text(encoding="utf-8"))
assert data.get("format") == "castle-house-play113"

E = lambda v: html.escape(str(v), quote=True)
NOCOOKIE = "https://www.youtube-nocookie.com/embed/"


def tr(it, en, es, tag="span", cls=""):
    attr = f' class="{cls}"' if cls else ""
    return (
        f'<{tag}{attr} data-play78-it="{E(it)}" data-play78-en="{E(en)}" '
        f'data-play78-es="{E(es)}">{E(it)}</{tag}>'
    )


def embed_src(kind, ident):
    if kind == "playlist":
        return NOCOOKIE + "videoseries?list=" + ident
    assert kind == "video", kind
    return NOCOOKIE + ident


def embed_link(kind, ident):
    if kind == "playlist":
        return "https://www.youtube.com/playlist?list=" + ident
    return "https://www.youtube.com/watch?v=" + ident


def card(item):
    meta = " · ".join(
        x for x in (item["type"], item["lang"], item["genre"], item["length"]) if x
    )
    label = tr("Carica player YouTube", "Load YouTube player", "Cargar reproductor de YouTube")
    open_ = tr("Apri su YouTube", "Open on YouTube", "Abrir en YouTube")
    return (
        '<article class="play113Card">'
        f'<small>{E(item["channel"])}</small>'
        f'<h3>{E(item["title"])}</h3>'
        f'<p class="play113Meta">{E(meta)}</p>'
        + tr(item["it"], item["en"], item["es"], "p", "play113Text")
        + '<p class="play113BadgeRow">'
        + tr("Candidato", "Candidate", "Candidato", "span", "play113Badge")
        + "</p>"
        + '<div class="play113Stage" hidden></div>'
        + f'<button type="button" class="play113Play" data-kind="{E(item["kind"])}" '
        f'data-id="{E(item["id"])}" data-title="{E(item["title"])}" '
        f'aria-label="{E(item["title"])}">{label}</button>'
        + f'<a class="play113Open" href="{E(embed_link(item["kind"], item["id"]))}" '
        'target="_blank" rel="noopener noreferrer">'
        + open_
        + "</a></article>"
    )


def channel_card(ch):
    return (
        '<article class="play113Card play113Channel">'
        f'<h3>{E(ch["title"])}</h3>'
        + tr(ch["it"], ch["en"], ch["es"], "p", "play113Text")
        + f'<a class="play113Open" href="{E(ch["url"])}" target="_blank" '
        'rel="noopener noreferrer">'
        + tr("Apri il canale", "Open the channel", "Abrir el canal")
        + "</a></article>"
    )


def section():
    intro = tr(
        "Sette titoli con ID verificato sui canali dei titolari e quattro canali ufficiali. "
        "Play non ospita questi file: il player si collega a YouTube solo dopo il clic, "
        "disponibilità, lingua e condizioni dipendono dalla fonte. Nessun titolo è approvato: "
        "la visibilità dall'Italia va confermata video per video.",
        "Seven titles with verified IDs on rights holders' channels and four official channels. "
        "Play does not host these files: the player connects to YouTube only after the click, "
        "and availability, language and terms depend on the source. No title is approved yet: "
        "visibility from Italy must be confirmed video by video.",
        "Siete títulos con ID verificado en canales de los titulares y cuatro canales oficiales. "
        "Play no aloja estos archivos: el reproductor se conecta a YouTube solo tras el clic, "
        "y disponibilidad, idioma y condiciones dependen de la fuente. Ningún título está aprobado: "
        "la visibilidad desde Italia debe confirmarse vídeo por vídeo.",
        "p",
        "play113Intro",
    )
    cards = "".join(card(i) for i in data["items"])
    channels = "".join(channel_card(c) for c in data["channels"])
    return (
        '<section id="sources113" aria-labelledby="sources113-title" class="play113">'
        '<h2 id="sources113-title">'
        + tr("Fonti ufficiali dei titolari", "Rights holders' official sources", "Fuentes oficiales de los titulares")
        + "</h2>"
        + intro
        + f'<div class="official78Grid play113Grid">{cards}</div>'
        + '<h3 class="play113Sub">'
        + tr("Canali ufficiali", "Official channels", "Canales oficiales")
        + "</h3>"
        + f'<div class="official78Grid play113Grid play113Channels">{channels}</div>'
        + "</section>"
    )


text = page.read_text(encoding="utf-8")
if 'id="sources113"' not in text:
    anchor = '<section class="external76"'
    assert text.count(anchor) == 1, f"ancora sezione esterna: {text.count(anchor)}"
    text = text.replace(anchor, section() + anchor, 1)
    page.write_text(text, encoding="utf-8")
    added = True
else:
    added = False

out = pub / "play113"
out.mkdir(exist_ok=True)
for name in ("sources113.css", "sources113.js"):
    shutil.copy2(src / name, out / name)

if 'href="/play113/sources113.css"' not in page.read_text(encoding="utf-8"):
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "</head>",
            '<link rel="stylesheet" href="/play113/sources113.css">'
            '<script defer src="/play113/sources113.js"></script></head>',
            1,
        ),
        encoding="utf-8",
    )

headers = pub / "_headers"
head = headers.read_text(encoding="utf-8")
if "frame-src" not in head:
    csp = "Content-Security-Policy: "
    pos = head.index(csp) + len(csp)
    end = head.index("\n", pos)
    line = head[pos:end].rstrip("; ")
    headers.write_text(
        head[:pos] + line + "; frame-src https://www.youtube-nocookie.com https://archive.org" + head[end:],
        encoding="utf-8",
    )
    csp_changed = True
else:
    assert "https://www.youtube-nocookie.com" in head, "frame-src presente ma senza youtube-nocookie"
    csp_changed = False

final = page.read_text(encoding="utf-8")
for b in data["blocked"]:
    assert b["id"] not in final, f"canale bloccato pubblicato: {b['title']}"

print(
    f"PASS Play113: sezione {'aggiunta' if added else 'già presente'}, "
    f"{len(data['items'])} titoli + {len(data['channels'])} canali, "
    f"CSP frame-src {'aggiunto' if csp_changed else 'già presente'}"
)
