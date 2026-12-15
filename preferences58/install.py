from pathlib import Path
import re, shutil, sys, subprocess
base=Path(sys.argv[1])
root=base/'public'
source=Path(__file__).parent
for item in ('preferences58.js','preferences58.css'):
    shutil.copy2(source/item,root/item)
assets='<meta name="dr-play" content="true"><link rel="stylesheet" href="/preferences58.css"><script defer src="/preferences58.js"></script>'
for html in root.rglob('*.html'):
    data=html.read_text(encoding='utf8')
    if '</head>' in data and '/preferences58.js' not in data:
        html.write_text(data.replace('</head>',assets+'</head>',1),encoding='utf8')
# Keep the existing Play menu translations; source the selected language from the shared cookie.
p=root/'play55.js'
data=p.read_text()
old="if(!['it','en','es'].includes(lang))lang='it';"
assert old in data
data=data.replace(old, """const allowed=['auto','it','en','es'];
const get=k=>{try{return localStorage.getItem(k)}catch{return null}};
const primary=document.cookie.split(';').map(s=>s.trim()).find(s=>s.startsWith('dr_language_v1='))?.slice(15)||get('dr_language_v1');
const legacy=get('dr-language-mode')||get('play.language.v1');
const mode=allowed.includes(primary)?primary:allowed.includes(legacy)?legacy:'auto';
lang=mode==='auto'?(navigator.language||'en').slice(0,2).toLowerCase():mode;
if(!['it','en','es'].includes(lang))lang='en';""")
# Route the former language-only menu to the single shared dialog without breaking the legacy DOM.
data=data.replace("trigger.onclick=()=>modal.showModal();","trigger.onclick=()=>{const shared=document.querySelector('#drPrefs58Open');if(shared)shared.click();else modal.showModal();};")
p.write_text(data)
# Generated detail pages also get the same controls. Avoid duplicates on prebuilt documents.
p=base/'rooms.mjs'
data=p.read_text()
target='return site.fetch(req,env,ctx);'
assert data.count(target)==1
data=data.replace(target, """const response=await site.fetch(req,env,ctx);
      if(req.method!=='GET'||response.status!==200||!response.headers.get('Content-Type')?.includes('text/html'))return response;
      let present=false;
      const headers=new Headers(response.headers);
      for(const key of ['Content-Length','Content-Encoding','ETag','Last-Modified'])headers.delete(key);
      return new HTMLRewriter().on('script[src="/preferences58.js"]',{element(){present=true}})
        .on('head',{element(e){e.onEndTag(tag=>{if(!present)tag.before('"""+assets+"""',{html:true})})}})
        .transform(new Response(response.body,{status:response.status,headers}));""")
p.write_text(data)
for item in (root/'preferences58.js',root/'play55.js',p):
    subprocess.run(['node','--check',str(item)],check=True)
