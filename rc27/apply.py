import re,sys,shutil,hashlib,base64,json
from pathlib import Path
src=Path(__file__).parent
root=Path(sys.argv[1])
target=root/'spazio27'
target.mkdir(exist_ok=True)
from chapters import append
chapters=append(root)
from films import install
install(src.parent/"film",root,reuse=True)
import official
import lean
indexes=lean.generate(root)
rows28=official.prepare(src,root)
head='<style>html.locked27 body>:not(.gate27):not(.modal27),html.leaving27 body{display:none!important}</style><script src="/spazio27/session.js?v=272"></script><link rel="stylesheet" href="/spazio27/profile.css?v=272">'
foot='<script src="/spazio27/interface.js?v=272"></script><script defer src="/spazio27/evening.js?v=272"></script>' 
def scope(s):
 s=re.sub(r'\b(?:window\.)?localStorage\.', 'window.gaStore27.',s)
 s=re.sub(r'\b(?:window\.)?sessionStorage\.', 'window.gaTemp27.',s)
 s=s.replace('search24:{q:','search24:{profile27:session27.active,q:').replace('const saved=history.state?.search24;', 'const saved=history.state?.search24?.profile27===session27.active?history.state.search24:null;')
 s=s.replace(" run(async () => {\n  const custom ="," let loading27;window.catalog27=()=>loading27??=run(async () => {\n  const custom =").replace("  else await restoreBundle();\n });","""  else await restoreBundle();
 });
 if(!session27.startedLocked){
  if(["/profilo","/profilo/"].includes(location.pathname)){
   $('q').addEventListener('focus',window.catalog27,{once:true});
   window.addEventListener('popstate',window.catalog27,{once:true});
   document.querySelectorAll('nav a,nav button').forEach(n=>n.addEventListener('click',()=>{if(!location.pathname.startsWith('/profilo'))window.catalog27()}))
  }else window.catalog27()
 }""")
 s=s.replace('resolve(request.result);','resolve(request?.result);')
 s=s.replace("if(key==='catalog'){","if(key==='catalog'){if(session27.active==='guest'||!session27.valid())throw Error('Apri un profilo locale per importare');").replace("bucket.put(raw,key)","bucket.put(raw,session27.active==='main'?key:key+'.'+session27.active)").replace("bucket.get('catalog')","session27.active==='guest'||!session27.valid()?undefined:bucket.get(session27.active==='main'?'catalog':'catalog.'+session27.active)").replace("bucket.delete('catalog')","session27.active==='guest'||!session27.valid()?undefined:bucket.delete(session27.active==='main'?'catalog':'catalog.'+session27.active)")
 return s
def html(s):
 s=re.sub(r'(<script [^>]*?src="(?:/|\./)[^"]+\.js)"',r'\1?v=27"',s)
 return s.replace('<meta charset="utf-8">','',1).replace('<head>','<head><meta charset="utf-8">'+head,1).replace('</body>',foot+'</body>').replace('| RC26','| RC28.5')
for path in root.rglob('*.js'):
 if path.parent!=target:path.write_text(scope(path.read_text()))
profile=root/'local-video/profile.js'
old=profile.read_text()
start=old.index(' function refresh(){',old.index(' const recent='))
end=old.index('})();',start)
profile.write_text(old[:start]+(src/'resume.js').read_text()+old[end:])
for path in root.rglob('*.html'):
 s=lean.patch(html(scope(official.replace(path.read_text()))),indexes)
 s=s.replace("filter.value==='resume'?!active:","filter.value==='resume'?(!active||(p?.at&&window.gaStore27.getItem('ga.hide28.'+card.dataset.slug)===String(p.at))):")
 if path.parent.name=='profilo':
  s=s.replace('id="cover18" src=', 'id="cover18" loading="lazy" src=').replace('fetchpriority="high"', 'fetchpriority="low"')
  s=re.sub('<script async src="https://www.gstatic.com/[^"]+"></script>','',s)
  s=s.replace('name="referrer" content="strict-origin-when-cross-origin"','name="referrer" content="no-referrer"')
  hashes=['\'sha256-'+base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()+"'" for attr,code in re.findall(r'<script([^>]*)>(.*?)</script>',s,re.S) if 'src=' not in attr and 'application/json' not in attr]
  csp="script-src 'self' "+' '.join(hashes)+";object-src 'none';base-uri 'none'"
  s=s.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="'+csp+'">')
 path.write_text(s)
for file in src.iterdir():
 if file.suffix in ('.js','.css'):shutil.copy2(file,target/file.name)
page=root.parent/'anime-pages.mjs'
page.write_text(html(scope(page.read_text())))
headers={'X-Frame-Options':'DENY','Content-Security-Policy':"frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'",'Permissions-Policy':'camera=(), microphone=(), geolocation=()'}
file=root/'_headers'
file.write_text(file.read_text().replace('/*\n','/*\n'+''.join(f'  {k}: {v}\n' for k,v in headers.items()),1))
worker=root.parent/'worker.mjs'
set_headers=''.join(f'pageResponse.headers.set("{k}","{v}");' for k,v in headers.items())
route='if (page) return animePage(request, env.ASSETS, page[1]);'
assert route in worker.read_text()
worker.write_text(worker.read_text().replace(route,'if(page){const reply=await animePage(request,env.ASSETS,page[1]);const pageResponse=new Response(reply.body,reply);'+set_headers+'return pageResponse}'))
books=json.loads(re.search('id="book22">(.*?)</script>',(root/'serie-locali/index.html').read_text(),re.S)[1])
js=target/'interface.js'
js.write_text(js.read_text().replace('BOOKS27',json.dumps([len(x['langs']['it']['pages'])-2 for x in books])))
movies=json.loads(re.search('id="data19">(.*?)</script>',(root/'index.html').read_text(),re.S)[1])
js=target/'evening.js'
js.write_text(js.read_text().replace('FILMS27',json.dumps([{k:f[k] for k in ('slug','duration','title')} for f in movies],ensure_ascii=False)))

# Compile the landing page. Keep existing assets for bookmarked sections.
for font in src.glob('*.woff'):shutil.copy2(font,target/font.name)
def bundle(name,body,ext):
 path='spazio27/'+name+'-'+hashlib.sha256(body.encode()).hexdigest()[:14]+'.'+ext
 (root/path).write_text(body)
 return '/'+path
home=root/'index.html'
import quick
s=quick.home(root,home.read_text())
preloads='<link rel="preload" as="image" href="/local-video/spring.webp" fetchpriority="high">'+''.join(f'<link rel="preload" href="/spazio27/{font}.woff" as="font" type="font/woff" crossorigin fetchpriority="low">' for font in ['barlowcondensed','dmsans'])
s=s.replace('<meta charset="utf-8">','<meta charset="utf-8">'+preloads,1)
s=s.replace('<html lang="it">','<html lang="it" data-ga-home>',1)
s=s.replace('<script src="/spazio27/session.js?v=272"></script>','<script>'+ (src/'session.js').read_text()+'</script>')
s=s.replace('Episodio 3 · 10 min · Audio inglese</div>','Fantasy · 7 min 44 s</div>',1)
s=s.replace('Una fiaba russa tra officine e giganti d’acciaio. Nel cuore della notte, Ivan affronta una macchina fuori controllo.</p>','Una giovane pastora e il suo cane risvegliano gli spiriti della montagna. Il loro viaggio porta con sé la primavera.</p>',1)
s=s.replace('<div class="stamp18">In evidenza','<div class="stamp18">In copertina  /  01',1)
s=s.replace('<div class="copy18"','<div class="arrival27" aria-hidden="true"><span><img src="/studio20/sign.svg" alt=""><b>Si va in scena</b></span></div><div class="flash27" aria-hidden="true"></div><div class="copy18"',1)
navigation=root/'local-video/navigation.js'
old=navigation.read_text()
old=old.replace("get('ga.video.'+f.slug)?.time>=2","get('ga.video.'+f.slug)?.time>=2&&(!get('ga.hide28.'+f.slug)||get('ga.hide28.'+f.slug)!==get('ga.video.'+f.slug)?.at)").replace("refresh();window.addEventListener('pageshow',refresh)","refresh();window.addEventListener('resume281',refresh);window.addEventListener('pageshow',refresh)")
navigation.write_text('(()=>{\n'+(src/'menu.js').read_text()+old[old.index(' const form=document.querySelector'):])
site=root/'serie-locali/site.js'
site.write_text(site.read_text().replace("path.startsWith(local+'episodi')?4","(path.startsWith(local+'episodi')||path.startsWith('/guarda'))?4").replace("[books,'Serie',","[books,'Leggi',"))
theme=(root/'cinema18/theme.js').read_text()
start=theme.index(' const spot=')
end=theme.index(' const shelf=',start)
controls=theme[start:end].replace('const spot=document.querySelector(\'.spot18\'),btns=', 'const btns=').replace(' choose(0);'," spot.dataset.issue='0';")
opening=(src/'opening.js').read_text().replace('// COVER_CONTROLS',controls)
end_hero=s.index('</section>',s.index('class="spot18"'))+10
s=s[:end_hero]+'<script>'+opening+'</script>'+s[end_hero:]
styles=re.findall(r'<link rel="stylesheet" href="/([^"?]+\.css)(?:\?[^"]*)?">',s)
assert len(styles)>=7
css='\n'.join((root/path).read_text() for path in styles)+'\n'+(src/'opening.css').read_text()
for font in ['dmsans','barlowcondensed']:
 css=css.replace('/studio20/'+font+'.ttf','/spazio27/'+font+'.woff')
s=re.sub(r'<link rel="stylesheet" href="/[^"]+">','',s)

s=s.replace('</head>','<style>'+css+'</style></head>')
base='<script src="/schede24/base.js?v=27"></script>'
assert base in s
s=s.replace(base,'').replace('<script>\nconst $=id=>document.getElementById',base+'<script>\nconst $=id=>document.getElementById',1)
if base not in s:s=s.replace('</head>',base+'</head>')
scripts=re.findall(r'<script src="/([^"?]+\.js)\?v=\d+"></script>',s[s.index('<script src="/cinema18/theme.js'):])
assert scripts[0]=='cinema18/theme.js' and scripts[-1]=='spazio27/interface.js'
combined=theme[:start]+theme[end:]+'\n;\n'+'\n;\n'.join((root/path).read_text() for path in scripts[1:])
script=bundle('front',combined,'js')
for path in scripts:
 s=re.sub(r'<script src="/'+re.escape(path)+r'\?v=\d+"></script>','',s)
s=s.replace('<script defer src="/spazio27/evening.js',f'<script src="{script}"></script><script defer src="/spazio27/evening.js')
s=s.replace('<script defer src="/serie-locali/site.js?v=27">','<script defer fetchpriority="low" src="/serie-locali/site.js?v=27">')
s=s.replace(base,base.replace('<script src','<script fetchpriority="low" src'))
s=s.replace('<script defer fetchpriority="low" src="/serie-locali/site.js?v=27"></script>','').replace('</body>','<script defer src="/serie-locali/site.js?v=27"></script></body>')
s=s.replace('</head>',f'<link rel="preload" as="script" href="{script}"></head>')
home.write_text(s)
with file.open('a') as h:
 for path in [script]:
  h.write('\n'+path+'\n  Cache-Control: public, max-age=31536000, immutable\n')
reader=target/'reading.js'
reader.write_text(reader.read_text().replace('READ27',json.dumps([{'title':item['title'],'length':len(item['langs']['it']['pages'])-2} for item in chapters],ensure_ascii=False)))
for path in root.rglob('*.html'):
 html=path.read_text().replace('</body>','<script defer src="/spazio27/reading.js?v=272"></script></body>')
 path.write_text(html)
from player import improve
improve(root)

for path in [root/'studio20/studio.css',root/'serie-locali/site.css',root/'schede24/sheet.css']:
 css=path.read_text()
 for font in ['barlowcondensed','dmsans']:
  css=css.replace('/studio20/'+font+'.ttf','/spazio27/'+font+'.woff')
 path.write_text(css)

for path in [*root.rglob('*.html'),root.parent/'anime-pages.mjs']:
 text=path.read_text()
 for name in ['site.js','reading.js','reader.js','controls.js','cinema21.js']:
  text=re.sub(re.escape(name)+r'\?v=27(?:2)?(?=")',name+('?v=film1' if name=='navigation.js' else '?v=273'),text)
 path.write_text(text)

watch=target/'watch.js'
watch.write_text(watch.read_text().replace('OFFICIAL28',json.dumps(rows28,ensure_ascii=False)).replace("GUIDES283",json.dumps(official.guides(root),ensure_ascii=False)))

for path in [*root.rglob('*.html'),root.parent/'anime-pages.mjs']:
 text=path.read_text()
 for name in ('session.js','interface.js','profile.css'):
  text=text.replace('/spazio27/'+name+'?v=272','/spazio27/'+name+'?v=4608')
 for name in ('navigation.js','profile.js','site.js','watch.css','watch.js'):
  text=re.sub(re.escape(name)+r'\?v=\d+',name+('?v=285' if name in ('watch.js','navigation.js') else '?v=284'),text)
 path.write_text(text)
