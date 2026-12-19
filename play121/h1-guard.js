/* Play121 — un solo H1 per pagina, anche quando il secondo arriva dal
   JavaScript (per esempio «Il mio spazio» su /profilo/). Se compare un
   secondo H1 visibile, il titolo del carosello #name18 diventa H2: id,
   classi, attributi e contenuto restano identici, cambia solo il livello. */
(function () {
  var done = false;
  var observer = null;

  function visible(el) {
    if (el.checkVisibility) {
      return el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true });
    }
    return el.offsetParent !== null;
  }

  function demote() {
    if (done) return;
    var h1s = Array.prototype.filter.call(document.querySelectorAll('h1'), visible);
    if (h1s.length < 2) return;
    var hero = document.getElementById('name18');
    if (!hero || hero.tagName !== 'H1') return;
    var h2 = document.createElement('h2');
    for (var i = 0; i < hero.attributes.length; i++) {
      h2.setAttribute(hero.attributes[i].name, hero.attributes[i].value);
    }
    while (hero.firstChild) h2.appendChild(hero.firstChild);
    hero.replaceWith(h2);
    done = true;
    if (observer) observer.disconnect();
  }

  var pending = 0;
  function schedule() {
    if (done || pending) return;
    pending = requestAnimationFrame(function () {
      pending = 0;
      demote();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule);
  } else {
    schedule();
  }
  observer = new MutationObserver(schedule);
  observer.observe(document.documentElement, { childList: true, subtree: true });
  window.addEventListener('load', schedule);
})();
