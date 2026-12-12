from pathlib import Path
import sys
root=Path(sys.argv[1])
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 def sub(a,b):
  global s
  assert s.count(a)==1,a
  s=s.replace(a,b)
 sub("E('button',el.selectedOptions[0].textContent+' ×')","E('button',(id==='minimum'?'Voto ≥ ':'')+el.selectedOptions[0].textContent+' ×')")
 sub('Catalogo informativo. Nessun episodio ospitato.','Schede informative, video locali con crediti e link ai servizi ufficiali.')
 sub('Apri il catalogo dei 4 video, inclusi due classici giapponesi','Apri il catalogo dei 13 video locali')
 sub('Anime indipendenti · CC BY-SA 4.0 · catalogo in preparazione','Prova un file personale oppure consulta le fonti di Morevna.')
 sub('Nessun video incluso nel pacchetto.','Per vedere i film del sito scegli Video dal menu.')
 sub('if(seen.has(id))continue;seen.add(id);',"""const seed=seen.has(id)&&aliases[id]?localCatalog.find(a=>a.mal_id===id):null;
 if(seen.has(id)&&!seed)continue;seen.add(id);""")
 sub('localCatalog.push({picture:r.picture','const fullRecord={picture:r.picture')
 sub('100)/100:undefined});added++}',"""100)/100:undefined};
 if(seed){
  const keep={...seed};
  Object.assign(seed,fullRecord,keep);
  seed.titles=[...new Set([...ts,...aliases[id]])].map(title=>({title}));
 }else{localCatalog.push(fullRecord);added++}}""")
 sub("24:'sci-fi'","24:'sci fi'")
 sub("if (alias === query) { score = Math.max(score,1250)", "if (alias === query) { score = Math.max(score,2180)")
 sub("score:score+(doc.anime.score||0)*0.01", "score:score+(score>=680&&window.series19Ids?.has(doc.anime.mal_id)?160:0)+(doc.anime.score||0)*0.01")
 sub("const label=E('span',title(a));label.append(E('small',[a.year,a.mediaKind||a.type].filter(Boolean).join(' · ')));b.append(img(a),label);", """const label=E('span',title(a));label.append(E('small',[a.year,a.mediaKind||trIt(a.type),window.series19Ids?.has(a.mal_id)?'Guida episodi':''].filter(Boolean).join(' · ')));
 if(a.direct19){const poster=E('img');poster.alt='';poster.src=a.cover19;b.append(poster,label)}else b.append(img(a),label);""")
 sub("suggestionItems=rows.slice(0,6);","suggestionItems=[...(window.localVideos19?.(q)||[]).slice(0,2),...rows].slice(0,6);")
 sub("const a=suggestionItems[index];if(!a)return;$('q').value=title(a);","const a=suggestionItems[index];if(!a)return;if(a?.direct19){location.assign(a.direct19);return}$('q').value=title(a);")
 sub("function load(){refreshFilterSummary();", "function load(){window.searchUI19?.();refreshFilterSummary();")
 sub("$('prev').disabled=page===1;$('next').disabled=!more;\n return;", """$('prev').disabled=page===1;$('next').disabled=!more;
 if(!results.length){const reset=E('button','Rimuovi filtri');reset.onclick=()=>{$('sort').value='members';for(const id of ['genre','year','type','state','minimum'])$(id).value='';go('search')};
 $('status').textContent='Nessuna scheda trovata. Prova un titolo più breve. ';if(['genre','year','type','state','minimum'].some(id=>$(id).value))$('status').append(reset)}
 return;""")
 sub("heading.append(open);", "open.title=title(anime);heading.append(open);")
 sub("info.append(heading);","""info.append(heading);
 if(window.series19Ids?.has(anime.mal_id)){
 const guide=E('a','Episodi →','episodeLink19');guide.href='/local-video/episodi.html?serie='+anime.mal_id;info.append(guide);
 }""")
 sub('<script src="/local-video/navigation.js"></script>', '<script src="/local-video/navigation.js"></script><script src="/local-video/search.js"></script>')
 f.write_text(s)
