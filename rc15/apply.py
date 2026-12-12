from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
script="""<script>
(()=>{let seq=0;const original=openDetail;
openDetail=async function(item,...args){const token=++seq;const result=await original.call(this,item,...args);if(token!==seq)return result;
const host=document.querySelector('#detailPage');host.querySelector('.rc15-episodes')?.remove();
const id=Number(item?.mal_id);if(!Number.isSafeInteger(id)||id<1)return result;
const panel=document.createElement('section');panel.className='rc15-episodes';const h=document.createElement('h2');h.textContent='Episodi nel catalogo locale';panel.append(h);const status=document.createElement('p');status.textContent='Caricamento…';panel.append(status);host.append(panel);
try{const res=await fetch('/episode-catalog/'+id+'.json');if(!res.ok)throw Error();const data=await res.json();if(token!==seq||!panel.isConnected)return result;
status.textContent=data.episodes.length+' episodi censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video';
for(const e of data.episodes){const row=document.createElement('article');const n=document.createElement('strong');n.textContent='Episodio '+e.mal_id;const t=document.createElement('span');t.textContent=e.title||'Titolo non disponibile';row.append(n,t);panel.append(row)}
}catch{status.textContent='Nessun elenco locale disponibile per questo anime.'}return result};
})();
</script>"""
css="""<style>.rc15-episodes{padding:24px;border:1px solid #ffffff22;border-radius:16px;margin:20px 0}.rc15-episodes article{display:grid;grid-template-columns: minmax(100px,1fr) 4fr;gap:12px;padding:14px;border-bottom:1px solid #ffffff18}.rc15-episodes strong{color:#e8b94b}.rc14-page{background:linear-gradient(110deg,#261841,#11101c);border-radius:16px;margin:12px 3%;padding:32px 4%}</style>"""
for f in [p,*[p.parent/x/'index.html' for x in ('anime','novita','prossimamente','calendario','preferiti')]]:
    if f.exists():f.write_text(f.read_text().replace('</body>',script+'</body>').replace('</head>',css+'</head>'))
