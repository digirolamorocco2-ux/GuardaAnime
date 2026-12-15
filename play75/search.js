/* Catalogue identity and navigation; no network, storage writes or source merging. */
(function(root){
'use strict';
const allowed=['auto','it','en','es'], labels={
  it:{search:'Cerca',prompt:'Titolo, studio o personaggio',input:'Cerca un anime per titolo, studio, genere o personaggio',suggest:'Suggerimenti di ricerca',results:'Risultati della ricerca',none:'Nessuna scheda trovata. Prova un titolo più breve.',reset:'Rimuovi filtri',clear:'Azzera filtri',apply:'Applica filtri',prev:'Indietro',next:'Avanti',page:'Pagina',one:'scheda trovata',many:'schede trovate',filters:'filtri attivi',remove:'Rimuovi',vote:'Voto ≥ ',source:'Fonte scheda',open:'Apri scheda',fav:'Preferito',guide:'Guida episodi',tv:'Serie TV',movie:'Film',special:'Speciale',local:'Catalogo locale',catalog:'Catalogo'},
  en:{search:'Search',prompt:'Title, studio or character',input:'Search by title, studio, genre or character',suggest:'Search suggestions',results:'Search results',none:'No titles found. Try a shorter title.',reset:'Remove filters',clear:'Reset filters',apply:'Apply filters',prev:'Previous',next:'Next',page:'Page',one:'title found',many:'titles found',filters:'active filters',remove:'Remove',vote:'Rating ≥ ',source:'Catalogue source',open:'Open title',fav:'Favourite',guide:'Episode guide',tv:'TV series',movie:'Film',special:'Special',local:'Local catalogue',catalog:'Catalogue'},
  es:{search:'Buscar',prompt:'Título, estudio o personaje',input:'Buscar por título, estudio, género o personaje',suggest:'Sugerencias de búsqueda',results:'Resultados de búsqueda',none:'No se encontraron fichas. Prueba un título más corto.',reset:'Quitar filtros',clear:'Restablecer filtros',apply:'Aplicar filtros',prev:'Anterior',next:'Siguiente',page:'Página',one:'ficha encontrada',many:'fichas encontradas',filters:'filtros activos',remove:'Quitar',vote:'Valoración ≥ ',source:'Fuente de la ficha',open:'Abrir ficha',fav:'Favorito',guide:'Guía de episodios',tv:'Serie de TV',movie:'Película',special:'Especial',local:'Catálogo local',catalog:'Catálogo'}
};
function language(cookie='',get=()=>null,browser='it'){
 const values=['dr_language_v1','dr-language-mode','play.language.v1'];
 function read(k){try{return get(k)}catch{return null}}
 function fromCookie(k){return String(cookie).split(';').map(x=>x.trim()).find(x=>x.startsWith(k+'='))?.slice(k.length+1)}
 // Same precedence as the shared preferences. Invalid values never select a dictionary.
 const primary=fromCookie(values[0])||read(values[0]);
 const legacy=read(values[1])||read(values[2]);
 const mode=allowed.includes(primary)?primary:allowed.includes(legacy)?legacy:'auto';
 const auto=String(browser||'en').slice(0,2).toLowerCase();
 return mode==='auto'?(['it','en','es'].includes(auto)?auto:'en'):mode;
}
function current(){return language(root.document?.cookie||'',k=>root.localStorage.getItem(k),root.navigator?.language)}
const t=k=>labels[current()][k]||labels.it[k]||k;
const yearOf=a=>{const y=Number(a?.year||a?.aired?.prop?.from?.year);return Number.isInteger(y)&&y>=1900&&y<=2099?y:null};
function yearQuery(q,normalize){const full=normalize(q).slice(0,100);const m=/^(.+\S|\S) ((?:19|20)\d{2})$/.exec(full);return m?{query:m[1],year:Number(m[2]),full}:null}
function yearResults(rows,parsed,display,normalize){
 if(!parsed)return rows;
 return rows.filter(a=>yearOf(a)===parsed.year||[display(a),a.title,...(Array.isArray(a.titles)?a.titles.map(x=>x?.title):[])].some(x=>normalize(x)===parsed.full));
}
const hosts={'myanimelist.net':'MyAnimeList','animenewsnetwork.com':'Anime News Network','anilist.co':'AniList','anidb.net':'AniDB','kitsu.app':'Kitsu','anime-planet.com':'Anime-Planet','anisearch.com':'aniSearch','livechart.me':'LiveChart','animecountdown.com':'AnimeCountdown','simkl.com':'SIMKL'};
function source(a){
 const listed=Array.isArray(a?.sources)?a.sources:[a?.url].filter(Boolean),found=[];
 for(const raw of listed){if(typeof raw!=='string')continue;try{const u=new URL(raw);if(u.protocol!=='https:'||u.username||u.password)continue;
 const host=u.hostname.replace(/^www\./,'');if(Object.hasOwn(hosts,host)&&!found.includes(hosts[host]))found.push(hosts[host])}catch{}}
 if(!found.length)return '';
 // Keep a recognisable primary source without claiming streaming availability.
 const primary=found.includes('MyAnimeList')?'MyAnimeList':found[0];
 return primary+(found.length>1?' + '+(found.length-1):'');
}
function kind(a){const k=String(a?.type||'').toLowerCase();return a?.mediaKind||({tv:t('tv'),movie:t('movie'),special:t('special'),ova:'OVA',ona:'ONA'})[k]||''}
function summary(a,{includeSource=true}={}){
 const n=Number(a?.episodes),episodes=Number.isSafeInteger(n)&&n>0&&n<=100000&&String(a?.type).toLowerCase()!=='movie'?n.toLocaleString(current())+' ep.':'';
 return [yearOf(a),kind(a),episodes,includeSource&&source(a)].filter(Boolean).join(' · ');
}
const dict={
 'Tutti i generi':['All genres','Todos los géneros'],'Genere':['Genre','Género'],'Azione':['Action','Acción'],'Avventura':['Adventure','Aventura'],'Commedia':['Comedy','Comedia'],'Drammatico':['Drama','Drama'],'Romantico':['Romance','Romance'],'Fantascienza':['Science fiction','Ciencia ficción'],'Mistero':['Mystery','Misterio'],'Sport':['Sports','Deportes'],'Soprannaturale':['Supernatural','Sobrenatural'],
 'Formato':['Format','Formato'],'Tutti i formati':['All formats','Todos los formatos'],'Serie TV':['TV series','Series de TV'],'Film':['Film','Película'],'Speciali':['Specials','Especiales'],'Solo anime':['Anime only','Solo anime'],
 'Anno':['Year','Año'],'Tutti gli anni':['All years','Todos los años'],'Stato':['Status','Estado'],'Tutti gli stati':['All statuses','Todos los estados'],'In corso':['Ongoing','En emisión'],'Conclusi':['Completed','Finalizados'],'In arrivo':['Coming soon','Próximamente'],
 'Voto minimo':['Minimum rating','Valoración mínima'],'Qualsiasi voto':['Any rating','Cualquier valoración'],'Guida o piattaforma':['Guide or platform','Guía o plataforma'],'Tutte le schede':['All titles','Todas las fichas'],'Piattaforme':['Platforms','Plataformas'],'Con guida':['With guide','Con guía'],'Link episodi':['Episode links','Enlaces a episodios'],'Con trama':['With synopsis','Con sinopsis'],
 'Durata singola':['Runtime','Duración'],'Tutte le durate':['Any runtime','Todas las duraciones'],'Fino a 15 minuti':['Up to 15 minutes','Hasta 15 minutos'],'Oltre 15–30 min':['Over 15–30 min','Más de 15–30 min'],'Oltre 30 minuti':['Over 30 minutes','Más de 30 minutos'],
 'Ordina':['Sort','Ordenar'],'Ordine predefinito':['Default order','Orden predeterminado'],'Titolo A–Z':['Title A–Z','Título A–Z'],'Valutazione':['Rating','Valoración'],'Data di uscita':['Release date','Fecha de estreno'],'Fonte ricerca':['Search source','Fuente de búsqueda'],'Catalogo locale':['Local catalogue','Catálogo local'],'Ricerca Jikan':['Jikan search','Búsqueda Jikan'],'Filtri catalogo':['Catalogue filters','Filtros del catálogo']
};
function staticUI(){
 const d=root.document;if(!d?.getElementById('q'))return;
 const l=current(),translate=s=>l==='it'?s:dict[s]?.[l==='en'?0:1]||s;
 for(const id of ['genre','type','year','state','minimum','provider24','length24','sort','searchSource']){
  const e=d.getElementById(id);if(!e)continue;e.lang=l;
  const aria=e.getAttribute('aria-label');if(aria)e.setAttribute('aria-label',translate(aria));
  for(const o of e.options)if(o.textContent!==translate(o.textContent))o.textContent=translate(o.textContent);
  const label=e.closest('label');if(label){label.lang=l;for(const child of label.childNodes)if(child.nodeType===3&&child.textContent.trim()){const old=child.textContent.trim();child.textContent=child.textContent.replace(old,translate(old))}}
 }
 for(const [id,k] of [['clearFilters','clear'],['apply','apply'],['prev','prev'],['next','next']]){const e=d.getElementById(id);if(e){e.lang=l;e.textContent=t(k)}}
 for(const id of ['search','suggest','status','heading','page','activeFilters','filterCount']){const e=d.getElementById(id);if(e)e.lang=l}
 const input=d.getElementById('q');input.setAttribute('aria-label',t('input'));input.placeholder=root.innerWidth<600&&d.activeElement!==input?t('search'):t('prompt');
 d.getElementById('suggest')?.setAttribute('aria-label',t('suggest'));
 d.querySelector('#search button')?.setAttribute('aria-label',t('search'));
}
const api=Object.freeze({language,current,t,yearOf,yearQuery,yearResults,source,kind,summary,staticUI});
if(typeof module!=='undefined'&&module.exports)module.exports=api;
root.playSearch75=api;
if(root.document)root.document.addEventListener('DOMContentLoaded',staticUI,{once:true});
})(typeof window==='undefined'?globalThis:window);
