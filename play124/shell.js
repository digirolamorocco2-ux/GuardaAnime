/* Play124 — guscio per le pagine generate dal browser.
   Usa lo stesso frammento delle pagine statiche: nessun markup duplicato. */
(function(){
  if(document.getElementById('p124shell')||document.getElementById('p123mast'))return;
  var host=document.createElement('div');
  function place(fragment){
    host.innerHTML=fragment;
    var header=host.firstElementChild;
    if(!header)return;
    var p=location.pathname.replace(/\/index\.html$/,'/');
    header.querySelectorAll('[data-p124-nav]').forEach(function(a){
      var key=a.dataset.p124Nav;
      if(key==='/'?p==='/':p.indexOf(key)===0)a.setAttribute('aria-current','page');
    });
    var skip=document.querySelector('.play83Skip');
    if(skip&&skip.nextSibling)document.body.insertBefore(header,skip.nextSibling);
    else document.body.insertBefore(header,document.body.firstChild);
  }
  fetch('/play124/shell-fragment.html',{credentials:'same-origin'})
    .then(function(r){return r.ok?r.text():''})
    .then(function(t){if(t)place(t)})
    .catch(function(){});
})();
