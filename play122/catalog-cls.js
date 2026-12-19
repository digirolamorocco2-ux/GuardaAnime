/* Play122 — tiene fermo il catalogo mentre il JavaScript aggiunge i suoi
   blocchi. Il segnaposto riserva l'altezza finale; a ogni inserimento si
   accorcia della stessa quantità, quindi ciò che sta sotto non si muove.
   MutationObserver agisce prima del disegno: lo scatto non si vede.
   Il controllo si spegne dopo sei secondi. */
(function () {
  var GUARDS = [
    ['play87-search', '.p122-search-space', '#play114Lead'],
    ['play91-local', '.p122-tools-space', '.films']
  ];

  function watch(boxId, spaceSelector, anchorSelector) {
    var box = document.getElementById(boxId);
    if (!box) return;
    var ph = box.querySelector(':scope > ' + spaceSelector);
    var anchor = box.querySelector(anchorSelector);
    if (!ph || !anchor) return;

    var reserved = ph.getBoundingClientRect().height;
    if (!reserved) return;
    var base = anchor.getBoundingClientRect().top;
    var observer = null;

    function settle() {
      if (!ph.isConnected) return;
      var shift = anchor.getBoundingClientRect().top - base;
      var want = ph.getBoundingClientRect().height - shift;
      if (want <= 1) {
        ph.remove();
        if (observer) observer.disconnect();
        return;
      }
      ph.style.height = want + 'px';
    }

    observer = new MutationObserver(settle);
    observer.observe(box, { childList: true });
    settle();
    setTimeout(function () {
      if (observer) observer.disconnect();
    }, 6000);
  }

  for (var i = 0; i < GUARDS.length; i++) {
    watch(GUARDS[i][0], GUARDS[i][1], GUARDS[i][2]);
  }
})();
