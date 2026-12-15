"""Metadata, native navigation and video sitemap; no changes to media, profiles or rights."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from html.parser import HTMLParser
from xml.sax.saxutils import escape as xml_escape
import html,json,re,shutil,sys
root=Path(sys.argv[1]); src=Path(__file__).parent
origin='https://play.digirolamorocco.com'; local=root/'local-video'
manifest=json.loads((local/'manifest.json').read_text()); assert len(manifest)==22 and len({d['slug'] for d in manifest})==22
E=lambda s:html.escape(str(s),quote=True)
class Video(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True); self.items=[]
 def handle_starttag(self,tag,attrs):
  if tag=='video' and dict(attrs).get('data-slug'):self.items.append(dict(attrs))
def meta(key,content,prop=False):return '<meta '+('property' if prop else 'name')+'="'+E(key)+'" content="'+E(content)+'">'
def tr(tag,it,en,es):return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
def tag_value(tag,k):
 m=re.search(r'\b'+k+r'\s*=\s*(["\'])(.*?)\1',tag,re.I|re.S);return html.unescape(m[2]) if m else ''
def head(s,title,path,desc,image=None,film=False):
 a,b=s.split('</head>',1); url=origin+path
 # Only metadata in the head is replaced; script/style blocks are not touched.
 protect=re.split(r'(<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>|<!--.*?-->)',a,flags=re.I|re.S)
 managed={'description','og:title','og:type','og:url','og:description','og:image','og:site_name','twitter:card','twitter:title','twitter:description','twitter:image'}
 for i in range(0,len(protect),2):
  x=protect[i];x=re.sub(r'<meta\b[^>]*>',lambda m:'' if (tag_value(m[0],'name') or tag_value(m[0],'property')).lower() in managed else m[0],x,flags=re.I)
  x=re.sub(r'<link\b[^>]*>',lambda m:'' if tag_value(m[0],'rel').lower()=='canonical' else m[0],x,flags=re.I)
  x=re.sub(r'<title>.*?</title>',lambda m:'<title>'+E(title)+'</title>',x,flags=re.I|re.S);protect[i]=x
 a=''.join(protect);assert a.count('<title>')==1
 tags='<link rel="canonical" href="'+url+'">'+meta('description',desc)+meta('og:title',title,True)+meta('og:description',desc,True)+meta('og:type','video.other' if film else 'website',True)+meta('og:url',url,True)+meta('og:site_name','Play',True)+meta('twitter:card','summary_large_image' if image else 'summary')
 if image:tags+=meta('og:image',image,True)+meta('twitter:image',image)
 tags+=meta('twitter:title',title)+meta('twitter:description',desc)
 if '/play86/refine.css' not in a:tags+='<link rel="stylesheet" href="/play86/refine.css">'
 return a+tags+'</head>'+b
pages=[('index.html','/','Play · Film e serie | Digirolamo Rocco','Film e cortometraggi locali con fonti e crediti, schede anime e collegamenti ufficiali. Scegli cosa guardare su Play.'),('anime/index.html','/anime/','Catalogo anime | Play','Esplora schede anime per titolo, anno e genere. Consulta le fonti e i collegamenti ufficiali disponibili.'),('local-video/catalogo.html','/local-video/catalogo','Film e cortometraggi | Play','22 video locali con crediti, licenze e fonti; altri cortometraggi ed episodi disponibili sui siti ufficiali.'),('local-video/episodi.html','/local-video/episodi','Episodi e fonti ufficiali | Play','Scopri gli episodi disponibili in locale e i collegamenti alle piattaforme ufficiali. Disponibilità e condizioni dipendono dalla fonte.')]
for file,path,title,desc in pages:
 p=root/file;s=p.read_text();s=head(s,title,path,desc)
 if file in ('index.html','anime/index.html'):
  # The old hidden detail heading remains in its conditional detail view.
  if 'class="play86Intro"' not in s:
   anime=file.startswith('anime/')
   title_text=tr('h1','Catalogo anime' if anime else 'Film e serie','Anime catalogue' if anime else 'Films and series','Catálogo de anime' if anime else 'Películas y series')
   description=tr('p','Schede, titoli alternativi e fonti ufficiali.' if anime else 'Cortometraggi da vedere qui e nuove storie da scoprire sulle fonti ufficiali.','Entries, alternative titles and official sources.' if anime else 'Short films to watch here and stories to discover on official sites.','Fichas, títulos alternativos y fuentes oficiales.' if anime else 'Cortometrajes para ver aquí y nuevas historias en fuentes oficiales.')
   destination='/' if anime else '/anime/'
   first=tr('span','Home' if anime else 'Catalogo anime','Home' if anime else 'Anime catalogue','Inicio' if anime else 'Catálogo de anime')
   second=tr('span','Film e cortometraggi','Films and shorts','Películas y cortos')
   third=tr('span','Titoli celebri e archivi','Familiar titles and archives','Títulos conocidos y archivos')
   intro=f'<div class="play86Intro">{title_text}{description}<div class="play86Links"><a href="{destination}">{first}</a><a href="/local-video/catalogo">{second}</a><a href="/local-video/catalogo#official86">{third}</a></div></div>'
   assert s.count('<div id="browseView">')==1;s=s.replace('<div id="browseView">','<div id="browseView">'+intro,1)
  s=s.replace('Apri il catalogo dei 21 video locali','Apri il catalogo dei 22 video locali').replace('21 local videos','22 local videos').replace('21 vídeos locales','22 vídeos locales')
 if file=='local-video/catalogo.html' and 'id="official86"' not in s:
  cards=[];items=json.loads((src/'official.json').read_text());assert len(items)==7
  for d in items:
   assert d['url'] not in s and d['url'].startswith('https://')
   if d['type']=='official':
    assert re.fullmatch(r'https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}',d['url'])
    action=tr('span','Guarda sul canale ufficiale','Watch on official channel','Ver en el canal oficial');label=''
   else:
    assert d['type']=='archive' and urlsplit(d['url']).netloc in ('orange.blender.org','commons.wikimedia.org')
    action=tr('span','Archivio e download','Archive and download','Archivo y descarga')
    label='<p class="play86Rights">'+E(d['license'])+' · <a href="'+E(d['evidence'])+'" target="_blank" rel="noopener noreferrer">'+tr('span','Diritti','Rights','Derechos')+'</a></p>'
   cards.append('<article><small>'+E(d['provider'])+'</small><h3>'+E(d['title'])+'</h3>'+tr('p',d['it'],d['en'],d['es'])+label+'<a class="play86OfficialAction" href="'+E(d['url'])+'" target="_blank" rel="noopener noreferrer">'+action+'</a></article>')
  block='<section id="official86" aria-labelledby="official86-title"><h2 id="official86-title">'+tr('span','Titoli celebri e archivi','Familiar titles and archives','Títulos conocidos y archivos')+'</h2>'+tr('p','Cinque opere sui canali dei titolari e due archivi con indicazioni sui diritti. Play non ospita questi file: disponibilità, lingua e condizioni dipendono dalla fonte.','Five works on rights holders’ channels and two archives with rights information. Play does not host these files: availability, language and terms depend on the source.','Cinco obras en canales oficiales y dos archivos con información de derechos. Play no aloja estos archivos: disponibilidad, idioma y condiciones dependen de la fuente.')+'<div class="official78Grid">'+''.join(cards)+'</div></section>'
  assert s.count('<section class="external76"')==1;s=s.replace('<section class="external76"',block+'<section class="external76"',1)
 p.write_text(s)
rows=[]
for d in manifest:
 slug=d['slug'];assert re.fullmatch(r'[a-z0-9-]+',slug)
 file='index.html' if slug=='morevna-3' else slug+'.html'; path='/local-video/' if slug=='morevna-3' else '/local-video/'+slug
 p=local/file;s=p.read_text();v=Video();v.feed(s);assert len(v.items)==1 and v.items[0]['data-slug']==slug,(file,v.items)
 attrs=v.items[0];media=urljoin(origin+path,attrs['src']);poster=urljoin(origin+path,attrs['poster']);assert media==origin+'/local-video/'+slug+'.webm' and urlsplit(poster).netloc==urlsplit(origin).netloc
 desc=d.get('story') or d['info']; assert desc and d['title'] and 0<d['duration']<=28800
 s=head(s,d['title']+' | Play',path,desc,poster,True);p.write_text(s)
 # Publish only verified catalogue fields; no invented upload/publication dates or ratings.
 def x(tag,value):return '<'+tag+'>'+xml_escape(str(value))+'</'+tag+'>'
 rows.append('<url>'+x('loc',origin+path)+'<video:video>'+x('video:thumbnail_loc',poster)+x('video:title',d['title'])+x('video:description',desc)+x('video:content_loc',media)+x('video:duration',d['duration'])+'</video:video></url>')
(root/'sitemap-play-videos.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'+'\n'.join(rows)+'\n</urlset>\n')
# Preserve all nine pre-existing anime sitemap shards, add only the video sitemap.
# The production generator is the RC12 source, not a local mock.
p=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'anime-pages.mjs';code=p.read_text()
old="if(!index)return xml('sitemapindex',Array.from({length:9},(_,i)=>'<sitemap><loc>'+escape(origin+'/sitemap-'+(i+1)+'.xml')+'</loc></sitemap>').join(''));"
new=old[:-2]+"+'<sitemap><loc>'+escape(origin+'/sitemap-play-videos.xml')+'</loc></sitemap>');"
if new not in code:assert code.count(old)==1; p.write_text(code.replace(old,new,1))
out=root/'play86';out.mkdir(exist_ok=True);shutil.copy2(src/'refine.css',out/'refine.css')
print('PASS Play86: 26 pages with unique canonical/metadata, 22 actual media entries, 9 previous sitemap shards kept, no media or profile changes')
