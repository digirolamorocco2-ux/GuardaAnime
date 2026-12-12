from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
script="""<script>
(()=>{const pages={'/cinema':'Cinema','/serie-tv':'Serie TV','/profilo':'Profilo'};
const nav=document.querySelector('nav');
for(const [url,label] of Object.entries(pages)){const a=document.createElement('a');a.href=url;a.textContent=label;a.className='rc14-link';if(location.pathname===url)a.setAttribute('aria-current','page');nav.append(a)}
const label=pages[location.pathname];if(!label)return;
document.title=label+' | GuardaAnime';
document.querySelector('.rc14-page').textContent=label;
document.querySelector('#browseView').hidden=true;
document.querySelector('#detailPage').hidden=true;
const section=document.createElement('main');section.className='rc14-section';nav.after(section);
if(location.pathname==='/profilo'){
section.innerHTML='<h2>Preferenze locali</h2><form><label>Nome visualizzato <input name="name" maxlength="60"></label><label>Lingua <select name="lang"><option value="it">Italiano</option><option value="en">English</option></select></label><button>Salva preferenze</button><output aria-live="polite"></output></form><p>Le preferenze restano su questo dispositivo. Nessun account online collegato.</p>';
const f=section.querySelector('form');let saved={};try{saved=JSON.parse(localStorage.getItem('ga.profile')||'{}')}catch{}
f.elements.name.value=saved.name||'';f.elements.lang.value=saved.lang||'it';f.onsubmit=e=>{e.preventDefault();try{localStorage.setItem('ga.profile',JSON.stringify({name:f.elements.name.value,lang:f.elements.lang.value}));f.querySelector('output').textContent='Preferenze salvate'}catch{f.querySelector('output').textContent='Salvataggio non disponibile'}};
}else{
section.innerHTML='<h2>Catalogo '+label+'</h2><p>Catalogo indipendente in preparazione. Nessun titolo o disponibilità di streaming non verificati.</p>';
}
})();
</script>"""
css='<style>.rc14-link{display:inline-flex;padding:10px 14px;color:inherit;text-decoration:none;white-space:nowrap}.rc14-section{padding:24px 4%;min-height:45vh}.rc14-section form{display:grid;gap:16px;max-width:420px}.rc14-section label{display:grid;gap:8px}.rc14-section input,.rc14-section select{padding:10px}</style>'
for f in [p,*p.parent.glob('*/index.html')]:
    if f==p or f.parent.name in ['anime','novita','prossimamente','calendario','preferiti']:
        f.write_text(f.read_text().replace('</body>',script+'</body>').replace('</head>',css+'</head>'))
for name in ['cinema','serie-tv','profilo']:
    dest=p.parent/name/'index.html';dest.parent.mkdir(exist_ok=True);dest.write_text(p.read_text())
