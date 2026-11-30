const endpoint = '/api/v2/video-generations';
const pollInterval = 4000;
const pollLimit = 5 * 60 * 1000;

export function mountSeedance(scope, textarea, signal) {
  const $ = selector => scope.querySelector(selector);
  const generate = $('[data-seedance-generate]');
  const retry = $('[data-seedance-retry]');
  const status = $('[data-seedance-status]');
  const player = $('[data-seedance-player]');
  const link = $('[data-seedance-link]');
  let available = false;
  let busy = false;
  let identifier;
  let timer;
  let deadline;

  function controls() {
    generate.disabled = !available || busy || !!identifier || !textarea.value.trim();
    retry.hidden = busy || !identifier;
  }

  async function request(path, options = {}) {
    const reply = await fetch(endpoint + path, { ...options, signal, cache: 'no-store' });
    const body = await reply.json().catch(() => null);
    if (!reply.ok || !body) {
      throw Object.assign(new Error(typeof body?.detail === 'string' ? body.detail : 'The Seedance service is unavailable.'), {
        status: reply.status,
      });
    }
    return body;
  }

  function pause(message) {
    if (signal.aborted) return;
    busy = false;
    status.textContent = message;
    controls();
  }

  async function poll() {
    if (signal.aborted) return;
    try {
      const job = await request('/' + encodeURIComponent(identifier));
      if (signal.aborted) return;
      if (job.status === 'queued' || job.status === 'running') {
        if (Date.now() >= deadline) {
          pause('Seedance is still processing. Check this task again later.');
          return;
        }
        status.textContent = job.status === 'queued' ? 'Queued at Seedance…' : 'Seedance is generating your video…';
        timer = setTimeout(poll, pollInterval);
        return;
      }
      identifier = undefined;
      if (job.status === 'succeeded') {
        player.src = job.video_url;
        link.href = job.video_url;
        player.hidden = false;
        link.hidden = false;
        pause('Video ready. The provider link is temporary.');
      } else {
        pause(job.message || `Seedance task ${job.status}.`);
      }
    } catch (error) {
      if (error.status === 404) identifier = undefined;
      pause(error.message);
    }
  }

  generate.addEventListener('click', async () => {
    const prompt = textarea.value.trim();
    if (generate.disabled || !prompt) return;
    busy = true;
    player.pause();
    player.hidden = true;
    player.removeAttribute('src');
    player.load();
    link.hidden = true;
    link.removeAttribute('href');
    status.textContent = 'Submitting prompt to Seedance…';
    controls();
    try {
      const job = await request('', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt }),
      });
      if (signal.aborted) return;
      identifier = job.id;
      deadline = Date.now() + pollLimit;
      poll();
    } catch (error) {
      pause(error.status ? error.message : 'Connection lost during submission. Check the provider console before submitting again.');
    }
  }, { signal });

  retry.addEventListener('click', () => {
    busy = true;
    deadline = Date.now() + pollLimit;
    status.textContent = 'Checking your Seedance task…';
    controls();
    poll();
  }, { signal });
  player.addEventListener('error', () => {
    if (!player.hidden) status.textContent = 'The video could not play here. Try opening the provider link.';
  }, { signal });
  signal.addEventListener('abort', () => {
    clearTimeout(timer);
    player.pause();
  }, { once: true });

  request('/status').then(result => {
    if (signal.aborted) return;
    available = result.available === true;
    status.textContent = available ? '5 seconds · 720p · Silent' : 'Seedance is not configured on this server.';
    controls();
  }).catch(() => {
    if (!signal.aborted) status.textContent = 'Start the SignBridge server to connect to Seedance.';
  });
  return controls;
}
