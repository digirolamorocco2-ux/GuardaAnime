from pathlib import Path
import sys,os,subprocess,re,shutil,tempfile
base=Path(sys.argv[1])
root=base/'public'
css="""
.mast18 .brand18 strong{font:600 1.65rem/1.1 Georgia,serif!important;letter-spacing:-.05em!important}
.mast18 .brand18 img{display:none!important}
.mast18 .brand18 strong::before{content:"";display:inline-block;width:.43em;height:.43em;border-radius:50%;background:#df8050;margin-right:.32em;vertical-align:.12em}
#playPrefs{box-sizing:border-box;width:min(92vw,440px);padding:24px;border:1px solid #d5ccbc;border-radius:18px;color:#29241e;background:#faf8f3;font:16px/1.5 system-ui;box-shadow:0 12px 58px #1115}
#playPrefs::backdrop{background:#121822a8}
#playPrefs h2{color:inherit;font:2rem Georgia,serif;margin:0 0 16px}
#playPrefs :is(button,select,a){display:block;font:inherit;min-height:44px;margin:10px 0;color:#29241e;background:white;border-radius:8px;padding:10px 12px;border:1px solid #c5bcae;width:100%;box-sizing:border-box;text-align:left}
#playPrefs button:last-child{background:#753a24;color:#fff;text-align:center}
#playPrefs :focus-visible,#playPrefsOpen:focus-visible{outline:3px solid #e78d55;outline-offset:3px}
#playPrefsOpen{display:inline-flex!important;align-items:center;justify-content:center;min-height:42px;padding:5px 12px;border:1px solid currentColor;border-radius:99px;background:transparent;color:inherit;font:600 14px system-ui;cursor:pointer}
@media(prefers-reduced-motion:reduce){#playPrefs *{transition:none!important}}
"""
js=r"""
(()=>{
const key='play.language.v1', q=s=>document.querySelector(s);
let lang='it';try{lang=localStorage.getItem(key)||'it'}catch{}
if(!['it','en','es'].includes(lang))lang='it';
const t=(i,e,s)=>lang==='en'?e:lang==='es'?s:i;
const words={
'Catalogo':['Catalogue','Catálogo'],'Serie locali':['Local series','Series locales'],'Episodi':['Episodes','Episodios'],'Novità':['New','Novedades'],'In arrivo':['Coming soon','Próximamente'],'Calendario':['Calendar','Calendario'],'Preferiti':['Favourites','Favoritos'],'Cinema':['Cinema','Cine'],'Serie TV':['TV shows','Series de TV'],'Profilo':['Profile','Perfil'],'Menu':['Menu','Menú'],'Chiudi':['Close','Cerrar'],'Cerca':['Search','Buscar'],'Guarda ora':['Watch now','Ver ahora'],'Tutti i video':['All videos','Todos los vídeos'],'Guarda':['Watch','Ver'],'Leggi':['Read','Leer'],'Scopri':['Discover','Explorar'],'Guida episodi':['Episode guide','Guía de episodios'],'Episodi ufficiali':['Official episodes','Episodios oficiales'],'Fumetti':['Graphic Novels','Novelas gráficas'],'Catalogo anime':['Anime catalogue','Catálogo de anime'],'Film dal vero':['Live action','Acción real'],'Video locali':['Local videos','Vídeos locales'],'Link ai distributori':['Distributors','Distribuidores'],'Cambia tema':['Change theme','Cambiar tema'],'Apri il profilo':['Open profile','Abrir perfil'],'Home':['Home','Inicio'],'Cerca un anime per titolo, studio, genere o personaggio':['Search by title, studio, genre or character','Buscar por título, estudio, género o personaje']};
const translate=x=>words[x]?t(x,...words[x]):x;
const sync=()=>{
 const brand=q('.brand18 strong');
 if(brand&&brand.textContent!=='Play')brand.textContent='Play';
 const b=q('.brand18');if(b&&b.getAttribute('aria-label')!=='Play Home')b.setAttribute('aria-label','Play Home');
 if(document.title.includes('GuardaAnime'))document.title=document.title.replaceAll('GuardaAnime','Play');
 for(const el of document.querySelectorAll('.mast18 a,.mast18 button,nav a,nav button,nav h2,.mast18 input,.rc14-page a')){
  for(const node of el.childNodes)if(node.nodeType===3){const v=node.data.trim(),to=translate(v);if(v!==to)node.data=node.data.replace(v,to)}
  for(const attr of ['aria-label','title','placeholder']){let v=el.getAttribute(attr);if(v&&v!==translate(v))el.setAttribute(attr,translate(v))}
 }
};
const init=()=>{
 if(q('#playPrefs'))return;
 const trigger=document.createElement('button'),modal=document.createElement('dialog');
 const name=t('Impostazioni','Settings','Ajustes');
 trigger.id='playPrefsOpen';trigger.type='button';trigger.textContent='⚙ '+lang.toUpperCase();trigger.title=name;trigger.setAttribute('aria-label',name);trigger.setAttribute('aria-haspopup','dialog');
 modal.id='playPrefs';modal.setAttribute('aria-labelledby','playPrefsTitle');
 modal.innerHTML='<h2 id="playPrefsTitle">'+name+'</h2><label for="playLang">'+t('Lingua del menu','Menu language','Idioma del menú')+'</label><select id="playLang"><option value="it">Italiano</option><option value="en">English</option><option value="es">Español</option></select><p>'+t('La lingua dei film e delle schede resta quella disponibile.','Films and descriptions keep their available language.','Los vídeos y las fichas mantienen el idioma disponible.')+'</p><a href="/profilo">'+translate('Profilo')+'</a><a href="https://digirolamorocco.com/">Digirolamo Rocco</a><button type="button">'+translate('Chiudi')+'</button>';
 document.body.append(modal);
 const mount=()=>{const nav=q('.mast18 nav');if(nav&&!trigger.isConnected)nav.append(trigger)};
 mount();sync();
 q('#playLang').value=lang;
 q('#playLang').onchange=e=>{try{localStorage.setItem(key,e.target.value);location.reload()}catch{e.target.value=lang;modal.querySelector('p').textContent=t('Salvataggio non disponibile','Storage unavailable','No se puede guardar')}};
 trigger.onclick=()=>modal.showModal();modal.querySelector('button').onclick=()=>modal.close();
 let queued=false;
 new MutationObserver(()=>{if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;mount();sync()})}}).observe(document.body,{subtree:true,childList:true});
};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
"""
(root/'play55.js').write_text(js)
(root/'play55.css').write_text(css)
p=root/'index.html';s=p.read_text()
assert '</head>' in s
s=re.sub(r'<link[^>]+rel=["\x27]canonical["\x27][^>]*>', '',s,flags=re.I)
s=s.replace('</head>','<link rel="canonical" href="https://play.digirolamorocco.com/"><link rel="stylesheet" href="/play55.css"><script defer src="/play55.js"></script></head>',1)
s=re.sub(r'<title>[^<]*</title>','<title>Play · Film e serie | Digirolamo Rocco</title>',s,count=1)
p.write_text(s)
p=base/'rooms.mjs';s=p.read_text()
old="if(!u.pathname.startsWith(path))return site.fetch(req,env,ctx);"
assert old in s
s=s.replace(old,"""if(!u.pathname.startsWith(path)){
    if(u.hostname==='guardaanime.digirolamorocco.workers.dev' && /^\\/(anime\\/|sitemap(?:-\\d+)?\\.xml$|robots\\.txt$)/.test(u.pathname) && ['GET','HEAD'].includes(req.method)){
      u.hostname='play.digirolamorocco.com';
      return site.fetch(new Request(u,req),env,ctx);
    }
    return site.fetch(req,env,ctx);
  }""")
p.write_text(s)
subprocess.run(['node','--check',str(root/'play55.js')],check=True)
subprocess.run(['node','--check',str(p)],check=True)
if os.getenv('GA_STAGE') and os.getenv('GITHUB_ACTIONS'):
 import http.server,threading,functools
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 chrome=shutil.which('google-chrome') or shutil.which('chromium')
 assert chrome
 for width in [360,1280]:
  with tempfile.TemporaryDirectory() as prof:
   html=subprocess.check_output([chrome,'--headless','--no-sandbox','--disable-gpu','--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+prof,f'--window-size={width},850','--virtual-time-budget=3500','--dump-dom',f'http://127.0.0.1:{server.server_port}/'],timeout=45,text=True)
   assert 'id="playPrefsOpen"' in html and 'id="playLang"' in html and 'aria-label="Play Home"' in html
   print('Play navigation OK',width)
 server.shutdown()
