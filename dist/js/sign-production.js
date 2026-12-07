const endpoint = '/api/v2/asl-videos';

export function mountSignProduction(scope, textarea, signal) {
  const $ = selector => scope.querySelector(selector);
  const generate = $('[data-avatar-generate]');
  const status = $('[data-avatar-status]');
  const player = $('[data-avatar-player]');
  const download = $('[data-avatar-download]');
  const errorDialog = $('[data-avatar-error]');
  const errorDetail = $('[data-avatar-error-detail]');
  let available = false;
  let busy = false;
  let videoUrl;

  function controls() {
    generate.disabled = !available || busy || !textarea.value.trim();
  }

  generate.addEventListener('click', async () => {
    if (generate.disabled) return;
    busy = true;
    controls();
    status.textContent = 'Rendering your ASL animation…';
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textarea.value.trim() }),
        signal,
      });
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(typeof body?.detail === 'string' ? body.detail : 'The video could not be generated.');
      }
      const video = await response.blob();
      if (video.type !== 'video/mp4' || !video.size) throw new Error('The server returned an invalid video.');
      if (signal.aborted) return;
      player.pause();
      if (videoUrl) URL.revokeObjectURL(videoUrl);
      videoUrl = URL.createObjectURL(video);
      player.src = videoUrl;
      download.href = videoUrl;
      player.hidden = false;
      download.hidden = false;
      status.textContent = 'Video ready.';
      if (player.getClientRects().length) {
        const bounds = player.getBoundingClientRect();
        if (bounds.bottom > window.innerHeight || bounds.top < 80) {
          player.scrollIntoView({ block: 'start' });
        }
        const source = videoUrl;
        player.play().catch(error => {
          if (!signal.aborted && videoUrl === source && error.name === 'NotAllowedError') {
            status.textContent = 'Video ready. Press Play to start.';
          }
        });
      }
    } catch (error) {
      if (!signal.aborted) {
        status.textContent = 'Video generation failed.';
        errorDetail.textContent = error.message;
        if (!errorDialog.open) errorDialog.showModal();
      }
    } finally {
      busy = false;
      controls();
    }
  }, { signal });

  errorDialog.addEventListener('close', () => textarea.focus(), { signal });
  player.addEventListener('error', () => {
    if (!player.hidden) status.textContent = 'This browser could not play the video. Try downloading it.';
  }, { signal });
  signal.addEventListener('abort', () => {
    player.pause();
    if (videoUrl) URL.revokeObjectURL(videoUrl);
  }, { once: true });

  fetch(endpoint + '/status', { signal, cache: 'no-store' }).then(async response => {
    if (!response.ok) throw new Error();
    const result = await response.json();
    if (signal.aborted) return;
    available = result.available === true;
    status.textContent = available ? 'Local renderer ready.' : result.message || 'The ASL renderer is unavailable.';
    controls();
  }).catch(() => {
    if (!signal.aborted) status.textContent = 'Start the SignBridge server to generate ASL videos.';
  });
  return controls;
}
