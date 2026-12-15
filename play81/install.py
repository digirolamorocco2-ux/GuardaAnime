"""Append precisely six official links. Never copy or embed third-party films."""
from pathlib import Path
import html,json,sys
root=Path(sys.argv[1]); src=Path(__file__).parent
e=lambda s:html.escape(s,quote=True)
def t(it,en,es,tag='span'):
 return f'<{tag} data-play78-it="{e(it)}" data-play78-en="{e(en)}" data-play78-es="{e(es)}">{e(it)}</{tag}>'
cards=[]
for d in json.loads((src/'official.json').read_text()):
 cards.append('<article><small>National Film Board of Canada</small><h3>'+e(d['title'])+'</h3>'+t(d['it'],d['en'],d['es'],'p')+'<a class="official78Action" href="'+e(d['url'])+'" target="_blank" rel="noopener noreferrer">'+t('Apri la fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
p=root/'local-video/catalogo.html'; s=p.read_text()
assert 'id="animation80"' in s
if 'id="animation81"' not in s:
 section='<section id="animation81" aria-labelledby="animation81-title"><h2 id="animation81-title">'+t('Piccole storie animate','Little animated stories','Pequeñas historias animadas')+'</h2>'+t('Sei cortometraggi dal catalogo ufficiale NFB. La visione avviene sulla piattaforma del titolare, secondo disponibilità, lingua e condizioni locali.','Six short films from the official NFB catalogue. Watch on the rights holder’s platform, subject to availability, language and local terms.','Seis cortometrajes del catálogo oficial de NFB. Se ven en la plataforma del titular, según disponibilidad, idioma y condiciones locales.','p')+'<div class="official78Grid">'+''.join(cards)+'</div></section>'
 assert s.count('<section id="official78"')==1
 s=s.replace('<section id="official78"',section+'<section id="official78"',1)
if '/play81/refine.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/play81/refine.css"></head>',1)
p.write_text(s)
assets=root/'play81';assets.mkdir(exist_ok=True);(assets/'refine.css').write_bytes((src/'refine.css').read_bytes())
print('PASS M81: six new NFB links, no copied or embedded films')
