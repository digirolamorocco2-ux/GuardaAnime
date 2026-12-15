"""One authoritative featured data set, existing attributions and external source."""
from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]); src=Path(__file__).parent
local=root/'local-video'
manifest=json.loads((local/'manifest.json').read_text())
assert len(manifest)==21 and len({x['slug'] for x in manifest})==21
by_slug={x['slug']:x for x in manifest}
featured=[]
for slug,stamp,story in [
 ('spring','In evidenza','Una giovane pastora e il suo cane risvegliano gli spiriti della montagna. Il loro viaggio porta con sé la primavera.'),
 ('wing-it','Pausa comica','Un ingegnere e un aspirante pilota decollano per errore su una navetta fuori controllo.'),
 ('caminandes-3','Sulla neve','Un lama e un piccolo pinguino si contendono l’ultima bacca nella neve.')]:
    d=by_slug[slug]; m,s=divmod(d['duration'],60); href='/local-video/'+slug+'.html'
    featured.append(dict(slug=slug,title=d['title'],poster='/local-video/'+d['poster'],href=href,
        creditHref=href+'#crediti-play',meta=d['info'].rsplit(' · ',1)[0]+f' · {m} min {s:02d} s',story=story,stamp=stamp))
asset=root/'play76'; asset.mkdir(exist_ok=True)
for f in ('carousel.js','carousel.css'):shutil.copy2(src/f,asset/f)
style='<link rel="stylesheet" href="/play76/carousel.css">'
def once(s,pattern,repl):
    out,n=re.subn(pattern,repl,s,flags=re.S);assert n==1,(pattern,n);return out
def add_style(s):
    assert '</head>' in s
    return s if style in s else s.replace('</head>',style+'</head>',1)
theme=root/'cinema18/theme.js'; old=theme.read_text()
if ' const spot=' in old:
    a=old.index(' const spot=');b=old.index(' const shelf=',a);theme.write_text(old[:a]+old[b:])
count=0
for f in root.rglob('*.html'):
    s=f.read_text()
    if 'class="spot18"' not in s:continue
    if 'id="featured76Data"' in s:continue
    i=s.index('<section class="spot18"');j=s.index('</section>',i)+len('</section>')
    hero=s[i:j];d=featured[0];esc=html.escape
    hero=hero.replace('class="spot18"','class="spot18" data-play76-featured="true" data-issue="0" role="region"',1)
    hero=once(hero,r'(id="cover18"[^>]*?src=")[^"]+(")',lambda m:m[1]+esc(d['poster'])+m[2])
    for key,tag,selector in [('title','h1','id="name18"'),('meta','div','id="meta18"'),('story','p','id="story18"'),('stamp','div','class="stamp18"')]:
        hero=once(hero,rf'(<{tag} {selector}[^>]*>).*?(</{tag}>)',lambda m:m[1]+esc(d[key])+m[2])
    hero=once(hero,r'(id="watch18" href=")[^"]+(")',lambda m:m[1]+esc(d['href'])+m[2])
    hero=hero.replace('class="arrival27"','class="arrival27" hidden',1)
    hero=hero.replace('class="slides18"','class="slides18" hidden',1).replace('class="arrows18"','class="arrows18" hidden',1)
    hero=hero.replace('<div class="copy18"','<span class="coverFallback76" aria-hidden="true">Copertina non disponibile</span><div class="copy18"',1)
    # Keep positioned buttons unchanged; link sits with the editorial copy.
    marker='</div>\n</div>\n<div class="slides18"'
    assert marker in hero,f
    hero=hero.replace(marker,'</div><a id="credits76" class="credits76Jump" href="'+d['creditHref']+'">Crediti e fonte</a>\n</div>\n<div class="slides18"',1)
    tail=s[j:]
    if tail.startswith('<script>') and "const spot=document.querySelector('.spot18'),cover=" in tail[:250]:
        tail=tail[tail.index('</script>')+9:]
    payload=json.dumps(featured,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    s=s[:i]+hero+'<script type="application/json" id="featured76Data">'+payload+'</script>'+tail
    s=add_style(s).replace('</head>','<script defer src="/play76/carousel.js"></script></head>',1)
    f.write_text(s);count+=1
assert count or 'id="featured76Data"' in (root/'index.html').read_text()
for d in manifest:
    f=local/(('index' if d['slug']=='morevna-3' else d['slug'])+'.html')
    s=f.read_text()
    if 'id="crediti-play"' not in s:
        s=once(s,r'<section>(\s*<h2>(?:Crediti(?: e licenza)?|Il cortometraggio)</h2>)',r'<section id="crediti-play" tabindex="-1">\1')
        s=once(s,r'(</video>)',r'\1<a class="credits76Jump" href="#crediti-play">Crediti e fonte</a>')
    f.write_text(add_style(s))
catalog=local/'catalogo.html';s=catalog.read_text()
if 'id="external76title"' not in s:
    section='<section class="external76" aria-labelledby="external76title"><h2 id="external76title">Da vedere sul sito ufficiale</h2><h3>Agent 327: Operation Barbershop · 2017</h3><p>Cortometraggio animato di Blender Studio. Visione sul sito ufficiale: nessuna copia ospitata da Play.</p><a href="https://studio.blender.org/projects/agent-327/" target="_blank" rel="noopener noreferrer">Apri su Blender Studio ↗</a><a href="https://studio.blender.org/projects/agent-327/pages/about/" target="_blank" rel="noopener noreferrer">Crediti e licenza (CC BY-ND) ↗</a></section>'
    s=once(s,r'</main>',section+'</main>')
catalog.write_text(add_style(s))
print('PASS Play76 installation:',count,'featured pages; 21 credits anchors; 1 external link')
