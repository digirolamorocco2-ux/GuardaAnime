"""Play120 — correzioni mirate e Home editoriale.

Quattro interventi, ognuno misurato prima di essere scritto:

1. palette `--pe-*`: lo stesso selettore era dichiarato in play93, play97 e
   play102. Qui ogni proprieta' resta dichiarata solo dal livello che oggi
   vince (l'ultimo), quindi il risultato non dipende piu' dall'ordine dei
   fogli e nessun colore cambia.
2. immagini senza `width`/`height`: le dimensioni vengono lette dal file
   locale (WebP/PNG/JPEG/SVG), non stimate.
3. gerarchia dei titoli: il titolo del carosello era un secondo `<h1>`; passa
   a `<h2>` mantenendo lo stile, che e' agganciato a `#name18`.
4. Home editoriale (solo `index.html`): fascia con ricerca e categorie,
   palette crema/petrolio/arancio, piu' il ponte `?q=` verso il catalogo.

Idempotente. Uso: python3 play120/install.py <release_root>
"""
import re
import shutil
import sys
from pathlib import Path

src = Path(__file__).parent
pub = Path(sys.argv[1]) / "public"

CASTLES = {
    "play93": "castle-*.css",
    "play97": "castle97-*.css",
    "play102": "castle102-*.css",
}
PALETTE_SEL = (r":root[data-dr-play=true]:not([data-dr-theme]),"
               r":root[data-dr-play=true][data-dr-theme=classic]")
IMG_TAG = re.compile(r"<img\b[^>]*>", re.I)
H1_HERO = re.compile(r'<h1 id="name18">([^<]*)</h1>')

BAND = """<section class="play120Band" aria-labelledby="p120Title">
<p class="play120Kicker" data-play78-it="Play &middot; Film e Serie TV" data-play78-en="Play &middot; Movies &amp; TV Series" data-play78-es="Play &middot; Pel&iacute;culas y Series">Play &middot; Film e Serie TV</p>
<h2 id="p120Title" data-play78-it="Scegli cosa guardare" data-play78-en="Choose what to watch" data-play78-es="Elige qu&eacute; ver">Scegli cosa guardare</h2>
<p class="play120Lead" data-play78-it="Cortometraggi da vedere qui, film e serie dalle fonti ufficiali. Cerca un titolo o parti da una categoria." data-play78-en="Short films to watch here, films and series from official sources. Search a title or start from a category." data-play78-es="Cortometrajes para ver aqu&iacute;, pel&iacute;culas y series en fuentes oficiales. Busca un t&iacute;tulo o empieza por una categor&iacute;a.">Cortometraggi da vedere qui, film e serie dalle fonti ufficiali. Cerca un titolo o parti da una categoria.</p>
<form class="play120Search" action="/local-video/catalogo.html" method="get" role="search">
<label class="play120Lbl" for="p120q" data-play78-it="Cerca nel catalogo" data-play78-en="Search the catalogue" data-play78-es="Buscar en el cat&aacute;logo">Cerca nel catalogo</label>
<div class="play120Row"><input class="play120Input" id="p120q" name="q" type="search" autocomplete="off" placeholder="Titolo, genere, anno"><button class="play120Btn" id="p120go" type="submit" data-play78-it="Cerca" data-play78-en="Search" data-play78-es="Buscar">Cerca</button></div>
</form>
<ul class="play120Cats">
<li><a href="/film/"><span class="p120CatName" data-play78-it="Film" data-play78-en="Films" data-play78-es="Pel&iacute;culas">Film</span><span class="p120CatNote" data-play78-it="Lungometraggi e classici" data-play78-en="Features and classics" data-play78-es="Largometrajes y cl&aacute;sicos">Lungometraggi e classici</span></a></li>
<li><a href="/serie-tv/"><span class="p120CatName" data-play78-it="Serie TV" data-play78-en="TV series" data-play78-es="Series">Serie TV</span><span class="p120CatNote" data-play78-it="Stagioni ed episodi" data-play78-en="Seasons and episodes" data-play78-es="Temporadas y episodios">Stagioni ed episodi</span></a></li>
<li><a href="/anime/"><span class="p120CatName" data-play78-it="Anime" data-play78-en="Anime" data-play78-es="Anime">Anime</span><span class="p120CatNote" data-play78-it="Schede e cataloghi" data-play78-en="Sheets and catalogues" data-play78-es="Fichas y cat&aacute;logos">Schede e cataloghi</span></a></li>
<li><a href="/local-video/catalogo.html"><span class="p120CatName" data-play78-it="Cortometraggi" data-play78-en="Short films" data-play78-es="Cortometrajes">Cortometraggi</span><span class="p120CatNote" data-play78-it="Da vedere qui" data-play78-en="Watch here" data-play78-es="Para ver aqu&iacute;">Da vedere qui</span></a></li>
<li><a href="/novita/"><span class="p120CatName" data-play78-it="Novit&agrave;" data-play78-en="New" data-play78-es="Novedades">Novit&agrave;</span><span class="p120CatNote" data-play78-it="Uscite recenti" data-play78-en="Recent releases" data-play78-es="Estrenos recientes">Uscite recenti</span></a></li>
<li><a href="/local-video/catalogo.html#sources113"><span class="p120CatName" data-play78-it="Fonti ufficiali" data-play78-en="Official sources" data-play78-es="Fuentes oficiales">Fonti ufficiali</span><span class="p120CatNote" data-play78-it="Dove vederli legalmente" data-play78-en="Where to watch legally" data-play78-es="D&oacute;nde verlos legalmente">Dove vederli legalmente</span></a></li>
</ul>
</section>
"""


def image_size(path: Path):
    b = path.read_bytes()
    head = b[:32]
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        chunk = head[12:16]
        if chunk == b"VP8X":
            return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
        if chunk == b"VP8 ":
            return (int.from_bytes(b[26:28], "little") & 0x3FFF,
                    int.from_bytes(b[28:30], "little") & 0x3FFF)
        if chunk == b"VP8L":
            bits = int.from_bytes(b[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    if head[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB):
                return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    if b[:4] == b"<svg" or b"<svg" in b[:400]:
        text = b.decode("utf-8", "ignore")
        w = re.search(r'<svg[^>]*\swidth="([\d.]+)', text)
        h = re.search(r'<svg[^>]*\sheight="([\d.]+)', text)
        if w and h:
            return int(float(w.group(1))), int(float(h.group(1)))
        vb = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', text)
        if vb:
            return int(float(vb.group(1))), int(float(vb.group(2)))
    return None


def dedup_palette() -> str:
    blocks = {}
    for layer, pattern in CASTLES.items():
        files = list((pub / layer).glob(pattern))
        assert len(files) == 1, (layer, files)
        text = files[0].read_text(encoding="utf-8")
        m = re.search(re.escape(PALETTE_SEL) + r"\{([^}]*)\}", text)
        assert m, f"palette non trovata in {files[0]}"
        decls = []
        for raw in m.group(1).split(";"):
            if ":" in raw:
                prop, value = raw.split(":", 1)
                decls.append((prop.strip(), value.strip()))
        blocks[layer] = (files[0], text, m, decls)

    winner = {}
    for layer in CASTLES:
        for prop, _ in blocks[layer][3]:
            winner[prop] = layer

    removed = 0
    for layer, (path, text, m, decls) in blocks.items():
        keep = [(p, v) for p, v in decls if winner[p] == layer]
        removed += len(decls) - len(keep)
        body = "".join(f"{p}:{v};" for p, v in keep)
        path.write_text(text[: m.start(1)] + body + text[m.end(1):], encoding="utf-8")
    return f"palette: {len(winner)} proprieta', {removed} dichiarazioni duplicate rimosse"


def local_size(tag: str, base: Path):
    m = re.search(r'\ssrc="([^"]+)"', tag)
    if not m:
        return None
    ref = m.group(1)
    if ref.startswith(("http://", "https://", "data:")):
        return None
    target = (pub / ref.lstrip("/")).resolve() if ref.startswith("/") else (base / ref).resolve()
    try:
        target.relative_to(pub.resolve())
    except ValueError:
        return None
    if not target.is_file():
        return None
    return image_size(target)


def install() -> None:
    out = pub / "play120"
    out.mkdir(exist_ok=True)
    for name in ("editorial.css", "search-bridge.js"):
        shutil.copy2(src / name, out / name)

    print("PASS", dedup_palette())

    dims = h1 = band = bridge = 0
    for f in sorted(pub.rglob("*.html")):
        t = f.read_text(encoding="utf-8")
        before = t

        def add_dims(m):
            nonlocal dims
            tag = m.group(0)
            if "width=" in tag and "height=" in tag:
                return tag
            size = local_size(tag, f.parent)
            if not size:
                return tag
            dims += 1
            return tag.replace("<img", f'<img width="{size[0]}" height="{size[1]}"', 1)

        t = IMG_TAG.sub(add_dims, t)

        if t.count("<h1") > 1:
            t, n = H1_HERO.subn(r'<h2 id="name18">\1</h2>', t)
            h1 += n

        if f.parent == pub and f.name == "index.html":
            t = t.replace('<button class="play120Btn" type="submit"',
                          '<button class="play120Btn" id="p120go" type="submit"', 1)
            anchor = '<div class="play86Links">' if '<div class="play86Links">' in t else '<div id="ga17home">'
            if "play120Band" not in t and anchor in t:
                t = t.replace(anchor, BAND + anchor, 1)
                band += 1
            def mark(m):
                attrs = m.group(1)
                if "play120" in attrs:
                    return m.group(0)
                cls = re.search(r'class="([^"]*)"', attrs)
                if cls:
                    return f'<body{attrs.replace(cls.group(0), f'class="{cls.group(1)} play120"', 1)}>'
                return f'<body{attrs} class="play120">'

            t = re.sub(r"<body([^>]*)>", mark, t, count=1)
            if 'href="/play120/editorial.css"' not in t:
                link = '<link rel="stylesheet" href="/play120/editorial.css">'
                if '<link rel="stylesheet" href="/play118/contrast.css">' in t:
                    t = t.replace('<link rel="stylesheet" href="/play118/contrast.css">',
                                  link + '<link rel="stylesheet" href="/play118/contrast.css">', 1)
                else:
                    t = t.replace("</head>", link + "</head>", 1)

        if f.name == "catalogo.html" and f.parent.name == "local-video":
            if 'src="/play120/search-bridge.js"' not in t:
                t = t.replace("</body>", '<script src="/play120/search-bridge.js" defer></script></body>', 1)
                bridge += 1

        if t != before:
            f.write_text(t, encoding="utf-8")

    print(f"PASS Play120: {dims} immagini dimensionate, {h1} titoli hero da h1 a h2, "
          f"fascia editoriale su {band} home, ponte ricerca su {bridge} catalogo")


if __name__ == "__main__":
    install()
