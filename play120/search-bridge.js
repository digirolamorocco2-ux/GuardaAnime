/* Play120 — ponte di ricerca fra la Home editoriale e il catalogo.
   Il form della Home invia `?q=`, il catalogo ha gia' la sua ricerca:
   qui il termine viene solo riversato nell'input esistente, che resta
   l'unico proprietario di filtri e risultati. */
(function () {
  var q = new URLSearchParams(window.location.search).get('q');
  if (!q) return;
  var input = document.getElementById('play87-q');
  if (!input) return;
  input.value = q;
  input.dispatchEvent(new Event('input', { bubbles: true }));
})();
