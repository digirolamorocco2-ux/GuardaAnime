"""Install new editorial nav CSS, accessible player metadata, and external official selection.
No video bytes or legacy inline scripts are changed. Install after Play73."""
from pathlib import Path
import json,re,html,sys,shutil
root=Path(sys.argv[1]);src=Path(__file__).parent
dest=root/'play78';dest.mkdir(exist_ok=True)
for f in ('refine.css','refine.js'):shutil.copy2(src/f,dest/f)
# Change only the literal fallback of initials; a real profile named G. A. retains GA.
for f in (root/'spazio27/front-4925fe19d308d1.js',root/'local-video/profile.js',root/'local-video/cinema21.js'):
 s=f.read_text()
 old="toUpperCase()||'GA'"
 new="toUpperCase()||'P'"
 assert old in s or new in s,f
 f.write_text(s.replace(old,new))
data=json.loads((src/'official.json').read_text());assert len(data)==6
assert len(set(d['url'] for d in data))==6
def tr(it,en,es,tag='span'):
 return f'<{tag} data-play78-it="{html.escape(it,quote=True)}" data-play78-en="{html.escape(en,quote=True)}" data-play78-es="{html.escape(es,quote=True)}">{html.escape(it)}</{tag}>'
cards=[]
for d in data:
 assert d['url'].startswith('https://')
 title=html.escape(d['title']);provider=html.escape(d['provider']);extra=' · '+html.escape(d['duration']) if d.get('duration') else ''
 license=' · '+html.escape(d['license']) if d.get('license') else ''
 description=tr(**d['description'],tag='p')
 cards.append(f'<article><small>{provider}{extra}{license}</small><h3>{title}</h3>{description}<a class="official78Action" href="{html.escape(d["url"],quote=True)}" target="_blank" rel="noopener noreferrer">{tr("Apri la fonte ufficiale","Open official source","Abrir fuente oficial")}</a></article>')
section='<section id="official78" aria-labelledby="official78-title"><h2 id="official78-title">'+tr('Film e serie su fonti ufficiali','Films and series on official sources','Películas y series en fuentes oficiales')+'</h2><p class="official78Notice">'+tr('Opere complete presso le fonti dei titolari o dei distributori. Si apre un sito esterno: disponibilità, lingua ed eventuali limiti dipendono dal servizio.','Complete works offered by rights holders or distributors. A separate site opens: availability, language and possible limits depend on that service.','Obras completas en fuentes de titulares o distribuidores. Se abre un sitio externo: disponibilidad, idioma y límites dependen del servicio.')+'</p><div class="official78Grid">'+''.join(cards)+'</div></section>'
catalog=root/'local-video/catalogo.html';s=catalog.read_text()
if 'id="official78"' not in s:
 assert s.count('</main>')==1
 catalog.write_text(s.replace('</main>',section+'</main>',1))
count=0
for f in root.rglob('*.html'):
 s=f.read_text()
 if 'data-dr-play="true"' not in s or '/play78/refine.css' in s or '</head>' not in s or '</body>' not in s:continue
 # Static head rules apply to all editorial pages, script last so existing nav and player groups are initialized.
 s=s.replace('</head>','<link rel="stylesheet" href="/play78/refine.css"></head>',1)
 s=s.replace('</body>','<script defer src="/play78/refine.js"></script></body>',1)
 f.write_text(s);count+=1
assert count or '/play78/refine.css' in (root/'index.html').read_text()
print('PASS Play78 installation:',count,'editorial pages; six external official titles; no new local media')
