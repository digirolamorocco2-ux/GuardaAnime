from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
routes={"top":("/","Home"),"search":("/anime","Catalogo anime"),"now":("/novita","Novità"),"upcoming":("/prossimamente","Prossimamente"),"schedule":("/calendario","Calendario"),"favorites":("/preferiti","Preferiti")}
import json
js="""
<script>
(()=>{const routes=ROUTES;
const nav=document.querySelector('nav');
const heading=document.querySelector('#heading');
const banner=document.createElement('header');banner.className='rc14-page';banner.setAttribute('aria-live','polite');
nav.insertAdjacentElement('afterend',banner);
let restoring=false;
const originalGo=go;
function identify(v){const r=routes[v];if(!r)return;
document.title=r[1]+' | GuardaAnime';
banner.textContent=r[1];banner.hidden=false;
nav.querySelectorAll('[data-view]').forEach(n=>{if(n.dataset.view===v)n.setAttribute('aria-current','page');else n.removeAttribute('aria-current')});
document.querySelector('#browseView').animate([{opacity:.55},{opacity:1}],{duration:180});
}
go=function(v){originalGo(v);if(routes[v]){if(!restoring&&location.pathname!==routes[v][0])history.pushState({view:v},'',routes[v][0]);identify(v);window.scrollTo(0,0)}};
function restore(){const v=Object.keys(routes).find(k=>routes[k][0]===location.pathname);if(v){restoring=true;try{go(v)}finally{restoring=false}}}
nav.addEventListener('click',e=>{const n=e.target.closest('[data-view]');if(n&&routes[n.dataset.view]){if(location.pathname!==routes[n.dataset.view][0])history.pushState({view:n.dataset.view},'',routes[n.dataset.view][0]);identify(n.dataset.view);window.scrollTo(0,0)}});
window.addEventListener('popstate',restore);
restore();
})();
</script>
""".replace("ROUTES",json.dumps(routes,ensure_ascii=False))
css="""<style>.rc14-page{font-size:clamp(1.6rem,4vw,2.5rem);font-weight:750;padding:24px 4%;border-bottom:1px solid #ffffff20;color:inherit}nav [aria-current=page]{background:#e8b94b!important;color:#171321!important;border-radius:8px}nav{overflow-x:auto;scrollbar-width:thin}nav [data-view]{flex-shrink:0}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}</style>"""
assert s.count('</body>')==1
s=s.replace('</body>',js+'</body>').replace('</head>',css+'</head>')
p.write_text(s)
for view,(url,title) in routes.items():
    if url=='/':continue
    dest=p.parent/url.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    import re
    page=re.sub(r'<title>.*?</title>', '<title>'+title+' | GuardaAnime</title>',s,count=1,flags=re.S)
    dest.write_text(page)
