const archive = document.querySelector('#archivo');
const shareButton = document.querySelector('.share-button');
const shareStatus = document.querySelector('.share-status');
const shareFallback = document.querySelector('.share-fallback');
const shareLink = document.querySelector('#share-link');

archive.querySelector('.archive-menu').addEventListener('click', event => {
  if (event.target.closest('a')) archive.open = false;
});

shareButton.hidden = false;
shareButton.addEventListener('click', async () => {
  const url = new URL(location.href);
  url.search = '';
  url.hash = 'consejo-001';
  const title = 'Consejo #001 — La armonía comienza en tu entrada';
  shareStatus.textContent = '';

  if (navigator.share) {
    try {
      await navigator.share({ title, url: url.href });
      return;
    } catch (error) {
      if (error.name === 'AbortError') return;
    }
  }

  try {
    await navigator.clipboard.writeText(url.href);
    shareStatus.textContent = 'Enlace copiado.';
  } catch {
    shareFallback.hidden = false;
    shareLink.value = url.href;
    shareLink.focus();
    shareLink.select();
  }
});
