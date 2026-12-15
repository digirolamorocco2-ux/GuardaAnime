/* Shared editorial appearance — no account, analytics or remote dependency. */
(() => {
  'use strict';
  if (window.drPreferences58) return;
  const root = document.documentElement, play = location.hostname === 'play.digirolamorocco.com' || location.hostname.startsWith('guardaanime.') || !!document.querySelector('meta[name=dr-play]');
  const themes = ['classic','dark','paper','gold','blue','green','auto'];
  const langs = ['auto','it','en','es'];
  const colors = ['default','teal','blue','green','violet','red','amber'];
  const local = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k,v) { try { localStorage.setItem(k,v); } catch {} }
  };
  const cookie = (k) => document.cookie.split(';').map(s=>s.trim()).find(s=>s.startsWith(k+'='))?.slice(k.length+1);
  function save(k,v) {
    local.set(k,v);
    if (location.hostname === 'digirolamorocco.com' || location.hostname.endsWith('.digirolamorocco.com'))
      document.cookie=k+'='+v+'; Domain=digirolamorocco.com; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
  }
  function choose(k, allowed, fallback) {
    const value=cookie(k)||local.get(k);
    return allowed.includes(value)?value:fallback;
  }
  function oldTheme() {
    try { return JSON.parse(local.get('digirolamorocco-preferences-v1')||'{}').theme; } catch { return null; }
  }
  const system=matchMedia('(prefers-color-scheme: dark)');
  function state() {
    const previous=cookie('dr_theme_v1')||oldTheme();
    return {theme:choose('dr_theme_mode_v1',['auto'],'')==='auto'?'auto':themes.includes(previous)?previous:'classic',
      language:choose('dr_language_v1',langs,choose('dr-language-mode',langs,play?choose('play.language.v1',langs,'auto'):'auto')),
      color:choose('dr_accent_v1',colors,'default')};
  }
  function actualLanguage(mode) {
    const auto=(navigator.language||'en').slice(0,2).toLowerCase();
    return mode==='auto'?(langs.includes(auto)?auto:'en'):mode;
  }
  function applyTheme(s) {
    const actual=s.theme==='auto'?(system.matches?'dark':'classic'):s.theme;
    root.dataset.siteTheme=actual;
    root.dataset.theme=actual;
    root.dataset.drTheme=actual;
    root.dataset.drAccent=s.color;
    if(play)root.dataset.drPlay='true';
    root.style.colorScheme=['dark','gold','blue','green'].includes(actual)?'dark':'light';
    if(s.theme==='auto'){
      try { local.set('digirolamorocco-preferences-v1',JSON.stringify({...JSON.parse(local.get('digirolamorocco-preferences-v1')||'{}'),theme:actual})); } catch {}
    }
  }
  function selectTheme(v) {
    if(!themes.includes(v))return;
    save('dr_theme_mode_v1',v==='auto'?'auto':'manual');
    const actual=v==='auto'?(system.matches?'dark':'classic'):v;
    save('dr_theme_v1',actual);
    window.drSharedTheme?.save(actual);
    try { local.set('digirolamorocco-preferences-v1',JSON.stringify({...JSON.parse(local.get('digirolamorocco-preferences-v1')||'{}'),theme:actual})); } catch {}
    applyTheme({...state(),theme:v});
  }
  function selectLanguage(v) {
    if(!langs.includes(v))return;
    save('dr_language_v1',v);local.set('dr-language-mode',v);
    if(play)local.set('play.language.v1',actualLanguage(v));
    window.drSharedLanguage?.save(v);
    location.reload();
  }
  const words={
    it:['Aspetto e lingua','Tema','Automatico','Chiaro','Scuro','Carta','Oro','Blu notte','Verde notte','Lingua','Colore principale','Originale','Petrolio','Blu','Verde','Viola','Rosso','Ambra','Ripristina','Chiudi','La lingua dei contenuti resta quella disponibile.'],
    en:['Appearance and language','Theme','Automatic','Light','Dark','Paper','Gold','Midnight blue','Forest green','Language','Accent colour','Original','Teal','Blue','Green','Violet','Red','Amber','Reset','Close','Content remains in its available language.'],
    es:['Aspecto e idioma','Tema','Automático','Claro','Oscuro','Papel','Oro','Azul noche','Verde bosque','Idioma','Color principal','Original','Petróleo','Azul','Verde','Violeta','Rojo','Ámbar','Restablecer','Cerrar','El contenido conserva su idioma disponible.']
  };
  function render() {
    const s=state(), l=actualLanguage(s.language), t=words[l]||words.en;
    applyTheme(s);
    const dialog=document.querySelector('#drPrefs58');
    if(!dialog)return;
    for(const e of dialog.querySelectorAll('[data-p58]'))e.textContent=t[Number(e.dataset.p58)];
    for(const k of ['theme','language','color'])dialog.querySelector('[name="'+k+'"]').value=s[k];
    const trigger=document.querySelector('#drPrefs58Open');trigger.textContent=t[0];trigger.setAttribute('aria-label',t[0]);
  }
  function init() {
    if(document.querySelector('#drPrefs58'))return;
    const dialog=document.createElement('dialog'), trigger=document.createElement('button');
    dialog.id='drPrefs58';dialog.setAttribute('aria-labelledby','drPrefs58Title');
    trigger.id='drPrefs58Open';trigger.type='button';trigger.setAttribute('aria-haspopup','dialog');
    const options=(values,indices)=>values.map((v,i)=>'<option value="'+v+'" data-p58="'+indices[i]+'"></option>').join('');
    dialog.innerHTML='<form method="dialog"><h2 id="drPrefs58Title" data-p58="0"></h2><label><span data-p58="1"></span><select name="theme">'+options(['auto','classic','dark','paper','gold','blue','green'],[2,3,4,5,6,7,8])+'</select></label><label><span data-p58="9"></span><select name="language"><option value="auto" data-p58="2"></option><option value="it">Italiano</option><option value="en">English</option><option value="es">Español</option></select></label><label><span data-p58="10"></span><select name="color">'+options(colors,[11,12,13,14,15,16,17])+'</select></label><p data-p58="20"></p><div class="dr58Actions"><button type="button" data-reset58 data-p58="18"></button><button value="close" data-p58="19"></button></div></form>';
    const slot=document.createElement('div');slot.className='drPrefs58Slot';slot.append(trigger);
    const main=document.querySelector('main');
    // Keep settings in normal flow, below navigation and before content, not over media controls.
    if(main&&main.parentElement)main.before(slot);else document.body.prepend(slot);
    document.body.append(dialog);
    trigger.onclick=()=>{render();dialog.showModal();};
    dialog.addEventListener('close',()=>trigger.focus());
    dialog.querySelector('[name=theme]').onchange=e=>{selectTheme(e.target.value);render();};
    dialog.querySelector('[name=color]').onchange=e=>{save('dr_accent_v1',e.target.value);render();};
    dialog.querySelector('[name=language]').onchange=e=>selectLanguage(e.target.value);
    dialog.querySelector('[value=close]').onclick=e=>{e.preventDefault();dialog.close();};
    dialog.querySelector('[data-reset58]').onclick=()=>{selectTheme('classic');save('dr_accent_v1','default');selectLanguage('auto');};
    // Respect explicit changes made from the original settings dialog.
    document.addEventListener('change',e=>{if(e.target.matches('#siteTheme,#theme')&&themes.includes(e.target.value)){selectTheme(e.target.value);render();}});
    window.addEventListener('site:preferences',()=>{if(state().theme!=='auto')render();});
    window.addEventListener('pageshow',render);
    window.addEventListener('storage',render);
    system.addEventListener('change',render);
    render();
  }
  window.drPreferences58={state,applyTheme,actualLanguage};
  applyTheme(state());
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
