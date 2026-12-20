"""Installare dopo Play122, prima di CSP99. Nessuna rete né azione Git."""
from pathlib import Path
import sys, json, re, hashlib, os
import layout, prepaint
from prepaint import _once, _between
from source_anchors import add_anchors

src=Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()

def compile_files(pub):
    text=(pub/'index.html').read_text()
    cat=(pub/'local-video/catalogo.html').read_text()
    if not ('class="play120Band"' in text and 'p122-sources-note' in cat):
        raise ValueError('Richiesta la build Play122 completa')
    items=json.loads((src/'home-sources.json').read_text())['items']
    approved_input=json.loads((src.parent/'play113/sources.json').read_text())['items']
    if len(items)!=7 or [(d['id'],d['kind'],d['channel']) for d in items]!=[(d['id'],d['kind'],d['channel']) for d in approved_input]:
        raise ValueError('Registro Play113 cambiato, riesaminare le fonti')
    for d in items:
        if d['external'] not in cat or d['href']!='/local-video/catalogo.html#p123-'+d['id']:
            raise ValueError('Riferimento non confermato nel catalogo')
    cat=add_anchors(cat,items)
    text,assets=prepaint.build(pub,text)
    text=_once(text,"function sync(){const home=location.pathname==='/';","function sync(){const home=location.pathname==='/'||location.pathname==='/index.html';")
    def asset(prefix,suffix,data):
        if isinstance(data,str): data=data.encode()
        name=f'{prefix}-{sha(data)[:14]}.{suffix}'
        assets[name]=data
        return name

    # Play55 riusa il trigger statico e conserva il gestore del dialogo di sistema.
    ctrl=next(k for k in assets if k.startswith('play123/controls-'))
    js=assets.pop(ctrl).decode()
    js=_once(js,"const trigger=document.createElement('button'),modal=", "const trigger=document.getElementById('playPrefsOpen'),modal=")
    js=_once(js,"trigger.textContent='⚙ '+lang.toUpperCase();","")
    text=_once(text,'/'+ctrl,'/'+asset('play123/controls','js',js))
    icon=asset('play123/rocco-sol','svg',(src/'rocco-sol-v2.svg').read_bytes())
    # IIFE iniziale: eliminare solo la costruzione runtime della barra. Conservare
    # scaffali, cronologia, azioni, controlli tastiera, profili e dati dell'app.
    refs=re.findall(r'<script src="/(spazio27/front-[0-9a-f]{14}\.js)"',text)
    if len(refs)!=1 or text.count('/'+refs[0])!=2: raise ValueError('front/preload inatteso')
    front=(pub/refs[0]).read_text()
    if sha(front.encode())[:14] not in refs[0]:raise ValueError('front non corrispondente')
    front=_between(front," const nav=document.querySelector('.mast18 nav'),logo=", " const shelf=document.querySelector('#ga17home .ga17')", "")
    front=_between(front," const nav=document.querySelector('.bar18 nav'),toggle=", " const form=document.querySelector('.rc14-section form');","")
    front=_between(front," const quick=E('a',initials(get('ga.profile')", " if(!form)return;", " const quick=document.querySelector('#p123nav .avatar19');\n")
    front=_once(front,"document.querySelector('.brand18').focus()", "document.getElementById('p123home').focus()")
    # Keep manual lock discoverable under the native disclosure, even with a PIN.
    front=_once(front,"if(pinOn)quick.after(button('Blocca',S.lock,'lock27'))","if(pinOn)document.getElementById('p123theme').append(button('Blocca',S.lock,'lock27'))")
    text=text.replace('/'+refs[0],'/'+asset('spazio27/front','js',front))
    # Play76 and Play101 otherwise both handle a swipe. Keep Play76 image error
    # handling, leaving interactions and real credits to Play101 on this Home.
    carousel=(pub/'play76/carousel.js').read_text()
    carousel=_between(carousel,'  const select = (i, animate = true) => {','  select(0, false);','  imageState();\n')
    carousel=_once(carousel,'  select(0, false);','')
    carousel=carousel.replace('.hidden = false;', '.hidden = true;')
    text=_once(text,'src="/play76/carousel.js"',f'src="/{asset("play123/cover","js",carousel)}"')
    # Home only. Replace the late Nav91 pass with build-time markup + interactions.
    ui=asset('play123/home','js',(src/'home.js').read_bytes())
    text=_once(text,'src="/play91/nav.js"',f'src="/{ui}"')
    # The portal and app keep their own routes and event targets.
    a=text.index('<header class="mast18">')
    b=text.index('<section class="spot18"',a)
    end=text.index('</header>',b)
    panel=layout.header(text[a:b],cat,icon)
    hero=layout.feature(text[b:end])
    h1='<h1 id="p123title" data-play93-skip>'+layout.words('Film e Serie TV','Movies & TV Series','Películas y Series')+'</h1>'
    hero=_once(hero,'<div class="stamp18">',h1+'<div class="stamp18">')
    text=text[:a]+'<header class="mast18" id="p123mast">'+panel+hero+text[end:]
    a=text.index('<div class="play86Intro">')
    b=text.index('<div id="ga17home">',a)
    text=text[:a]+layout.official(items)+text[b:]
    text=_once(text,'<body class="play120">','<body class="play120" id="p123">')
    # Search and translated menu, rendered in the same layout on the first frame.
    css=asset('play123/home','css',(src/'home.css').read_bytes())
    cat_css=asset('play123/anchor','css',(src/'anchor.css').read_bytes())
    for tag in ('<link rel="stylesheet" href="/play120/editorial.css">','<link rel="stylesheet" href="/play118/contrast.css">'):
        text=_once(text,tag,'')
    text=_once(text,'<script data-p123-boot>',f'<link rel="stylesheet" href="/play118/contrast.css"><link rel="stylesheet" href="/{css}"><script data-p123-boot>')
    cat=_once(cat,'</head>',f'<link rel="stylesheet" href="/{cat_css}"></head>')
    # Skip to the official shelf, still the first element in the original main.
    assets['index.html']=text.encode()
    assets['local-video/catalogo.html']=cat.encode()
    return assets

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.play123tmp')
    with tmp.open('xb') as f:f.write(data)
    os.replace(tmp,path)

def install(root):
    pub=root/'public'
    key=root/'.play123-local.json'
    if key.exists():
        record=json.loads(key.read_text())
        if not all((pub/n).is_file() and sha((pub/n).read_bytes())==d for n,d in record['out'].items()):
            raise ValueError('Build già modificata, ripartire da una copia pulita')
        if record['module']!=module_sha():raise ValueError('Modulo cambiato, usare un nuovo albero')
        print('Play123 già applicato e identico');return
    changes=compile_files(pub)
    originals=['index.html','local-video/catalogo.html']
    for n in changes:
        if n not in originals and (pub/n).exists():raise FileExistsError(n)
    # This file stays outside public. A verified full rollback uses the clean build.
    before={n:sha((pub/n).read_bytes()) for n in originals}
    for n,data in changes.items():write(pub/n,data)
    record={'module':module_sha(),'before':before,'out':{n:sha(b) for n,b in changes.items()}}
    write(key,json.dumps(record,indent=2).encode())
    print('PASS Play123 — Home statica, sette destinazioni, risorse con hash',len(changes)-2)

def module_sha():
    names=['install.py','layout.py','home.js','home.css','prepaint.py','anchor.css','source_anchors.py','home-sources.json','rocco-sol-v2.svg']
    return sha(''.join(sha((src/n).read_bytes()) for n in names).encode())
if __name__=='__main__':install(Path(sys.argv[1]).resolve())
