from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace('<nav><strong>GuardaAnime.</strong>', '<nav><button type="button" data-view="top" aria-label="GuardaAnime Home"><strong>GuardaAnime.</strong></button>')
replace('function go(v){view=v;', "function go(v){detailSeq++;$('detailPage').hidden=true;$('browseView').hidden=false;clearTimeout(timer);searchSeq++;closeSuggestions();view=v;")
replace("if(v!=='top')$('heading').scrollIntoView({block:'start'})}", "if(v!=='top')$('heading').scrollIntoView({block:'start'});else window.scrollTo({top:0})}")
replace("$('detailBack').onclick=closeDetail;", """$('detailBack').onclick=closeDetail;document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('detailPage').hidden){e.preventDefault();closeDetail();return}if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)||e.target.matches('input,select,textarea,video'))return;const nodes=[...document.querySelectorAll('button:not(:disabled),a[href],select,input')].filter(x=>x.getClientRects().length&&x.tabIndex>=0);const a=document.activeElement;if(!nodes.includes(a)){nodes[0]?.focus();return}const r=a.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;let best=null,score=Infinity;for(const b of nodes){if(b===a)continue;const q=b.getBoundingClientRect(),dx=q.x+q.width/2-x,dy=q.y+q.height/2-y;const horizontal=e.key==='ArrowLeft'||e.key==='ArrowRight',primary=horizontal?dx:dy,secondary=horizontal?dy:dx;if(primary*(e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:1)<=1)continue;const cost=Math.abs(primary)+3*Math.abs(secondary);if(cost<score){score=cost;best=b}}if(best){e.preventDefault();best.focus()}});""")
replace('</head>', '<style>nav button:focus-visible{outline:3px solid #e8b94b;outline-offset:3px}nav button[aria-current="page"]{border-color:#e8b94b} [hidden]{display:none!important}</style></head>')
p.write_text(s)
