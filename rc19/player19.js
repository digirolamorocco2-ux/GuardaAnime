(()=>{
 const video=document.querySelector('video'),rail=document.querySelector('.rail19'),current=rail.querySelector('[aria-current]');
 rail.scrollLeft=current.offsetLeft-10;
 try{
  const filters=new URLSearchParams(sessionStorage.getItem('ga.back19')||'');
  if(filters.get('q')||filters.get('tipo'))for(const a of document.querySelectorAll('a[href="./catalogo.html"]'))a.search=filters.toString();
 }catch{}
 const key='ga.done.'+video.dataset.slug;
 const mark=document.createElement('button');mark.className='mark19';document.querySelector('.pager19').append(mark);
 let done=false;try{done=!!localStorage.getItem(key)}catch{}
 function display(){mark.setAttribute('aria-pressed',String(done));mark.textContent=done?'✓ Visto':'Segna come visto'}
 function set(value){done=value;display();try{if(done)localStorage.setItem(key,'true');else localStorage.removeItem(key)}catch{mark.textContent+=' · Solo per ora'}}
 mark.onclick=()=>set(!done);display();
 video.addEventListener('ended',()=>{set(true);const next=document.querySelector('.pager19 a:last-of-type');if(next?.textContent.includes('Successivo')){next.classList.add('ready19');next.focus({preventScroll:true})}});
})();
