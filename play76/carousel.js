(() => {
  'use strict';
  const spot = document.querySelector('[data-play76-featured]'), data = document.getElementById('featured76Data');
  if (!spot || !data) return;
  const items = JSON.parse(data.textContent), cover = spot.querySelector('#cover18');
  const intro = spot.querySelector('.arrival27'), dots = [...spot.querySelectorAll('.slides18 button')];
  const arrows = [...spot.querySelectorAll('.arrows18 button')];
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let active = 0, start = null;
  const imageState = () => {
    if (!cover.complete) { if (intro) intro.hidden = motion.matches; return; }
    if (intro) intro.hidden = true;
    spot.dataset.coverError = String(!cover.naturalWidth);
    spot.classList.toggle('arrived27', Boolean(cover.naturalWidth));
  };
  cover.addEventListener('load', imageState);
  cover.addEventListener('error', imageState);
  const select = (i, animate = true) => {
    active = (i + items.length) % items.length;
    const item = items[active];
    spot.dataset.issue = String(active);
    for (const [selector, value] of [['#name18',item.title],['#meta18',item.meta],['#story18',item.story],['.stamp18',item.stamp]]) {
      spot.querySelector(selector).textContent = value;
    }
    spot.querySelector('#watch18').setAttribute('href', item.href);
    spot.querySelector('#credits76').setAttribute('href', item.creditHref);
    dots.forEach((b,j) => b.setAttribute('aria-pressed', String(j === active)));
    if (cover.getAttribute('src') !== item.poster) {
      spot.dataset.coverError = 'false';
      spot.classList.remove('arrived27');
      cover.setAttribute('src', item.poster);
    }
    imageState();
    if (animate && !motion.matches) {
      const copy = spot.querySelector('.copy18');
      copy.getAnimations?.().forEach(a => a.cancel());
      copy.animate?.([{opacity: .65},{opacity: 1}], {duration: 220});
    }
  };
  dots.forEach((b,i) => {
    b.setAttribute('aria-label','Mostra '+items[i].title);
    b.style.backgroundImage = 'url("' + items[i].poster + '")';
    b.addEventListener('click', () => select(i));
  });
  arrows.forEach((b,i) => b.addEventListener('click', () => select(active + (i ? 1 : -1))));
  spot.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || !['ArrowLeft','ArrowRight','Home','End'].includes(e.key)) return;
    if (!e.target.closest('.slides18,.arrows18')) return;
    e.preventDefault();
    // The legacy global spatial-navigation listener must not steal carousel focus.
    e.stopPropagation();
    select(e.key === 'Home' ? 0 : e.key === 'End' ? items.length-1 : active + (e.key === 'ArrowRight' ? 1 : -1));
    if (e.target.closest('.slides18')) dots[active].focus({preventScroll:true});
  });
  spot.addEventListener('touchstart', e => { start = e.touches.length === 1 ? e.touches[0] : null; }, {passive:true});
  spot.addEventListener('touchcancel', () => {start = null;}, {passive:true});
  spot.addEventListener('touchend', e => {
    if (!start) return;
    const t = e.changedTouches[0], dx = t.clientX-start.clientX, dy=t.clientY-start.clientY;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy)*1.6) select(active-Math.sign(dx));
    start = null;
  }, {passive:true});
  select(0, false);
  spot.querySelector('.slides18').hidden = false;
  spot.querySelector('.arrows18').hidden = false;
})();
