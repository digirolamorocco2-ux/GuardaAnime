/* Castle House · Home Play. Existing precise results, submit and keys take priority. */
(() => {
  'use strict';
  function mount() {
    const by = id => document.getElementById(id);
    const q = by('p120q'), form = by('p123catalog'), list = by('p123hints');
    if (!q || !form || !list || q.getAttribute('aria-controls') !== list.id || !form.contains(q)) return;
    const clean = s => s.normalize('NFKD').toLowerCase().replace(/\p{M}/gu,'').replace(/['’ʼ]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
    function near(a,b) {
      if (Math.min(a.length,b.length) < 4 || Math.abs(a.length-b.length) > 1 || /\d/.test(a+b)) return false;
      if (a.length < b.length) return near(b,a);
      let i=0;
      while(i<b.length && a[i]===b[i]) i++;
      if (a.length>b.length) return a.slice(i+1)===b.slice(i);
      return a.slice(i+1)===b.slice(i+1) || (a[i+1]===b[i] && a[i]===b[i+1] && a.slice(i+2)===b.slice(i+2));
    }
    function rank(words,terms) {
      let penalty = 0, typo = false;
      for (const t of terms) {
        if (words.includes(t)) continue;
        if (t.length>1 && !/\d/.test(t) && words.some(w=>w.startsWith(t))) { penalty++; continue; }
        if (typo || !words.some(w=>near(t,w))) return -1;
        typo = true;
        penalty += 10;
      }
      return penalty;
    }
    function assist(event) {
      if (event.isComposing || form.hidden || !list.hidden || list.childElementCount || q.getAttribute('aria-expanded')!=='false') return;
      const term = clean(q.value);
      if (term.length<3 || term.length>96) return;
      const terms = term.split(' ');
      if (terms.length>8) return;
      const matches = new Map();
      for (const a of document.querySelectorAll('#p123sources a[data-p123-id],#ga17home .film17 a[href]')) {
        const href = a.getAttribute('href');
        if (!href || !/^\/local-video\/[^\s\\]+$/.test(href) || a.closest('[hidden]') || matches.has(href)) continue;
        const title = (a.querySelector('h3')?.textContent || a.innerText || '').trim();
        if (!title) continue;
        const score = rank(clean(title).split(' '),terms);
        if (score>=0) matches.set(href,{href,title,score});
      }
      for (const item of [...matches.values()].sort((a,b)=>a.score-b.score).slice(0,5)) {
        const opt=document.createElement('a');
        opt.id='ch8option'+list.childElementCount;
        opt.href=item.href;
        opt.textContent=item.title;
        opt.setAttribute('role','option');
        opt.setAttribute('aria-selected','false');
        opt.tabIndex=-1;
        list.append(opt);
      }
      if (list.childElementCount) {
        list.hidden=false;
        q.setAttribute('aria-expanded','true');
      }
    }
    q.addEventListener('input',assist);
    q.addEventListener('focus',assist);
    q.setAttribute('aria-keyshortcuts','/');
    document.addEventListener('keydown', e => {
      if (e.key!=='/' || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.repeat || e.isComposing) return;
      if (e.target?.isContentEditable || e.target?.closest?.('input,textarea,select,button,[role="textbox"],[role="combobox"],[contenteditable]') || document.querySelector('dialog[open], [aria-modal="true"]:not([hidden]), #p123more[open]')) return;
      const target = form.hidden ? by('q') : q;
      if (!target || target.disabled || !target.getClientRects().length) return;
      target.focus();
      if (document.activeElement===target) e.preventDefault();
    });
  }
  if (document.readyState==='loading') document.addEventListener('DOMContentLoaded',mount,{once:true});
  else mount();
})();
