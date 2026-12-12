import re,sys,shutil,hashlib,base64,json
from pathlib import Path
src=Path(__file__).parent
root=Path(sys.argv[1])
target=root/'spazio27'
target.mkdir(exist_ok=True)
head='<style>html.locked27 body>:not(.gate27):not(.modal27),html.leaving27 body{display:none!important}</style><script src="/spazio27/session.js?v=271"></script><link rel="stylesheet" href="/spazio27/profile.css?v=271">'
foot='<script src="/spazio27/interface.js?v=271"></script>'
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
   setTimeout(()=>{if(session27.valid()&&!document.hidden)window.catalog27()},15000)
  }else window.catalog27()
 }""")
 s=s.replace('resolve(request.result);','resolve(request?.result);')
 s=s.replace("if(key==='catalog'){","if(key==='catalog'){if(session27.active==='guest'||!session27.valid())throw Error('Apri un profilo locale per importare');").replace("bucket.put(raw,key)","bucket.put(raw,session27.active==='main'?key:key+'.'+session27.active)").replace("bucket.get('catalog')","session27.active==='guest'||!session27.valid()?undefined:bucket.get(session27.active==='main'?'catalog':'catalog.'+session27.active)").replace("bucket.delete('catalog')","session27.active==='guest'||!session27.valid()?undefined:bucket.delete(session27.active==='main'?'catalog':'catalog.'+session27.active)")
 return s
def html(s):
 s=re.sub(r'(<script [^>]*?src="(?:/|\./)[^"]+\.js)"',r'\1?v=27"',s)
 return s.replace('<meta charset="utf-8">','',1).replace('<head>','<head><meta charset="utf-8">'+head,1).replace('</body>',foot+'</body>').replace('| RC26','| RC27.1')
for path in root.rglob('*.js'):
 if path.parent!=target:path.write_text(scope(path.read_text()))
for path in root.rglob('*.html'):
 s=html(scope(path.read_text()))
 if path.parent.name=='profilo':
  s=re.sub('<script async src="https://www.gstatic.com/[^"]+"></script>','',s)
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
