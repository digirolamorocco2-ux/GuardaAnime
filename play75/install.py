"""Install additive search controls before CSP hashes are generated (rc30)."""
import pathlib,shutil,sys
root=pathlib.Path(sys.argv[1]); src=pathlib.Path(__file__).parent
dest=root/'play75';dest.mkdir(exist_ok=True)
for name in ['search.js','search.css']:shutil.copy2(src/name,dest/name)
def replace(s,before,after):
    assert s.count(before)==1,(before[:90],s.count(before))
    return s.replace(before,after,1)
n=0
for f in root.rglob('*.html'):
    s=f.read_text()
    if 'function localSearch(q)' not in s or 'id="ga17home"' not in s:continue
    if '/play75/search.js' in s:continue
    s=replace(s,'</head>','<link rel="stylesheet" href="/play75/search.css"><script src="/play75/search.js"></script></head>')
    s=replace(s,'const found=query20(q);','const parsed75=playSearch75.yearQuery(q,norm);\n   const found=playSearch75.yearResults(query20(parsed75?.query||q),parsed75,title,norm);')
    s=replace(s,"const cards=list.map(animeCard);","""const cards=list.map(animeCard);
 if(view==='search')for(let i=0;i<cards.length;i++){
  const a=list[i],card=cards[i],meta=playSearch75.summary(a),source=playSearch75.source(a),name=title(a);
  card.dataset.play75Key=animeKey(a.mal_id);
  const identity=[name,meta].filter(Boolean).join(' · ');
  card.querySelector('.open')?.setAttribute('aria-label',playSearch75.t('open')+' · '+identity);
  card.querySelector('.fav')?.setAttribute('aria-label',playSearch75.t('fav')+' · '+identity);
  const body=card.querySelector('.info');
  if(source&&body){const label=E('small',playSearch75.t('source')+': '+source,'source75');
    label.lang=playSearch75.current();const link=body.querySelector('.episodeLink19,.page-link');
    body.insertBefore(label,link||null)}
 }""")
    s=replace(s,"function chooseSuggestion(index){const a=suggestionItems[index];if(!a)return;if(a?.direct19){location.assign(a.direct19);return}$('q').value=title(a);$('searchSource').value='local';closeSuggestions();go('search')}","""let searchReturn75=false;
function cancelSuggestions75(){clearTimeout(timer);searchSeq++;closeSuggestions()}
function chooseSuggestion(index){const a=suggestionItems[index];if(!a)return;cancelSuggestions75();
 if(a.direct19){location.assign(a.direct19);return}
 // Select this actual catalogue identity (not another search for its title).
 searchReturn75=true;openDetail(a)}
""")
    s=replace(s,"function closeDetail(){detailSeq++;","function closeDetail(){const restore75=searchReturn75;searchReturn75=false;detailSeq++;")
    # Keep existing return logic and restore keyboard focus for an exact suggestion.
    s=replace(s,"if(!window.return20?.())window.scrollTo({top:0,behavior:'smooth'});}","if(!window.return20?.())window.scrollTo({top:0,behavior:'smooth'});if(restore75)requestAnimationFrame(()=>$('q').focus({preventScroll:true}));}")
    s=replace(s,"if(n!==searchSeq)return;\n suggestionItems=","if(n!==searchSeq||document.activeElement!==$('q'))return;\n suggestionItems=")
    s=replace(s,"suggestionItems=[...(window.localVideos19?.(q)||[]).slice(0,2),...rows].slice(0,6);","suggestionItems=[...(window.localVideos19?.(q)||[]).slice(0,2),...rows.filter(a=>!a.duplicate24)].slice(0,6);")
    s=replace(s,"label.append(E('small',[a.year,a.mediaKind||trIt(a.type),window.series19Ids?.has(a.mal_id)?'Guida episodi':''].filter(Boolean).join(' · ')));","""const identity=[playSearch75.summary(a),window.series19Ids?.has(a.mal_id)?playSearch75.t('guide'):''].filter(Boolean).join(' · ');
 label.append(E('small',identity));b.setAttribute('aria-label',[title(a),identity].filter(Boolean).join(' · '));
 if(!a.direct19)b.dataset.play75Key=animeKey(a.mal_id);""")
    s=replace(s,"if(suggestionActive>=0&&buttons[suggestionActive])$('q').setAttribute('aria-activedescendant',buttons[suggestionActive].id);","if(suggestionActive>=0&&buttons[suggestionActive]){$('q').setAttribute('aria-activedescendant',buttons[suggestionActive].id);buttons[suggestionActive].scrollIntoView({block:'nearest'});}")
    s=replace(s,"$('q').onkeydown=e=>{if($('suggest').hidden)return;","$('q').onkeydown=e=>{if(e.key==='Escape'||e.key==='Tab'){if(e.key==='Escape'&&!$('suggest').hidden)e.preventDefault();cancelSuggestions75();return}if($('suggest').hidden)return;")
    s=replace(s,"else if(e.key==='Escape'){closeSuggestions()}","")
    s=replace(s,"document.addEventListener('click',e=>{if(!$('search').contains(e.target))closeSuggestions()});","document.addEventListener('click',e=>{if(!$('search').contains(e.target))cancelSuggestions75()});")
    s=replace(s,"search:'Risultati della ricerca'","search:playSearch75.t('results')")
    s=replace(s,"results.length.toLocaleString('it-IT')+(results.length===1?' scheda trovata':' schede trovate')","results.length.toLocaleString(playSearch75.current())+' '+playSearch75.t(results.length===1?'one':'many')")
    s=replace(s,"$('page').textContent='Pagina '+page+' / '+pages;","$('page').textContent=playSearch75.t('page')+' '+page+' / '+pages;")
    s=replace(s,"const reset=E('button','Rimuovi filtri')","const reset=E('button',playSearch75.t('reset'))")
    s=replace(s,"$('status').textContent='Nessuna scheda trovata. Prova un titolo più breve. ';","$('status').textContent=playSearch75.t('none')+' ';")
    s=replace(s,"(id==='minimum'?'Voto ≥ ':'')","(id==='minimum'?playSearch75.t('vote'):'')")
    s=replace(s,"'Rimuovi '+el.selectedOptions[0].textContent","playSearch75.t('remove')+' '+el.selectedOptions[0].textContent")
    s=replace(s,"+' filtri attivi';","+' '+playSearch75.t('filters');")
    f.write_text(s);n+=1
assert n>=1 or any('/play75/search.js' in f.read_text() for f in root.rglob('*.html'))
print('PASS search75 installation',n,'catalogue documents')
