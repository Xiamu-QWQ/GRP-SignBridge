import { CaptureSession, validateTrim } from './capture.js';

const timeLabel = value => Number.isFinite(value) ? `${Math.floor(value / 60)}:${(value % 60).toFixed(1).padStart(4, '0')}` : '—';
const MAX_BYTES = 128 * 1024 * 1024;

export function renderVideoFlow() {
  return `<div class="video-flow" data-video-flow>
    <div class="video-service"><span class="video-service-dot" data-service-dot></span><span data-service-label>Connecting to translation service…</span><button type="button" class="studio-text-button" data-video-action="reconnect" hidden>Retry</button></div>
    <fieldset class="video-modes"><legend>Recognition mode</legend>
      <label><input type="radio" name="signbridge-mode" value="sentence" checked><span>Sentence translation</span></label>
      <label><input type="radio" name="signbridge-mode" value="vocabulary"><span>Project vocabulary</span></label>
    </fieldset>
    <details class="video-word-guide" data-word-guide hidden><summary>Supported expressions</summary><p data-word-list></p></details>
    <div class="video-sources" aria-label="Video source">
      <button class="video-source is-selected" type="button" data-video-action="choose"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M12 16V3m-5 5 5-5 5 5M4 15v6h16v-6"/></svg><span>Import a video<small>MP4, MOV or WebM</small></span><span aria-hidden="true">↗</span></button>
      <button class="video-source" type="button" data-video-action="record"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="3" y="5" width="12" height="14" rx="3"/><path d="m15 9 6-4v14l-6-4"/></svg><span>Record with camera<small>Preview before recording</small></span><span aria-hidden="true">↗</span></button>
      <input type="file" data-video-file accept="video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm" aria-label="Import ASL video" hidden>
    </div>
    <div class="video-stage" data-drop-zone>
      <div class="video-stage-top"><span class="video-badge" data-video-badge>READY WHEN YOU ARE</span><span class="video-badge">ASL → English</span></div>
      <video data-video-preview playsinline muted controls aria-label="Selected video preview" hidden></video>
      <div class="video-empty" data-video-empty><div class="video-viewfinder" aria-hidden="true"><svg viewBox="0 0 100 100" fill="none"><circle cx="50" cy="30" r="14"/><path d="M25 84V69a25 25 0 0 1 50 0v15M34 82V68m32 14V68M10 27V10h17m46 0h17v17M10 73v17h17m46 0h17V73"/></svg></div><h3>A few signs. A shared meaning.</h3><p>Drop a video here, or record a complete sign or sentence.<br>Keep your face, upper body and both hands in view.</p></div>
      <div class="video-countdown" data-video-countdown aria-live="assertive" hidden><span data-countdown-value>3</span><p>Get ready to sign</p></div>
    </div>
    <div class="video-record-controls" data-record-controls hidden><span class="video-record-clock" data-record-clock></span><button type="button" class="studio-btn studio-btn-primary" data-video-action="start-record" hidden>● Start recording</button><button type="button" class="studio-btn studio-btn-primary" data-video-action="save" hidden>■ Save recording</button><button type="button" class="studio-btn studio-btn-outline" data-video-action="cancel-record">Close camera</button></div>
    <div class="video-selection" data-video-selection hidden><div><span class="studio-small-label" data-video-name></span><strong data-video-range></strong></div><button type="button" class="studio-text-button" data-video-action="trim">✂ Adjust trim</button><button type="button" class="studio-text-button" data-video-action="remove">Remove</button></div>
    <div class="video-analyze-row"><button type="button" class="studio-btn studio-btn-primary" data-video-action="analyze" disabled><span data-analyze-label>Translate video</span> <span aria-hidden="true">→</span></button><span data-mode-hint>One complete sentence · up to 30s</span></div>
    <p class="video-feedback" data-video-feedback role="status" aria-live="polite"></p>
    <div class="video-job" data-video-job hidden><div><span class="video-spinner" data-job-spinner aria-hidden="true"></span><strong data-job-stage></strong><button type="button" class="studio-text-button" data-video-action="cancel-job">Cancel</button></div><progress data-job-progress aria-label="Video processing"></progress><p data-job-detail></p></div>
    <section class="video-result" data-video-result aria-labelledby="video-result-heading" hidden><div class="video-result-heading"><span class="studio-small-label" data-result-kind>TRANSLATION</span><span class="video-result-language">English</span></div><h3 id="video-result-heading">Your signs, in words.</h3><label class="studio-sr" for="video-result-text">Review translated English</label><textarea id="video-result-text" data-result-text rows="3" maxlength="10000"></textarea><p>Review the meaning before adding it to your conversation. You can edit the text above.</p><details><summary>Processing details</summary><p data-result-details></p><p class="video-original" data-original-output></p></details><div class="video-result-actions"><button type="button" class="studio-btn studio-btn-primary" data-video-action="add-result">✓ Add to conversation</button><button type="button" class="studio-btn studio-btn-outline" data-video-action="copy-result">Copy text</button></div></section>
    <p class="video-privacy"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg><span>No microphone. Your original video and selected time range are sent to this server only when you start analysis. Temporary video files are deleted after processing.</span></p>
    <dialog class="studio-dialog video-trim-dialog" data-trim-dialog aria-labelledby="video-trim-title" aria-describedby="video-trim-help"><div class="video-trim-header"><div><p class="studio-eyebrow">TRIM VIDEO</p><h2 id="video-trim-title">Keep the complete action.</h2></div><button type="button" class="video-dialog-close" data-video-action="close-trim" aria-label="Close video trim">×</button></div><p id="video-trim-help">Leave a little room before the first sign and after the last. Select up to 30 seconds.</p><video data-trim-preview playsinline muted controls aria-label="Trim video preview"></video><div class="video-trim-timeline"><label for="video-trim-start">Start <output data-start-label></output></label><input type="range" id="video-trim-start" data-trim-start min="0" step="0.01" value="0"><label for="video-trim-end">End <output data-end-label></output></label><input type="range" id="video-trim-end" data-trim-end min="0" step="0.01"></div><div class="video-trim-times"><label>Start (seconds)<input type="number" data-start-number min="0" step="0.01"></label><span aria-hidden="true">→</span><label>End (seconds)<input type="number" data-end-number min="0" step="0.01"></label><span class="video-duration-pill" data-trim-duration></span></div><p class="video-feedback" data-trim-error role="status" aria-live="polite"></p><div class="video-trim-actions"><button type="button" class="studio-btn studio-btn-outline" data-video-action="preview-trim">▶ Preview selection</button><button type="button" class="studio-btn studio-btn-primary" data-video-action="use-trim">Use this clip</button></div></dialog>
  </div>`;
}

export function mountVideoFlow(scope, { addTranslation, notify = () => {}, captureDependencies = {} } = {}) {
  const $ = selector => scope.querySelector(selector);
  const lifetime = new AbortController();
  const on = (element, type, listener) => element.addEventListener(type, listener, { signal: lifetime.signal });
  const preview = $('[data-video-preview]');
  const trimVideo = $('[data-trim-preview]');
  const trimDialog = $('[data-trim-dialog]');
  let alive = true, selected = null, videoURL = null, modelReady = false;
  let captureBusy = false, captureState = 'idle', busy = false, jobID = null, generation = 0, mediaGeneration = 0;
  let pollTimer, serviceTimer, requestAbort, submittedAt, modelText = '', statusText = '', trimStart = 0, trimEnd = 0;
  let mode = new URLSearchParams(location.hash.split('?')[1]).get('mode') === 'vocabulary' ? 'vocabulary' : 'sentence';
  let service = null;
  const modes = [...scope.querySelectorAll('[name="signbridge-mode"]')];
  modes.find(input => input.value === mode).checked = true;
  const feedback = (text, error = false) => {
    if (!alive) return;
    $('[data-video-feedback]').textContent = text;
    $('[data-video-feedback]').classList.toggle('is-error', error);
  };
  function controls() {
    if (!alive) return;
    modes.forEach(input => { input.disabled = busy || captureBusy; });
    $('[data-video-action="analyze"]').disabled = busy || captureBusy || !modelReady || !selected ||
      !!validateTrim(selected.start, selected.end, selected.duration);
    for (const name of ['record', 'trim', 'remove']) {
      $('[data-video-action="'+name+'"]').disabled = busy || captureBusy;
    }
    $('[data-video-action="choose"]').disabled = busy || !['idle', 'preview'].includes(captureState);
    const cameraSelected = captureBusy || selected?.sourceType === 'recording';
    $('[data-video-action="record"]').classList.toggle('is-selected', !!cameraSelected);
    $('[data-video-action="choose"]').classList.toggle('is-selected', !cameraSelected);
  }
  async function jsonFetch(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Translation service could not complete this request.');
    return data;
  }
  function updateMode() {
    const word = mode === 'vocabulary';
    const available = service?.vocabulary?.available === true;
    modelReady = service?.state === 'ready' && service.example_only === false && (!word || available);
    const labels = service?.vocabulary?.labels || [];
    $('[data-word-guide]').hidden = !word || !available;
    $('[data-word-guide] summary').textContent = `Supported expressions (${labels.length})`;
    $('[data-word-list]').textContent = labels.map(label => label.text).join(' · ');
    $('[data-mode-hint]').textContent = word ? 'One vocabulary expression per clip' : 'One complete sentence · up to 30s';
    $('[data-analyze-label]').textContent = word ? 'Recognize sign' : 'Translate video';
    if (service) {
      statusText = modelReady ? (word ? 'Project vocabulary ready' : 'ASL translation ready') :
        service.state === 'loading' ? 'Loading ASL model — you can prepare your video' :
        service.error || (word ? 'Project vocabulary is unavailable on this computer.' : 'Translation service unavailable');
      $('[data-service-dot]').classList.toggle('is-ready', modelReady);
      $('[data-service-label]').textContent = statusText;
      $('[data-video-action="reconnect"]').hidden = service.state !== 'failed';
    }
    controls();
  }
  async function serviceStatus() {
    if (!alive) return;
    clearTimeout(serviceTimer);
    try {
      const data = await jsonFetch('/api/v2/status', { signal: lifetime.signal });
      if (!alive) return;
      service = data;
      updateMode();
    } catch (error) {
      if (!alive || error.name === 'AbortError') return;
      service = null; updateMode();
      $('[data-service-label]').textContent = 'Translation server offline · start the local app with npm start';
      $('[data-service-dot]').classList.remove('is-ready');
      $('[data-video-action="reconnect"]').hidden = false;
    }
    controls();
    if (alive) serviceTimer = setTimeout(serviceStatus, service?.state === 'ready' ? 15000 : 2500);
  }
  function releaseVideo() {
    ++mediaGeneration;
    preview.pause(); trimVideo.pause();
    preview.srcObject = null;
    preview.removeAttribute('src'); trimVideo.removeAttribute('src');
    preview.load(); trimVideo.load();
    if (videoURL) URL.revokeObjectURL(videoURL);
    videoURL = null; selected = null;
    preview.hidden = true; $('[data-video-empty]').hidden = false;
    $('[data-video-selection]').hidden = true;
    $('[data-video-badge]').textContent = 'READY WHEN YOU ARE';
    controls();
  }
  async function selectVideo(file, sourceType = 'upload', durationHint = null) {
    if (busy || !['idle', 'preview'].includes(captureState)) return;
    if (!file || !file.size) return feedback('Choose a video containing a complete ASL action.', true);
    if (file.size > MAX_BYTES) return feedback('Choose a video smaller than 128 MiB.', true);
    if (captureState === 'preview') capture.cancel();
    cancelJob();
    releaseVideo();
    const version = ++mediaGeneration;
    $('[data-video-result]').hidden = true;
    videoURL = URL.createObjectURL(file);
    preview.src = videoURL; preview.hidden = false; preview.classList.remove('is-camera');
    preview.controls = true; $('[data-video-empty]').hidden = true;
    feedback('Reading video…');
    try {
      await new Promise((resolve, reject) => {
        const timeout = setTimeout(() => finish(new Error('This browser cannot preview the video. Try MP4 (H.264) or WebM.')), 10000);
        function finish(error) {
          clearTimeout(timeout); preview.removeEventListener('loadedmetadata', loaded); preview.removeEventListener('error', failed);
          error ? reject(error) : resolve();
        }
        function loaded() { finish(); }
        function failed() { finish(new Error('Video preview could not be decoded. Try MP4 (H.264) or WebM.')); }
        preview.addEventListener('loadedmetadata', loaded, { once: true });
        preview.addEventListener('error', failed, { once: true });
        if (preview.readyState >= 1) finish();
      });
      if (!alive || version !== mediaGeneration) return;
      let duration = preview.duration;
      // MediaRecorder WebM may omit a duration header. Probe its end for a seekable preview.
      if (!Number.isFinite(duration)) {
        await new Promise(resolve => {
          let timer;
          const finish = () => { clearTimeout(timer); preview.removeEventListener('seeked', finish); resolve(); };
          preview.addEventListener('seeked', finish, { once: true });
          timer = setTimeout(finish, 1200);
          preview.currentTime = 1e10;
        });
        duration = Number.isFinite(preview.duration) ? preview.duration : durationHint;
        preview.currentTime = 0;
      }
      if (!alive || version !== mediaGeneration) return;
      if (!Number.isFinite(duration) || duration <= 0) throw new Error('Video duration is unavailable. Try another video.');
      selected = { file, sourceType, duration, start: 0, end: duration };
      $('[data-video-badge]').textContent = sourceType === 'recording' ? 'RECORDING SAVED' : 'VIDEO IMPORTED';
      updateSelection();
      feedback(sourceType === 'recording' ? 'Recording saved. Select the complete action below.' : 'Video ready. Check the selected action before analysis.');
      if (sourceType === 'recording' || duration > 30) openTrim();
    } catch (error) {
      if (!alive || version !== mediaGeneration) return;
      releaseVideo(); feedback(error.message, true);
    }
  }
  function updateSelection() {
    if (!selected) return;
    $('[data-video-selection]').hidden = false;
    $('[data-video-name]').textContent = selected.sourceType === 'recording' ? 'YOUR RECORDING' : selected.file.name || 'IMPORTED VIDEO';
    $('[data-video-range]').textContent = `${timeLabel(selected.start)} – ${timeLabel(selected.end)} · ${(selected.end-selected.start).toFixed(2)}s selected`;
    controls();
  }
  function openTrim() {
    if (!selected) return;
    preview.pause(); trimVideo.src = videoURL;
    trimStart = selected.start; trimEnd = selected.end;
    for (const selector of ['[data-trim-start]', '[data-trim-end]', '[data-start-number]', '[data-end-number]']) $(selector).max = selected.duration;
    updateTrim();
    if (!trimDialog.open) trimDialog.showModal();
  }
  function updateTrim(editing = null) {
    for (const [selector, value] of [['[data-trim-start]', trimStart], ['[data-trim-end]', trimEnd]]) {
      if (Number.isFinite(value)) $(selector).value = value;
    }
    for (const [selector, value] of [['[data-start-number]', trimStart], ['[data-end-number]', trimEnd]]) {
      if ($(selector) !== editing) $(selector).value = Number.isFinite(value) ? value.toFixed(2) : '';
    }
    $('[data-start-label]').textContent = timeLabel(trimStart);
    $('[data-end-label]').textContent = timeLabel(trimEnd);
    $('[data-trim-duration]').textContent = Number.isFinite(trimEnd-trimStart) ? `${Math.max(0, trimEnd-trimStart).toFixed(2)}s` : '—';
    const error = validateTrim(trimStart, trimEnd, selected.duration);
    $('[data-trim-error]').textContent = error;
    $('[data-video-action="use-trim"]').disabled = !!error;
    $('[data-video-action="preview-trim"]').disabled = !!error;
  }
  function captureChanged(state, detail) {
    if (!alive) return;
    captureState = state;
    captureBusy = state !== 'idle';
    if (state === 'preview') feedback('Camera preview is ready. Adjust your position, then choose Start recording for the 3-second countdown.');
    if (state === 'countdown') feedback('Recording starts after 3, 2, 1. Get ready to sign.');
    if (state === 'recording') feedback('Recording now. Finish signing, then choose Save recording.');
    $('[data-record-controls]').hidden = !captureBusy;
    $('[data-record-controls]').classList.toggle('is-recording', state === 'recording');
    $('[data-video-countdown]').hidden = state !== 'countdown';
    $('[data-video-action="start-record"]').hidden = state !== 'preview';
    $('[data-video-action="save"]').hidden = state !== 'recording';
    $('[data-video-action="cancel-record"]').textContent = ['requesting', 'preview'].includes(state) ? 'Close camera' : 'Cancel';
    const labels = { requesting: 'Waiting for camera permission…', preview: 'Live preview · not recording', countdown: 'Get ready…', recording: 'Recording', saving: 'Saving…' };
    $('[data-record-clock]').textContent = state === 'recording' ? `● ${timeLabel(detail.elapsed)} / 1:00` : labels[state] || '';
    if (state === 'countdown') $('[data-countdown-value]').textContent = detail.remaining;
    if (captureBusy) $('[data-video-badge]').textContent = state === 'recording' ? '● RECORDING' : state === 'preview' ? 'CAMERA PREVIEW' : 'CAMERA';
    else preview.srcObject = null;
    controls();
  }
  const capture = new CaptureSession({
    getMedia: options => navigator.mediaDevices.getUserMedia(options), Recorder: globalThis.MediaRecorder,
    preview: async stream => {
      preview.srcObject = stream; preview.hidden = false; preview.controls = false;
      preview.classList.add('is-camera'); $('[data-video-empty]').hidden = true;
      await preview.play();
    },
    changed: captureChanged,
    saved: (blob, duration) => selectVideo(new File([blob], `recording.${blob.type.includes('mp4') ? 'mp4' : 'webm'}`, { type: blob.type }), 'recording', duration),
    failed: error => {
      releaseVideo();
      const messages = { NotAllowedError: 'Camera access was not allowed. Allow it in browser settings or import a video.',
        NotFoundError: 'No camera found. Connect one or import a video.', NotReadableError: 'Camera is in use or unavailable. Close other camera apps and retry.' };
      feedback(messages[error.name] || error.message || 'Recording failed. Try importing a video.', true);
    }, ...captureDependencies,
  });
  async function record() {
    if (busy || captureBusy) return;
    if (!captureDependencies.getMedia && (!isSecureContext || !navigator.mediaDevices?.getUserMedia || !globalThis.MediaRecorder)) {
      feedback('Camera recording needs HTTPS or localhost and a browser supporting MediaRecorder. You can import a video instead.', true); return;
    }
    cancelJob(); releaseVideo(); $('[data-video-result]').hidden = true;
    feedback('Allow camera access to preview and adjust your position. Choose Start recording when you are ready; no audio is captured.');
    await capture.open();
  }
  function finishJob() {
    busy = false; $('[data-job-spinner]').hidden = true;
    $('[data-video-action="cancel-job"]').hidden = true;
    controls();
  }
  function showJob(data) {
    const labels = { queued: 'Waiting for the model', preparing: 'Preparing your selected clip', extracting: 'Reading hand, face and body motion', translating: 'Turning signs into English', recognizing: 'Recognizing the expression', completed: 'Analysis complete', cancelled: 'Analysis cancelled', failed: 'Analysis could not finish' };
    $('[data-job-stage]').textContent = labels[data.status] || 'Uploading video';
    const done = data.progress?.frames_done, total = data.progress?.frames_total;
    const bar = $('[data-job-progress]');
    bar.hidden = ['failed', 'cancelled'].includes(data.status);
    if (data.status === 'extracting' && total > 0) { bar.max = total; bar.value = done; }
    else if (data.status === 'completed') { bar.max = 1; bar.value = 1; }
    else bar.removeAttribute('value');
    $('[data-job-detail]').textContent = data.status === 'extracting' && total > 0 ? `${done} of ${total} frames · keeping the full selected action` :
      data.status === 'translating' ? 'Generating the sentence. The result will be ready for your review.' :
      data.status === 'queued' ? 'A previous clip is still processing.' : data.status === 'preparing' ? 'Applying your trim and removing audio.' : '';
  }
  async function poll(version) {
    try {
      const data = await jsonFetch(`/api/v2/translations/${jobID}`, { signal: requestAbort.signal });
      if (!alive || version !== generation) return;
      showJob(data);
      if (data.status === 'completed') {
        finishJob();
        if (data.example_only || data.result.example_only) throw new Error('The service returned a test fixture instead of a model translation.');
        const result = data.result;
        if (data.mode === 'vocabulary' && result.decision === 'unknown') {
          modelText = ''; $('[data-result-text]').value = ''; $('[data-video-result]').hidden = true;
          $('[data-video-action="add-result"]').disabled = true;
          $('[data-job-stage]').textContent = 'No vocabulary match';
          feedback('No clear match. Check the supported expressions or try recording the sign again.');
          return;
        }
        if (!result.text?.trim() || (mode === 'vocabulary' && (data.mode !== mode || result.decision !== 'recognized'))) {
          throw new Error('No valid result was returned for the selected mode.');
        }
        modelText = result.text; $('[data-result-text]').value = modelText;
        $('[data-original-output]').textContent = `Original model output: ${modelText}`;
        $('[data-result-kind]').textContent = mode === 'vocabulary' ? 'RECOGNIZED EXPRESSION' : 'TRANSLATION';
        $('[data-result-details]').textContent = `${result.model} · ${result.device} · ${result.selected_frames}/${result.frames} frames · ${result.timings.processing_seconds.toFixed(2)}s server processing (pose ${result.timings.pose_seconds.toFixed(2)}s, text ${result.timings.generation_seconds.toFixed(2)}s) · ${((performance.now()-submittedAt)/1000).toFixed(2)}s from click to result, including upload, queue and polling.`;
        $('[data-video-result]').hidden = false;
        $('[data-video-action="add-result"]').disabled = false;
        $('[data-video-action="add-result"]').textContent = '✓ Add to conversation';
        feedback(mode === 'vocabulary' ? 'Expression recognized. Review it before adding it.' : 'Translation ready. Review the sentence before adding it.');
        return;
      }
      if (data.status === 'failed' || data.status === 'cancelled') {
        finishJob(); feedback(data.error?.message || 'Translation cancelled. You can adjust the clip and try again.', data.status === 'failed'); return;
      }
      pollTimer = setTimeout(() => poll(version), 500);
    } catch (error) {
      if (!alive || version !== generation || error.name === 'AbortError') return;
      finishJob(); showJob({ status: 'failed' }); feedback(error.message, true);
    }
  }
  async function cancelJob() {
    ++generation; clearTimeout(pollTimer); requestAbort?.abort();
    const identifier = jobID; jobID = null;
    if (identifier) fetch(`/api/v2/translations/${identifier}`, { method: 'DELETE', keepalive: true }).catch(() => {});
    if (alive) { finishJob(); $('[data-video-job]').hidden = true; }
  }
  async function analyze() {
    if (!selected || !modelReady || busy || captureBusy) return;
    const invalid = validateTrim(selected.start, selected.end, selected.duration);
    if (invalid) { feedback(invalid, true); return openTrim(); }
    await cancelJob();
    const version = ++generation;
    busy = true; controls(); requestAbort = new AbortController();
    submittedAt = performance.now();
    preview.pause(); $('[data-video-result]').hidden = true;
    $('[data-video-job]').hidden = false; $('[data-job-spinner]').hidden = false;
    $('[data-video-action="cancel-job"]').hidden = false;
    showJob({ status: 'uploading' }); feedback('');
    const form = new FormData(); form.append('video', selected.file, 'clip.video');
    form.append('start_ms', (selected.start * 1000).toFixed(3)); form.append('end_ms', (selected.end * 1000).toFixed(3));
    form.append('source_type', selected.sourceType);
    form.append('mode', mode);
    try {
      const data = await jsonFetch('/api/v2/translations', { method: 'POST', body: form, signal: requestAbort.signal });
      if (!alive || version !== generation) {
        fetch(`/api/v2/translations/${data.id}`, { method: 'DELETE', keepalive: true }).catch(() => {}); return;
      }
      jobID = data.id; showJob(data); poll(version);
    } catch (error) {
      if (!alive || version !== generation || error.name === 'AbortError') return;
      finishJob(); showJob({ status: 'failed' }); feedback(error.message, true); serviceStatus();
    }
  }
  on(scope, 'click', event => {
    const button = event.target.closest('[data-video-action]');
    if (!button || button.disabled) return;
    switch (button.dataset.videoAction) {
      case 'choose':
        if (captureState === 'preview') { capture.cancel(); releaseVideo(); feedback('Choose an ASL video to import.'); }
        $('[data-video-file]').click(); break;
      case 'record': record(); break;
      case 'start-record': capture.start(); break;
      case 'save': capture.save(); break;
      case 'cancel-record': {
        const wasPreview = ['requesting', 'preview'].includes(captureState);
        capture.cancel(); releaseVideo(); feedback(wasPreview ? 'Camera closed.' : 'Recording cancelled.'); break;
      }
      case 'trim': openTrim(); break;
      case 'close-trim': trimDialog.close(); break;
      case 'preview-trim': trimVideo.currentTime = trimStart; trimVideo.play().catch(() => feedback('Preview playback was blocked. Use the video play button.')); break;
      case 'use-trim':
        cancelJob(); $('[data-video-result]').hidden = true;
        selected.start = trimStart; selected.end = trimEnd;
        preview.currentTime = trimStart; updateSelection(); trimDialog.close();
        $('[data-video-action="analyze"]').focus();
        feedback('Selection saved. The clip is ready for analysis.'); break;
      case 'remove': cancelJob(); releaseVideo(); $('[data-video-result]').hidden = true; feedback('Video removed.'); break;
      case 'analyze': analyze(); break;
      case 'cancel-job': cancelJob(); feedback('Cancellation requested. You can try another clip.'); break;
      case 'reconnect': serviceStatus(); break;
      case 'add-result': {
        const text = $('[data-result-text]').value.trim();
        if (!text) return feedback('Enter the reviewed text first.', true);
        addTranslation?.(text, { original: modelText, edited: text !== modelText });
        button.disabled = true; button.textContent = '✓ Added to conversation'; break;
      }
      case 'copy-result':
        if (!navigator.clipboard?.writeText) { feedback('Select and copy the text above.'); break; }
        navigator.clipboard.writeText($('[data-result-text]').value).then(() => notify('Translation copied.')).catch(() => feedback('Copy was blocked. Select and copy the text above.')); break;
    }
  });
  for (const input of modes) on(input, 'change', () => {
    if (!input.checked || busy || captureBusy) return;
    mode = input.value;
    cancelJob(); $('[data-video-result]').hidden = true; modelText = ''; feedback(''); updateMode();
  });
  on($('[data-video-file]'), 'change', event => { const file = event.target.files[0]; if (file) selectVideo(file); event.target.value = ''; });
  on($('[data-drop-zone]'), 'dragover', event => { event.preventDefault(); if (!busy && ['idle', 'preview'].includes(captureState)) $('[data-drop-zone]').classList.add('is-dragover'); });
  on($('[data-drop-zone]'), 'dragleave', () => $('[data-drop-zone]').classList.remove('is-dragover'));
  on($('[data-drop-zone]'), 'drop', event => { event.preventDefault(); $('[data-drop-zone]').classList.remove('is-dragover'); if (!busy && ['idle', 'preview'].includes(captureState)) selectVideo(event.dataTransfer.files[0]); });
  for (const [selector, field] of [['[data-trim-start]', 'start'], ['[data-start-number]', 'start'], ['[data-trim-end]', 'end'], ['[data-end-number]', 'end']]) {
    on($(selector), 'input', event => {
      if (field === 'start') trimStart = event.target.valueAsNumber; else trimEnd = event.target.valueAsNumber;
      updateTrim(event.target);
      if (field === 'start' && trimStart >= 0 && trimStart < selected.duration) trimVideo.currentTime = trimStart;
    });
  }
  on(trimVideo, 'timeupdate', () => { if (!trimVideo.paused && trimVideo.currentTime >= trimEnd) trimVideo.pause(); });
  on(preview, 'timeupdate', () => { if (!captureBusy && selected && !preview.paused && preview.currentTime >= selected.end) preview.pause(); });
  on(trimDialog, 'close', () => trimVideo.pause());
  on($('[data-result-text]'), 'input', () => { $('[data-video-action="add-result"]').disabled = !$('[data-result-text]').value.trim(); $('[data-video-action="add-result"]').textContent = '✓ Add to conversation'; });
  const suspend = () => {
    if (captureBusy) { capture.cancel(); releaseVideo(); feedback('Camera stopped. Start again when you are ready.'); }
  };
  on(document, 'visibilitychange', () => { if (document.hidden) suspend(); });
  on(window, 'pagehide', () => { suspend(); cancelJob(); });
  updateMode(); serviceStatus();
  return {
    suspend,
    destroy() {
      alive = false; lifetime.abort(); clearTimeout(serviceTimer); cancelJob();
      capture.cancel(); releaseVideo(); if (trimDialog.open) trimDialog.close();
    },
  };
}
