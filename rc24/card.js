function polishCard24(card,a){
 const {guides,providers}=window.catalog24,key=String(a.mal_id);
 const tools=window.sheetTools24,guide=guides[key],vendors=providers[key],body=card.querySelector('.info');
 const meta=body.querySelector('.meta')||E('div',null,'meta');
 const year=a.year||a.aired?.prop?.from?.year;
 const score=a.status!=='Not yet aired'&&a.score>0?Number(a.score).toFixed(1).replace('.',','):'';
 const duration=a.type==='Movie'?tools.minutes(a.sec24):'';
 const count=guide?.n||a.episodes;
 const state=a.status==='Currently Airing'?'In corso':a.status==='Not yet aired'?'In arrivo':'';
 const episodes=a.type!=='Movie'&&count>1?count+' ep.':'';
 meta.textContent=[year,duration||episodes||state||a.ageLabel,score?'★ '+score:null].filter(Boolean).join(' · ');
 if(meta.textContent)body.querySelector('h3').after(meta);else meta.remove();
 const link=body.querySelector('.episodeLink19,.page-link');
 if(guide&&link){
  link.className='episodeLink19';
  link.href='/local-video/episodi.html?serie='+key;
  link.textContent=guide.links?'Guida e link →':'Guida episodi →';
  link.setAttribute('aria-label','Episodi di '+title(a))
 }else if(link){
  link.textContent=vendors?'Dove vederlo ↗':'Scheda completa ↗'
 }
 const tag=tools.labels((a.genres||[]).map(t=>t.name||t)).slice(0,2).join(' · ');
 if(tag)body.insertBefore(E('span',tag,'genres24'),link||null);
 if(link)body.append(link);
 const poster=card.querySelector('.art19');if(poster)poster.title=title(a);
 const button=card.querySelector('.open');if(button)button.setAttribute('aria-label','Apri scheda · '+title(a))
}
