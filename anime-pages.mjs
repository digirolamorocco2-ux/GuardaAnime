import {onePiece} from './one-piece.mjs';

const escape = value => String(value ?? '').replace(/[&<>"']/g, char => ({
  '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
})[char]);

function https(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && !url.username && !url.password ? url.href : '';
  } catch {
    return '';
  }
}

function officialLinks(entries) {
  return entries.map(([label, url]) => {
    const target = https(url);
    return target ? '<li><a href="'+escape(target)+'" target="_blank" rel="noopener noreferrer">'+escape(label)+'</a></li>' : '';
  }).join('');
}

function documentPage(name, body, canonical = '') {
  return '<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+
    escape(name)+' · GuardaAnime</title>'+(canonical?'<link rel="canonical" href="'+escape(canonical)+'">':'')+
    '<style>body{margin:0;background:#14121c;color:#f0edf5;font:16px/1.6 system-ui}main,header nav,footer{max-width:1120px;margin:auto;padding:20px}a{color:#e6c77e}header{border-bottom:1px solid #51475e}header nav{display:flex;flex-wrap:wrap;gap:12px;align-items:center}header nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:8px;text-decoration:none}header nav a:hover{background:#30283d}header nav a:first-child{font-weight:750;margin-right:auto}main h1{font-size:clamp(28px,5vw,52px);line-height:1.15;overflow-wrap:anywhere}@media(max-width:480px){main,header nav,footer{padding:14px}header nav a{padding:0 8px}}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #e6c77e;outline-offset:4px}.skip-link{position:absolute;left:12px;top:-100px}.skip-link:focus{top:12px;z-index:10;background:#14121c;padding:12px}.overview{display:flex;flex-wrap:wrap;gap:24px}.poster{max-width:min(100%,240px);height:auto;object-fit:contain;align-self:start}.overview>div{flex:1 1 260px;min-width:0}.episode-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px;padding:0;list-style:none}.episode-grid li{border:1px solid #51475e;border-radius:12px;padding:16px}.episode-filters{display:flex;flex-wrap:wrap;gap:12px;align-items:end}.episode-filters label{display:grid;gap:4px}input,select,button{font:inherit;min-height:44px;max-width:100%;box-sizing:border-box}.episode-pages{display:flex;gap:16px;flex-wrap:wrap}.breadcrumb{font-size:.875rem;margin-bottom:20px}.overview{padding:clamp(16px,4vw,36px);background:#211b2b;border:1px solid #51475e;border-radius:16px}.action{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:8px;background:#e6c77e;color:#211b2b;font-weight:650;text-decoration:none}.episode-grid li{background:#211b2b}</style><link rel="stylesheet" href="/anime-page.css"></head><body><a class="skip-link" href="#main-content">Vai al contenuto</a><header><nav aria-label="Navigazione principale"><a href="/">GuardaAnime</a><a href="/?catalogo=1">Catalogo</a><a href="/anime/21">One Piece</a></nav></header><main id="main-content" tabindex="-1">'+body+
    '</main><footer><a href="https://github.com/manami-project/anime-offline-database/blob/master/LICENSE">Metadati manami-project · ODbL / DbCL</a></footer></body></html>';
}

async function episodeGuide(request, assets) {
  const requestUrl = new URL(request.url);
  const external = '<h3>Cataloghi ufficiali</h3><ul>'+officialLinks(onePiece.services)+'</ul>';
  const backup = '<section id="episodi"><h2>Episodi di One Piece</h2>'+external+'</section>';
  let snapshot;
  try {
    const asset=await assets.fetch(new Request(new URL('/data/one-piece-episodes.json',request.url)));
    if(!asset.ok)return backup;
    snapshot=await asset.json();
  } catch {
    return backup;
  }
  if(!Array.isArray(snapshot?.episodes))return backup;
  const episodes = snapshot.episodes.filter(e=>e&&Number.isSafeInteger(e.number)&&e.number>0&&Number.isSafeInteger(e.season));
  const years = [...new Set(episodes.map(episode=>episode.season))].sort((a,b)=>a-b);
  const query = (requestUrl.searchParams.get('episodio')||'').trim().slice(0,100);
  const normalize = text => text.normalize('NFD').replace(/\p{M}/gu,'').toLocaleLowerCase('it');
  const terms = normalize(query).split(/\s+/).filter(Boolean);
  const season = Number(requestUrl.searchParams.get('stagione'));
  const seasonFilter = years.includes(season)?season:0;
  const official = new Map(onePiece.episodes.map(entry=>[entry[0],entry]));
  const watchOnly=requestUrl.searchParams.get('fonti')==='1';
  const matches = episodes.filter(episode=>{
    const verified=official.get(episode.number);
    return (!seasonFilter||episode.season===seasonFilter)
      &&(!watchOnly||verified)
      &&(/^\d+$/.test(query) ? episode.number===Number(query)
        : terms.every(term=>normalize([episode.title,verified?.[1]].filter(Boolean).join(' ')).includes(term)));
  });
  const pageSize=24;
  const maxPage=Math.max(1,Math.ceil(matches.length/pageSize));
  const page=Math.min(maxPage,Math.max(1,parseInt(requestUrl.searchParams.get('p'),10)||1));
  const rows=matches.slice((page-1)*pageSize,page*pageSize);
  const nav = target => {
    const params=new URLSearchParams();
    if(query)params.set('episodio',query);
    if(seasonFilter)params.set('stagione',seasonFilter);
    if(watchOnly)params.set('fonti','1');
    if(target>1)params.set('p',target);
    return '/anime/21'+(params.size?'?'+params:'')+'#episodi';
  };

  return '<section id="episodi"><h2>Episodi di One Piece</h2>'+
    '<p>'+episodes.length.toLocaleString('it-IT')+' episodi nella guida · '+official.size+' con link diretto a Crunchyroll</p>'+
    '<form class="episode-filters" action="/anime/21#episodi"><label>Cerca per numero o titolo<input name="episodio" type="search" value="'+escape(query)+'" maxlength="100"></label>'+
    '<label>Anno di trasmissione<select name="stagione"><option value="">Tutti gli anni</option>'+
    years.map(year=>'<option value="'+year+'"'+(year===seasonFilter?' selected':'')+'>'+year+'</option>').join('')+
    '</select></label><label class="episode-checkbox"><input type="checkbox" name="fonti" value="1"'+(watchOnly?' checked':'')+'> Con link di visione</label><button class="action">Filtra episodi</button></form>'+
    '<p role="status">'+matches.length.toLocaleString('it-IT')+' risultati</p>'+
    (rows.length?'':'<p>Nessun episodio trovato. <a href="/anime/21#episodi">Azzera filtri</a></p>')+'<ul class="episode-grid">'+rows.map(episode=>{
      const verified=official.get(episode.number);
      const metadata=https(episode.source);
      const watchUrl=https(verified?.[2]);
      return '<li><p class="episode-number">Episodio '+episode.number+(typeof episode.date==='string'&&episode.date?' · <time datetime="'+escape(episode.date)+'">'+escape(episode.date.split('-').reverse().join('/'))+'</time>':'')+'</p>'+
        '<h3>'+escape(verified?.[1]||episode.title)+'</h3>'+
        (watchUrl?'<a href="'+escape(watchUrl)+'" target="_blank" rel="noopener noreferrer">Apri su Crunchyroll</a>'
          :metadata?'<a href="'+escape(metadata)+'" target="_blank" rel="noopener noreferrer">Scheda episodio su TVmaze</a>':'')+'</li>';
    }).join('')+'</ul>'+
    (maxPage>1?'<nav class="episode-pages" aria-label="Pagine degli episodi">'+
      (page>1?'<a rel="prev" href="'+escape(nav(page-1))+'">Precedente</a>':'')+
      '<span>Pagina '+page+' / '+maxPage+'</span>'+
      (page<maxPage?'<a rel="next" href="'+escape(nav(page+1))+'">Successiva</a>':'')+'</nav>':'')+
    '<p>I collegamenti di visione si aprono sul servizio ufficiale. Disponibilità e lingua possono variare.</p>'+
    external+'<p>Guida episodi: <a href="'+escape(https(snapshot.source)||'https://www.tvmaze.com/')+'">TVmaze</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA</a>. Numeri ordinati per anno e per progressione nella fonte. Titoli della guida prevalentemente in inglese.</p></section>';
}

export async function animePage(request, assets, key) {
  const number=key.startsWith('x')?parseInt(key.slice(1),16):Number(key);
  const url = new URL('/data/anime-'+(number%128)+'.json',request.url);
  let file;
  try { file=await assets.fetch(new Request(url)); } catch { return new Response('Catalogo temporaneamente indisponibile',{status:503}); }
  if(!file.ok)return new Response('Catalogo temporaneamente indisponibile',{status:503});
  let anime;
  try { anime=(await file.json())?.[key]; } catch { return new Response('Catalogo temporaneamente indisponibile',{status:503}); }
  if(!anime)return new Response(documentPage('Scheda assente','<h1>Scheda assente</h1><a href="/?catalogo=1">Torna al catalogo</a>'),{
    status:404,headers:{'Content-Type':'text/html; charset=utf-8'}
  });

  const name=key==='21'?'One Piece':(typeof anime.title==='string'&&anime.title.trim()?anime.title:'Titolo non disponibile');
  const format={TV:'Serie TV',MOVIE:'Film',SPECIAL:'Speciale',TV_SPECIAL:'Speciale TV'}[anime.type]||anime.type;
  const status={FINISHED:'Concluso',ONGOING:'In corso',UPCOMING:'In arrivo'}[anime.status];
  const facts=[format,anime.animeSeason?.year,status].filter(Boolean).map(escape).join(' · ');
  const picture=https(anime.picture);
  const alternativeTitles=[...new Set(Array.isArray(anime.synonyms)?anime.synonyms.filter(x=>typeof x==='string'):[])].filter(title=>title!==name);
  const sources=officialLinks((Array.isArray(anime.sources)?anime.sources:[]).map(https).filter(Boolean).map(url=>[new URL(url).hostname,url]));
  const editorial=key==='21'?await episodeGuide(request,assets):'';
  return new Response(documentPage(name,
    '<nav aria-label="Percorso" class="breadcrumb"><a href="/">Home</a> · <a href="/?catalogo=1">Catalogo</a></nav><article class="overview">'+(picture?'<img class="poster" src="'+escape(picture)+'" alt="">':'')+
    '<div><h1>'+escape(name)+'</h1><p>'+facts+'</p>'+
    (anime.status==='FINISHED'&&anime.episodes>0?'<p>'+escape(anime.episodes)+' episodi nel catalogo</p>':'')+
    (key==='21'?'<p>Rufy e la sua ciurma attraversano la Rotta Maggiore alla ricerca del tesoro One Piece.</p><a class="action" href="#episodi">Vai agli episodi</a> <a href="/?catalogo=1&amp;q=One+Piece">Film e speciali nel catalogo</a>':'')+
    (alternativeTitles.length?'<p>Titoli alternativi · '+alternativeTitles.map(escape).join(' · ')+'</p>':'')+
    '</div></article>'+editorial+
    (sources?'<section><h2>Fonti della scheda</h2><ul>'+sources+'</ul></section>':''),
    new URL('/anime/'+key,request.url).href),{
      headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'public, max-age=900'}
    });
}

const xml = (name, body) => new Response('<?xml version="1.0" encoding="UTF-8"?><'+name+' xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+body+'</'+name+'>',{
  headers:{'Content-Type':'application/xml; charset=utf-8','Cache-Control':'public, max-age=3600'}
});

export async function sitemap(request, assets, index) {
  const origin=new URL(request.url).origin;
  if(!index)return xml('sitemapindex',Array.from({length:9},(_,i)=>'<sitemap><loc>'+escape(origin+'/sitemap-'+(i+1)+'.xml')+'</loc></sitemap>').join(''));
  let asset;
  try { asset=await assets.fetch(new Request(new URL('/data/sitemap-'+index+'.json',request.url))); } catch { return new Response(null,{status:503}); }
  if(!asset.ok)return new Response(null,{status:404});
  let ids;
  try { ids=await asset.json(); } catch { return new Response(null,{status:503}); }
  if(!Array.isArray(ids))return new Response(null,{status:503});
  return xml('urlset',[...new Set(ids.map(String).filter(id=>/^(?:[1-9]\d{0,8}|x[0-9a-f]{8})$/.test(id)))].map(id=>'<url><loc>'+escape(origin+'/anime/'+id)+'</loc></url>').join(''));
}
