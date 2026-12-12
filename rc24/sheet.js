function createSheet24(db){
 const list=v=>Array.isArray(v)?v.filter(x=>typeof x==='string'&&x.trim()):[];
 const e=x=>String(x??'').replace(/[<>&"']/g,t=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[t]));
 const safe=s=>{try{const u=new URL(s);return u.protocol==='https:'&&!u.username&&!u.password?u:null}catch{return null}};
 const unique=a=>[...new Set(a.filter(Boolean))];
 const kinds={TV:'Serie TV',MOVIE:'Film',OVA:'OVA',ONA:'Serie web',SPECIAL:'Speciale',TV_SPECIAL:'Speciale TV',MUSIC:'Musica',PV:'Video promozionale',CM:'Spot'};
 const status={FINISHED:'Concluso',ONGOING:'In corso',UPCOMING:'In arrivo','Finished Airing':'Concluso','Currently Airing':'In corso','Not yet aired':'In arrivo'};
 const seasons={WINTER:'Inverno',SPRING:'Primavera',SUMMER:'Estate',FALL:'Autunno'};
 const genre={action:'Azione',adventure:'Avventura',comedy:'Commedia',drama:'Drammatico',fantasy:'Fantasy','science fiction':'Fantascienza','sci-fi':'Fantascienza',romance:'Sentimentale',mystery:'Mistero',sports:'Sport',sport:'Sport',thriller:'Thriller',horror:'Horror',supernatural:'Soprannaturale',psychological:'Psicologico',music:'Musica','slice of life':'Vita quotidiana',historical:'Storico',school:'Scuola',mecha:'Mecha',isekai:'Isekai',pirates:'Pirati',magic:'Magia',space:'Spazio','martial arts':'Arti marziali',detective:'Poliziesco','time travel':'Viaggi nel tempo',family:'Famiglia',suspense:'Suspense',military:'Militare'};
 const studioNames={'mappa':'MAPPA','ufotable':'ufotable','studio ghibli':'Studio Ghibli','a-1 pictures':'A-1 Pictures','bones':'BONES','production i.g':'Production I.G','production i.g.':'Production I.G','wit studio':'WIT Studio','cloverworks':'CloverWorks','j.c.staff':'J.C.STAFF','gainax':'GAINAX','tms entertainment':'TMS Entertainment','satelight':'Satelight','trigger':'TRIGGER','science saru':'Science SARU','shaft':'SHAFT','studio 4°c':'Studio 4°C','doga kobo':'Doga Kobo'};
 function brand(s){
  const n=s.toLowerCase().replace(/,?\s+(?:co[.]?,?\s*ltd[.]?|inc[.]?|ltd[.]?|corporation)$/i,'').trim();
  return studioNames[n]||n.replace(/(^|\s)\p{L}/gu,v=>v.toUpperCase())
 }
 function minutes(seconds){
  if(!(seconds>0))return '';
  const n=Math.floor(seconds/60),r=seconds%60;
  return n>=60?Math.floor(n/60)+' h'+(n%60?' '+n%60+' min':''):n?n+' min'+(r?' '+r+' s':''):r+' s'
 }
 function seconds(d){return d?.unit==='SECONDS'&&Number.isFinite(d.value)&&d.value>0?Math.round(d.value):0}
 function labels(tags){
  const set=new Set(list(tags).map(t=>t.toLowerCase()));
  return unique(Object.keys(genre).filter(k=>set.has(k)).map(k=>genre[k])).slice(0,5)
 }
 function facts(a,key) {
  const note=db.notes[key]||{},guide=db.guides[key],vendors=db.providers[key]||{};
  const type=String(a.type||'').toUpperCase(),format=a.mediaKind||kinds[type]||'Anime',film=type==='MOVIE';
  const display=note.title||a.display24||a.title,year=a.animeSeason?.year||a.year;
  const season=seasons[a.animeSeason?.season||a.season24];
  const count=Number.isSafeInteger(a.episodes)&&a.episodes>0?a.episodes:0;
  const ep=guide?.n||count;
  const secs=a.sec24||seconds(a.duration);
  const rating=typeof a.score==='number'?a.score:a.score?.arithmeticMean;
  const score=status[a.status]!=='In arrivo'&&Number.isFinite(rating)&&rating>0&&rating<=10?rating.toFixed(2).replace('.',','):'';
  const studios=unique(list(a.studios).map(brand));
  const genres=labels(a.tags);
  return {note,guide,vendors,format,film,display,year,season,ep,secs,score,studios,genres,state:status[a.status]}
 }
 function render(a,key,standalone=false){
  const {note,guide,vendors,format,film,display,year,season,ep,secs,score,studios,genres,state}=facts(a,key);
  const info=(key,value)=>value?'<div><dt>'+e(key)+'</dt><dd>'+e(value)+'</dd></div>':'';
  const pic=safe(a.picture||a.thumbnail),route='/anime/'+key;
  const aka=unique([a.title,...list(a.synonyms)]).filter(t=>t.toLowerCase()!==String(display).toLowerCase());
  const jp=aka.find(s=>/[ぁ-ヿ一-鿿]/.test(s));
  const meta=[format,year,state].filter(Boolean).map(e).join(' · ');
  const headings=standalone?'h1':'h2';
  const short=note.summary||a.synopsisIT||'';
  const links=Object.entries(vendors).map(([name,url])=>'<a class="provider24" href="'+e(url)+'" target="_blank" rel="noopener noreferrer">Scheda '+e(name)+' ↗</a>').join('');
  const series=guide?'/local-video/episodi.html?serie='+key:'';
  const total=ep>1&&!film&&secs&&state==='Concluso'&&!guide?.partial?minutes(ep*secs):'';
  const duration=minutes(secs);
  const data=info('Uscita',[season,year].filter(Boolean).join(' '))+info('Formato',format)+info('Studio',studios.slice(0,6).join(' · '))+info('Stato',state)+
   info(guide?'Episodi in guida':'Episodi',!film&&ep?ep:'')+info(!film&&ep>1?'Durata per episodio':'Durata',duration)+info('Durata totale stimata',total)+info('Voto medio',score?score+' / 10':'')+info('Fascia d’età',a.ageLabel);
  const known={'myanimelist.net':'MyAnimeList','anilist.co':'AniList','anime-planet.com':'Anime-Planet','kitsu.app':'Kitsu','anidb.net':'AniDB','animenewsnetwork.com':'Anime News Network','anisearch.com':'aniSearch','livechart.me':'LiveChart','simkl.com':'Simkl','animecountdown.com':'AnimeCountdown'};
  const sources=list(a.sources).map(s=>{const u=safe(s);if(!u)return '';const label=known[u.hostname.replace(/^www[.]/,'')];return label?'<a href="'+e(u.href)+'" target="_blank" rel="noopener noreferrer">'+label+' ↗</a>':''}).join('');
  const relatives=(a.near24||[]).filter(r=>/^(?:[0-9]+|x[a-f0-9]{8})$/.test(r.id)).map(r=>'<a class="near24" href="/anime/'+r.id+'"><span>'+e(r.name)+'</span><small>'+[kinds[r.type],r.year].filter(Boolean).map(e).join(' · ')+' ↗</small></a>').join('');
  const chars=note.people?.length?'<section class="people24"><h3>Personaggi principali</h3><div>'+note.people.map(n=>'<a href="/?catalogo=1&amp;q='+encodeURIComponent(n)+'">'+e(n)+'</a>').join('')+'</div></section>':'';
  return '<article class="sheet24" data-seconds="'+e(secs||0)+'" data-episodes="'+e(film?1:ep||1)+'" data-key="'+e(key)+'"><div class="head24"><div class="cover24"><span>'+e(display)+'</span>'+(pic?'<img alt="" referrerpolicy="no-referrer" src="'+e(pic.href)+'">':'')+'</div>'+
   '<div class="intro24"><div class="eyebrow24">'+meta+'</div><'+headings+'>'+e(display)+'</'+headings+'>'+
   (jp?'<p class="jpTitle24" lang="ja">'+e(jp)+'</p>':'')+
   '<div class="tags24">'+genres.map(g=>'<span>'+e(g)+'</span>').join('')+'</div></div>'+
   '<div class="story24">'+(short?'<p>'+e(short)+'</p>':'')+(a.contentWarning?'<p class="warning22">'+e(a.contentWarning)+'</p>':'')+
   '<div class="watch24">'+(guide?'<a class="main24" href="'+series+'">'+(guide.links?'Guida e link ufficiali':'Sfoglia gli episodi')+' →</a>':'')+
   (guide?.links?'<a class="provider24" href="'+series+'&amp;tipo=link">'+guide.links+(guide.links===1?' episodio con link':' episodi con link')+'</a>':'')+links+
   (!standalone?'<a class="full24" href="'+route+'">Pagina completa ↗</a>':'<button type="button" class="copy24">Copia link</button>')+'</div>'+
   (links||guide?.links?'<small>Lingue, accesso e disponibilità dipendono dal servizio e dal Paese.</small>':'')+
   '<div class="seen24" hidden></div></div></div>'+
   '<dl class="facts24">'+data+'</dl>'+chars+
   (relatives?'<section class="related24"><h3>Titoli collegati</h3><div>'+relatives+'</div></section>':'')+
   (aka.length?'<details><summary>Altri titoli ('+aka.length+')</summary><ul>'+aka.map(t=>'<li>'+e(t)+'</li>').join('')+'</ul></details>':'')+
   '<details><summary>Fonti e dati</summary><p>Catalogo del '+e(db.date)+' · <a href="https://github.com/manami-project/anime-offline-database" target="_blank" rel="noopener noreferrer">Manami Project ↗</a>. I voti, quando disponibili, sono medie su una scala da 1 a 10.</p>'+
   (guide?'<p>Il numero in guida si riferisce alle schede episodio archiviate. Può cambiare con la stagione e con il criterio di numerazione.</p>':'')+
   (a.producers?.length?'<p>Produzione · '+e(unique(list(a.producers).map(brand)).slice(0,15).join(', '))+'</p>':'')+
   '<div class="sources24">'+sources+'</div></details></article>'
 }
 return {render,facts,labels,seconds,brand,minutes}
}
