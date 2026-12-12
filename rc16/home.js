(()=>{
 const sources=SOURCE_LINKS;
 const items=[
 ['Pepper & Carrot','Gli ingredienti segreti','Ep. 3','3:25','ga0'],
 ['Caminandes','Llama Drama','Ep. 1','1:30','ga1'],
 ['Caminandes','Gran Dillama','Ep. 2','2:26','ga2'],
 ['Caminandes','Llamigos','Ep. 3','2:30','ga3'],
 ['Pepper & Carrot','La gara di pozioni','Ep. 6 · Sub ITA','7:35','pepper-carrot-6'],
 ['Morevna','Morevna · Episodio 3','Ep. 3','10:18','morevna-3'],
 ['Namakura Gatana','La spada smussata','1917','4:19','namakura-gatana'],
 ['Kobu-tori Jiisan','Il vecchio e i tengu','1929','10:25','kobutori-jiisan']];
 const $g=s=>document.querySelector(s), hero=$g('.hero'),nav=$g('nav');
 const shelf=document.createElement('section');shelf.id='ga16-shelf';
 shelf.innerHTML='<div class="gaHead"><h2>Guarda qui</h2><div><button aria-label="Video precedenti">←</button><button aria-label="Video successivi">→</button></div></div><div class="gaRow"></div>';
 document.querySelector('body>header').after(shelf);
 const row=shelf.lastElementChild;
 let resume={};try{resume=JSON.parse(localStorage.getItem('ga16-watch')||'{}')||{}}catch{}
 const order=[0,4,1,2,3,5,6,7];
 function cards(){
 row.innerHTML=order.map(i=>{
 const [series,name,ep,len]=items[i],p=resume[i];
 return '<button class="gaCard" data-play="'+i+'"><span class="gaStill"><img src="/ga16/'+i+'.webp" alt=""><b>'+len+'</b><progress max="100" value="'+(Number(p?.percent)||0)+'"></progress></span><small>'+series+' · '+ep+'</small><strong>'+(p?.time?'Riprendi · ':'')+name+'</strong></button>'
 }).join('');
 }
 cards();
 shelf.querySelectorAll('.gaHead button').forEach((b,i)=>b.onclick=()=>row.scrollBy({left:(i?1:-1)*(row.firstElementChild.offsetWidth+16),behavior:'smooth'}));
 const feature=document.createElement('div');feature.className='gaSpot';
 feature.innerHTML='<small>IN PRIMO PIANO　 /　 EPISODIO 3</small><h1>Pepper <em>&amp;</em> Carrot</h1><p>Gli ingredienti segreti</p><div class="gaSub">Fantasy　·　3 min　·　Audio inglese</div><button data-play="0">▶　Guarda ora</button><button id="gaAll">Tutti i video</button>';
 hero.before(feature);
 const search=$g('#search');nav.after(search);
 $g('#gaAll').onclick=()=>shelf.scrollIntoView({block:'start'});
 const dlg=document.createElement('dialog');dlg.id='gaPlayer';dlg.setAttribute('aria-labelledby','gaTitle');
 dlg.innerHTML='<div class="gaHead"><h2 id="gaTitle"></h2><button aria-label="Chiudi video">×</button></div><video controls playsinline preload="none"></video><p></p><button id="gaNext">Prossimo episodio →</button>';
 document.body.append(dlg);
 let current=-1;
 const v=dlg.querySelector('video');
 function save(){
 if(current<0||!v.duration||v.currentTime<1)return;
 if(v.ended||v.duration-v.currentTime<3)delete resume[current];
 else resume[current]={time:v.currentTime,percent:100*v.currentTime/v.duration};
 try{localStorage.setItem('ga16-watch',JSON.stringify(resume))}catch{}
 }
 v.onpause=save;v.onended=save;window.addEventListener('pagehide',save);
 dlg.querySelector('button').onclick=()=>dlg.close();
 dlg.onclose=()=>{save();current=-1;v.pause();v.removeAttribute('src');v.load();cards()};
 function play(i){
 if(!items[i])return;
 save();current=i;
 const [series,name,ep,len,slug]=items[i];
 $g('#gaTitle').textContent=series+' · '+ep+' — '+name;
 if(!dlg.open)dlg.showModal();
 const next=({0:4,1:2,2:3})[i],btn=$g('#gaNext');
 btn.hidden=next===undefined;btn.onclick=()=>play(next);
 if(next!==undefined)btn.textContent='Vai a '+items[next][2]+' →';
 const license=['by-sa/4.0','by/3.0','by-sa/3.0','by/3.0'][i];
 const credit=['Morevna Project · David Revoy','Pablo Vazquez, Beorn Leonard, Francesco Siddi · Jan Morgenstern','Pablo Vazquez, Beorn Leonard, Francesco Siddi · Jan Morgenstern','Blender Foundation'][i];
 dlg.querySelector('p').innerHTML=i<4?credit+' · <a href="'+sources[i]+'" target="_blank" rel="noopener">Video e fotogrammi</a> · <a href="https://creativecommons.org/licenses/'+license+'/" target="_blank" rel="noopener">CC '+license.toUpperCase()+'</a> · WebM ridotto, anteprime estratte':'<a href="/local-video/'+(i===5?'index':slug)+'.html">Pagina originale e crediti</a>';
 v.poster='/ga16/'+i+'.webp';v.src='/local-video/'+slug+'.webm';
 v.onloadedmetadata=()=>{if(resume[i]?.time)v.currentTime=resume[i].time};
 if(i===4){
 const s=document.createElement('script');s.src='/local-video/pepper-it.js';
 function subs(){if(current!==4)return;let track=v.textTracks[0];if(!track){track=v.addTextTrack('subtitles','Italiano','it');for(const [a,b,t] of pepperItalianCues)track.addCue(new VTTCue(a,b,t))}track.mode='showing'}
 if(typeof pepperItalianCues!=='undefined')subs();else{s.onload=subs;document.body.append(s)}
 }else if(v.textTracks[0])v.textTracks[0].mode='disabled';
 v.play().catch(()=>{});
 }
 document.addEventListener('click',e=>{const el=e.target.closest('[data-play]');if(el)play(+el.dataset.play)});
 function sync(){document.body.classList.toggle('gaHome',location.pathname==='/'&&$g('#detailPage').hidden)}
 new MutationObserver(sync).observe($g('#detailPage'),{attributes:true,attributeFilter:['hidden']});
 new MutationObserver(sync).observe($g('.rc14-page'),{childList:true});
 window.addEventListener('popstate',sync);sync();
 const n=new URLSearchParams(location.search).get('guarda');if(n!==null&&/^[0-7]$/.test(n))play(+n);
})();
