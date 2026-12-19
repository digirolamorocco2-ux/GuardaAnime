// Play113: player a facciata. Nessun iframe nell'HTML statico: nasce al clic,
// dentro una cornice 16/9 già dimensionata, quindi non sposta il contenuto.
(() => {
  const NOCOOKIE = 'https://www.youtube-nocookie.com/embed/';
  const ALLOW = 'accelerometer; clipboard-write; encrypted-media; picture-in-picture; web-share';

  document.addEventListener('click', (event) => {
    const button = event.target.closest('.play113Play');
    if (!button) return;
    const card = button.closest('.play113Card');
    const stage = card && card.querySelector('.play113Stage');
    const id = button.dataset.id;
    if (!stage || !id) return;

    const source = button.dataset.kind === 'playlist'
      ? NOCOOKIE + 'videoseries?list=' + encodeURIComponent(id)
      : NOCOOKIE + encodeURIComponent(id);

    const frame = document.createElement('iframe');
    frame.src = source;
    frame.loading = 'lazy';
    frame.allow = ALLOW;
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.title = button.dataset.title || 'Video';

    stage.textContent = '';
    stage.append(frame);
    stage.hidden = false;
    button.hidden = true;
    stage.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
})();
