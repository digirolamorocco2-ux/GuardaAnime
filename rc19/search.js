(()=>{
 const movies=[...document.querySelectorAll('.film17')].map(c=>({
  title:c.querySelector('h3').textContent,cover19:c.querySelector('img').src,direct19:c.querySelector('a').href,mediaKind:'Video locale'
 }));
 window.localVideos19=q=>{
  const terms=norm(q).split(' ').filter(Boolean);
  return terms.length?movies.filter(m=>terms.every(t=>norm(m.title+' '+m.keywords21).includes(t))):[];
 };
 window.series19Ids=new Set([...document.querySelectorAll('.guide17 option')].map(o=>Number(o.value)));
 const panel=document.querySelector('.filters'),summary=document.querySelector('.filter-summary'),toolbar=E('div',null,'toolbar19'),toggle=E('button','Filtri'),reset=$('clearFilters');
 panel.id='filterPanel19';toggle.id='toggle19';toggle.setAttribute('aria-controls',panel.id);
 panel.before(toolbar);toolbar.append(toggle,$('sort'),reset);
 const local=E('div',null,'results19');$('grid').before(local);
 const weekly=$('day');toolbar.append(weekly);
 const close=()=>{panel.hidden=true;toggle.setAttribute('aria-expanded','false')};
 close();
 toggle.onclick=()=>{if(!panel.hidden){close();return}panel.hidden=false;toggle.setAttribute('aria-expanded','true')};
 panel.addEventListener('keydown',e=>{if(e.key==='Escape'){close();toggle.focus()}});
 $('apply').addEventListener('click',()=>{close();toggle.focus()});
 $('apply').textContent='Mostra risultati';
 $('searchSource').options[0].text='Indice del sito';
 $('searchSource').options[1].text='Ricerca online · Jikan';
 for(const el of [...panel.querySelectorAll('select')]){
  const label=E('label',el.getAttribute('aria-label'));el.before(label);label.append(el);
 }
 $('sort').options[0].text='Pertinenza';
 const clear=E('button','×');clear.type='button';clear.id='clear19';clear.setAttribute('aria-label','Cancella ricerca');$('q').after(clear);
 const clearState=()=>clear.hidden=!$('q').value;
 clear.onclick=()=>{$('q').value='';closeSuggestions();clearState();$('q').focus();if(view==='search')go('search')};
 $('q').addEventListener('input',clearState);
 window.searchUI19=()=>{
  const keys=['genre','year','type','state','minimum'],active=keys.filter(id=>$(id).value).length;
  toggle.textContent=active?'Filtri · '+active:'Filtri';
  const searching=view==='search';
  toolbar.hidden=!['search','top','schedule'].includes(view);
  if(!searching)close();
  summary.hidden=!searching||!active;
  document.querySelector('.quick').hidden=!searching&&view!=='top';
  clearState();local.replaceChildren();
  if(!searching||page!==1||keys.some(id=>$(id).value))return;
  const results=window.localVideos19($('q').value);
  if(!results.length)return;
  for(const f of results){
   const a=E('a'),img=E('img'),label=E('span',f.title);img.alt='';img.src=f.cover19;
   label.append(E('small','Video locale · Guarda ora →'));a.href=f.direct19;a.append(img,label);local.append(a);
  }
 };
 const oldReset=reset.onclick;
 reset.onclick=()=>{$('searchSource').value='local';oldReset();close()};
 window.searchUI19();
 const wrap=E('details',null,'advanced19');$('streamingSection').before(wrap);wrap.append(E('summary','Altre fonti e strumenti di riproduzione'),$('streamingSection'));
})();
