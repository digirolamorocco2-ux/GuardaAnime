"""Markup di Home. Le alternative linguistiche vengono selezionate dal CSS critico."""
from html import escape as esc
import re

LANGS = ('it','en','es')
def words(it, en, es):
    return ''.join(f'<span class="p123-{l}" lang="{l}">{esc(s)}</span>' for l,s in zip(LANGS,(it,en,es)))

def link(url, label, attrs=''):
    return f'<a {attrs} href="{esc(url)}">{words(*label) if isinstance(label,tuple) else esc(label)}</a>'

def header(old, catalog, icon):
    form=old[old.index('<form '):old.index('</form>')+7]
    original=old.split('<nav>',1)[1].split('</nav>',1)[0]
    theme=re.search(r'<button id="theme".*?</button>',original)[0]
    # Keep application event targets. Secondary routes can always be followed without JS.
    original=original.replace(theme,'').replace('<button type="button" data-view="top"', '<button class="brand18 play91-brand" type="button" data-view="top"',1)
    original=original.replace('<div class="drPrefs58Slot play91-prefs"></div>','')
    title=words('Navigazione principale','Main navigation','Navegación principal')
    categories=[
      ('/film/',('Film','Films','Películas')),('/serie-tv/',('Serie TV','TV series','Series')),
      ('/anime/','Anime'),('/local-video/catalogo.html',('Cortometraggi','Shorts','Cortos')),
      ('/novita/',('Novità','New','Novedades')),('/local-video/catalogo.html#sources113',('Fonti ufficiali','Official sources','Fuentes oficiales'))]
    menu=[
      (('Guarda','Watch','Ver'),[('/local-video/catalogo.html',('Catalogo video','Video catalogue','Catálogo de vídeos')),('/guarda/',('Episodi ufficiali','Official episodes','Episodios oficiales')),('/local-video/episodi.html',('Guida episodi','Episode guide','Guía de episodios')),('/local-video/episodi.html?tipo=link',('Distributori','Distributors','Distribuidores')),('/local-video/catalogo.html#official78',('Video sui siti ufficiali','Videos on official sites','Vídeos en sitios oficiales'))]),
      (('Serie e fumetti','Series and comics','Series y cómics'),[categories[5],('/serie-locali/',('Serie locali','Local series','Series locales')),('/serie-locali/#leggi',('Fumetti','Comics','Cómics')),('/local-video/catalogo.html#official86',('Titoli e archivi','Titles and archives','Títulos y archivos'))]),
      (('Scopri','Discover','Explorar'),[categories[4],categories[3],('/cinema','Cinema'),('/prossimamente',('In arrivo','Coming soon','Próximamente')),('/calendario',('Calendario','Calendar','Calendario')),('/scopri/#calcio',('Calcio','Football','Fútbol'))]),
      (('Il tuo spazio','Your space','Tu espacio'),[('/profilo',('Profilo','Profile','Perfil')),('/local-video/catalogo.html?tipo=resume',('Riprendi','Resume','Continuar')),('/local-video/catalogo.html?tipo=saved',('La mia lista','My list','Mi lista')),('/preferiti',('Anime preferiti','Favourite anime','Anime favoritos')),('/local-video/catalogo?collection=saved#play87-search',('Video preferiti','Favourite videos','Vídeos favoritos'))])]
    groups=''.join('<div><strong>'+words(*k)+'</strong>'+''.join(link(*x) for x in group)+'</div>' for k,group in menu)
    cats=''.join('<li><a href="'+u+'">'+(words(*v) if isinstance(v,tuple) else v)+'</a></li>' for u,v in categories)
    return f'''<div class="bar18" id="p123bar">
<nav id="p123nav" class="play91-nav" aria-labelledby="p123navName" data-play93-skip data-play94-skip>
<span class="p123sr" id="p123navName">{title}</span>
<a class="play104-portal-link" href="https://digirolamorocco.com/"><img src="/{icon}" width="34" height="34" decoding="async" alt=""><span><span class="p123sr">Home </span>Digirolamo Rocco</span></a>
<div class="p123links"><a id="p123home" href="/" aria-current="page">Play</a><ul>{cats}</ul></div>
<details id="p123more"><summary>{words('Menu','Menu','Menú')}<i aria-hidden="true"></i></summary><div id="nav19">
{groups}<div id="p123theme">{theme}<span>{words('Cambia tema','Change theme','Cambiar tema')}</span></div></div></details>
<button id="playPrefsOpen" type="button" aria-haspopup="dialog" aria-labelledby="p123prefslabel"><span id="p123prefslabel" class="p123sr">{words('Aspetto e lingua','Appearance and language','Aspecto e idioma')}</span>{words('IT','EN','ES')}</button>
<a class="avatar19" href="/profilo"><span class="p123sr">{words('Profilo','Profile','Perfil')}</span></a>
<div id="p123legacy" hidden>{original}</div>
<div class="drPrefs58Slot play91-prefs" hidden></div></nav>
<div id="p123find">
<button type="button" id="p123mode" aria-pressed="false" aria-labelledby="p123scope p123opt"><span class="p123sr" id="p123scope">{words('Cambia ricerca','Switch search','Cambiar búsqueda')}</span><span id="p123opt">{words('Video','Videos','Vídeos')}</span><i aria-hidden="true"></i></button>
<form id="p123catalog" action="/local-video/catalogo.html" method="get" role="search" data-play93-skip data-play94-skip>
<label for="p120q" id="p123label">{words('Cerca nel catalogo','Search the catalogue','Buscar en el catálogo')}</label>
<input id="p120q" name="q" type="search" placeholder=" " autocomplete="off" maxlength="160" role="combobox" aria-controls="p123hints" aria-autocomplete="list" aria-expanded="false">
<button id="p120go" type="submit">{words('Cerca','Search','Buscar')}</button><div id="p123hints" role="listbox" hidden></div>
</form>
<div id="p123anime" hidden>{form}</div></div></div>'''

def feature(old):
    # Keep the original, keyboard-friendly Play101 player links and carousel.
    old=old.replace('class="spot18"','class="spot18 hero101" id="p123hero"',1)
    old=old.replace('<div class="stamp18">In evidenza</div>', '<div class="stamp18">'+words('In evidenza','Featured','Destacado')+'</div>')
    old=old.replace('<div id="meta18">Fantasy · 7 min 44 s</div>','<div id="meta18">'+words('Film sul sito · licenza e crediti nella scheda','On-site film · licence and credits on its page','Película en el sitio · licencia y créditos en su ficha')+'</div>')
    old=re.sub(r'<p id="story18">.*?</p>', '<p id="story18">Fantasy · 7:44</p>',old,count=1)
    old=old.replace('>Guarda ora</a>','>'+words('Guarda ora','Watch now','Ver ahora')+'</a>',1)
    old=old.replace('>Tutti i video</a>','>'+words('Tutti i video','All videos','Todos los vídeos')+'</a>',1)
    old=old.replace('>Crediti e fonte</a>','>'+words('Crediti e fonte','Credits and source','Créditos y fuente')+'</a>',1)
    return old.replace('<div class="copy18"', '<div data-play93-skip class="copy18"',1)

def official(items):
    def item_link(i,label):
        return link(items[i]['href'],label, f'data-p123-id="{items[i]["id"]}"')
    cards=[]
    for i in [0,2,3,4,5,6]:
        d=items[i]
        title=d['title']
        alts=[d['meta'][l] for l in LANGS]
        links=item_link(i,title)
        if i==0:links+=item_link(1,('Raccolta 2','Collection 2','Colección 2'))
        channel=d['channel'].replace('Il Canale Pokémon Italiano Ufficiale','Pokémon Italia').replace('GUNDAM CHANNEL INTL','Gundam Channel Intl')
        cards.append(f'''<article data-group="{i}" data-provider="{esc(d['channel'])}"><div class="p123by">{esc(channel)}</div>
<h3>{links}</h3><div class="p123meta">{words(*alts)}</div></article>''')
    return f'''<section id="p123sources" aria-labelledby="p123st" data-play93-skip data-play94-skip>
<div class="p123heading"><h2 id="p123st">{words('Dai canali ufficiali','From official channels','De los canales oficiales')}</h2>
{link('/local-video/catalogo.html#sources113',('Tutte le fonti →','All sources →','Todas las fuentes →'))}</div>
<p>{words('Scegli un titolo, poi avvia il video dalla scheda. Disponibilità in Italia da verificare.','Choose a title, then start the video on its page. Availability in Italy is unconfirmed.','Elige un título y reproduce el vídeo desde su ficha. La disponibilidad en Italia está por confirmar.')}</p>
<div class="p123editions">{''.join(cards)}</div></section>'''
