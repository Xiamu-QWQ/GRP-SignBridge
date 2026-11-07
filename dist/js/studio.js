/**
 * Communication Studio: an intentionally client-only interaction prototype.
 * No frames are recorded, uploaded or interpreted. No translation service exists.
 * A future adapter should provide reviewed results to a user confirmation step.
 */
const ICONS = {
  arrow: '<path d="M5 12h14m-5-5 5 5-5 5"/>',
  camera: '<path d="M14 7h2l3-3v16l-3-3h-2"/><rect x="3" y="5" width="11" height="14" rx="3"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/>',
  download: '<path d="M12 3v12m-4-4 4 4 4-4M4 16v5h16v-5"/>',
  trash: '<path d="M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7"/>',
  volume: '<path d="m3 9 4 0 5-5v16l-5-5H3zM16 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14"/>',
  lock: '<rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v2"/>',
  spark: '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5z"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  text: '<path d="M4 5h16M12 5v15M8 20h8"/>',
  play: '<path d="m9 5 11 7-11 7z"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
};
const icon = (name, cls = '') => `<svg class="studio-icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;

export function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character]));
}

export function normalizeMessage(value) {
  return String(value).trim().slice(0, 500);
}

export function formatTranscript(messages) {
  return ['SignBridge — interaction prototype', 'Sample messages are scripted examples, not recognition results.', '', ...messages.map(message => `[${new Date(message.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}] ${message.kind === 'sample' ? 'SCRIPTED SAMPLE' : 'TYPED MESSAGE'}\n${message.text}\n`)].join('\n');
}

export function renderStudio() {
  return `<section class="studio-page" aria-labelledby="studio-heading">
    <div class="studio-topline"><a href="#/" class="studio-back">← Back to home</a><span class="studio-prototype"><span></span> INTERACTIVE PROTOTYPE</span></div>
    <div class="studio-intro"><div><p class="studio-eyebrow">THE COMMUNICATION STUDIO</p><h1 id="studio-heading">A little closer to<br><em>understanding.</em></h1></div><p>Explore how a conversation could flow. <br>Real recognition and sign videos are coming in a later stage.</p></div>
    <div class="studio-workspace">
      <section class="studio-input" aria-label="Conversation input">
        <div class="studio-tabs" role="tablist" aria-label="Communication direction">
          <button type="button" class="studio-tab is-active" role="tab" id="studio-sign-tab" aria-selected="true" aria-controls="studio-sign-panel" data-direction="sign">${icon('camera')} Sign <span aria-hidden="true">→</span> Text</button>
          <button type="button" class="studio-tab" role="tab" id="studio-text-tab" aria-selected="false" aria-controls="studio-text-panel" tabindex="-1" data-direction="text">${icon('text')} Text <span aria-hidden="true">→</span> Sign</button>
        </div>
        <div id="studio-sign-panel" role="tabpanel" aria-labelledby="studio-sign-tab">
          <div class="studio-camera-stage">
            <div class="studio-stage-badges"><span class="studio-status" data-camera-badge><span></span> Camera off</span><span class="studio-asl-badge">ASL · planned</span></div>
            <video data-camera-video autoplay playsinline muted aria-label="Your local camera preview" hidden></video>
            <div class="studio-camera-empty" data-camera-empty>
              <div class="studio-viewfinder" aria-hidden="true"><i></i><i></i><i></i><i></i><svg width="110" height="126" viewBox="0 0 110 126" fill="none"><circle cx="55" cy="35" r="18" fill="#b9c9bb"/><path d="M20 116V94c0-20 16-36 35-36s35 16 35 36v22" fill="#b9c9bb"/><path d="M37 110V94m36 16V94" stroke="#f0f4eb" stroke-width="3" stroke-linecap="round"/><circle cx="84" cy="41" r="13" fill="#dce8c9"/><path d="m79 41 3 3 6-6" stroke="#52784c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
              <h3>Your space to sign</h3><p>Position yourself in a well-lit space,<br>with your face and hands in view.</p>
            </div>
            <div class="studio-camera-live-caption" data-live-caption hidden>Local preview only · recognition is not connected</div>
          </div>
          <div class="studio-camera-controls"><button type="button" class="studio-btn studio-btn-primary" data-action="camera">${icon('camera')} Enable camera preview</button><button type="button" class="studio-btn studio-btn-outline" data-action="camera-stop" hidden>${icon('stop')} Stop camera</button><span class="studio-camera-note">Preview only</span></div>
          <p class="studio-private-note">${icon('lock')} By enabling your camera, you allow a live preview on this device. Nothing is recorded or uploaded.</p>
          <p class="studio-camera-feedback" data-camera-feedback role="status" aria-live="polite"></p>
          <div class="studio-sample-box"><div><strong>See the conversation flow</strong><p>No camera needed. Try a clearly labelled example.</p></div><button type="button" class="studio-sample-button" data-action="sample">Try a sample ${icon('arrow')}</button></div>
          <div class="studio-pending" data-pending hidden><span class="studio-small-label">SCRIPTED EXAMPLE · NOT A RECOGNITION RESULT</span><p data-pending-text>Hello! It’s good to meet you.</p><div><button type="button" class="studio-btn studio-btn-primary" data-action="confirm-sample">${icon('check')} Add sample to conversation</button><button type="button" class="studio-text-button" data-action="cancel-sample">Cancel</button></div></div>
        </div>
        <div id="studio-text-panel" role="tabpanel" aria-labelledby="studio-text-tab" hidden>
          <form class="studio-compose" data-compose><label for="studio-message">What would you like to say?</label><p>Write a message to explore the other side of the conversation.</p><textarea id="studio-message" name="message" maxlength="500" rows="5" placeholder="Hello! It’s good to meet you." aria-describedby="studio-message-count studio-input-help"></textarea><div class="studio-compose-meta"><span id="studio-input-help">Ctrl / ⌘ + Enter to add</span><span id="studio-message-count" data-count>0 / 500</span></div><div class="studio-phrases" aria-label="Suggested messages"><button type="button" data-phrase="Hello! It’s good to meet you.">Say hello</button><button type="button" data-phrase="Could you say that again, please?">Ask to repeat</button><button type="button" data-phrase="Thank you for your help!">Say thank you</button></div><button type="submit" class="studio-btn studio-btn-primary studio-send" disabled>${icon('arrow')} Add to conversation</button></form>
          <div class="studio-output-placeholder"><div class="studio-output-icon">${icon('play')}</div><div><span class="studio-small-label">SIGN OUTPUT</span><h3>Sign video not connected</h3><p>This space is reserved for reviewed ASL clips. Adding a message currently updates the transcript only.</p></div></div>
        </div>
      </section>
      <section class="studio-conversation" aria-labelledby="studio-conversation-heading"><header><div><p class="studio-eyebrow">SHARED SPACE</p><h2 id="studio-conversation-heading">Your conversation <span class="studio-count"><b data-message-total>0</b><span class="studio-sr"> messages</span></span></h2></div><span class="studio-session-dot" role="img" title="Only kept for this visit" aria-label="Only kept for this visit"></span></header>
        <div class="studio-conversation-body"><div class="studio-transcript-empty" data-transcript-empty><div class="studio-conversation-symbol" aria-hidden="true"><span>“</span><span>”</span></div><h3>Every conversation<br>starts somewhere.</h3><p>Add a message or try a sample.<br>Your exchange will appear here.</p></div><ol class="studio-message-list" data-transcript aria-label="Conversation messages"></ol></div>
        <footer class="studio-transcript-footer"><p>${icon('lock')} Kept in this tab only. Export before you leave.</p><div><button type="button" class="studio-tool" data-action="copy" disabled>${icon('copy')} Copy</button><button type="button" class="studio-tool" data-action="export" disabled>${icon('download')} Export .txt</button><button type="button" class="studio-tool studio-clear" data-action="clear" disabled>${icon('trash')} Clear</button></div></footer>
      </section>
    </div>
    <div class="studio-below"><div>${icon('spark')}<p><strong>A framework for what comes next.</strong> The camera, conversation and sign-output spaces are ready for future model and media integration.</p></div><a href="#/project">Explore the project ${icon('arrow')}</a></div>
    <p class="studio-global-status" data-studio-status role="status" aria-live="polite"></p>
    <dialog class="studio-dialog" data-clear-dialog aria-labelledby="studio-dialog-title" aria-describedby="studio-dialog-description"><form method="dialog"><span class="studio-dialog-icon">${icon('trash')}</span><h2 id="studio-dialog-title">Start a new conversation?</h2><p id="studio-dialog-description">This removes the messages in this tab. Export a copy first if you would like to keep them.</p><div><button class="studio-btn studio-btn-outline" value="cancel" autofocus>Keep conversation</button><button class="studio-btn studio-btn-primary" value="clear">Clear conversation</button></div></form></dialog>
  </section>`;
}

export function mountStudio(root, { notify = () => {} } = {}) {
  const scope = root.querySelector('.studio-page');
  if (!scope) return () => {};
  const $ = selector => scope.querySelector(selector);
  const abort = new AbortController();
  const on = (element, event, listener) => element.addEventListener(event, listener, { signal: abort.signal });
  let messages = [];
  let nextId = 1;
  let stream = null;
  let cameraRequest = 0;
  let alive = true;
  let isRequesting = false;
  const sample = 'Hello! It’s good to meet you.';
  const textarea = $('#studio-message');
  const dialog = $('[data-clear-dialog]');
  const tell = message => {
    if (!alive) return;
    $('[data-studio-status]').textContent = message;
    notify(message);
  };

  function renderMessages() {
    $('[data-message-total]').textContent = messages.length;
    $('[data-transcript-empty]').hidden = messages.length > 0;
    $('[data-transcript]').innerHTML = messages.map((message, index) => `<li class="studio-message ${message.kind === 'sample' ? 'studio-message-sample' : 'studio-message-typed'}" data-message-id="${message.id}"><div class="studio-message-meta"><span>${message.kind === 'sample' ? 'SCRIPTED SAMPLE' : 'TYPED MESSAGE'}</span><time datetime="${new Date(message.time).toISOString()}">${new Date(message.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time></div><p>${escapeHTML(message.text)}</p><div class="studio-message-actions">${'speechSynthesis' in window ? `<button type="button" data-action="speak" data-id="${message.id}" aria-label="Read message ${index + 1} of ${messages.length} aloud" title="Uses your browser’s speech voice">${icon('volume')} Read aloud</button>` : ''}<button type="button" data-action="remove" data-id="${message.id}" aria-label="Remove message ${index + 1} of ${messages.length}">${icon('close')} Remove</button></div></li>`).join('');
    for (const action of ['copy', 'export', 'clear']) $(`[data-action="${action}"]`).disabled = !messages.length;
    const body = $('.studio-conversation-body');
    body.scrollTop = body.scrollHeight;
  }

  function addMessage(text, kind) {
    const normalized = normalizeMessage(text);
    if (!normalized) return;
    messages.push({ id: nextId++, text: normalized, kind, time: Date.now() });
    renderMessages();
    tell(kind === 'sample' ? 'Scripted sample added. This is not a recognition result.' : 'Message added. Sign video is not connected yet.');
  }

  function setCameraUI(isLive, feedback = '') {
    const video = $('[data-camera-video]');
    video.hidden = !isLive;
    $('[data-camera-empty]').hidden = isLive;
    $('[data-live-caption]').hidden = !isLive;
    $('[data-action="camera"]').hidden = isLive;
    $('[data-action="camera-stop"]').hidden = !isLive && !isRequesting;
    const badge = $('[data-camera-badge]');
    badge.innerHTML = `<span></span> ${isLive ? 'Preview on' : isRequesting ? 'Waiting for permission' : 'Camera off'}`;
    badge.classList.toggle('is-live', isLive);
    $('[data-camera-feedback]').textContent = feedback;
  }

  function stopCamera(feedback = '') {
    cameraRequest++;
    isRequesting = false;
    if (stream) stream.getTracks().forEach(track => track.stop());
    stream = null;
    $('[data-camera-video]').srcObject = null;
    const button = $('[data-action="camera"]');
    button.disabled = false;
    button.innerHTML = `${icon('camera')} Enable camera preview`;
    setCameraUI(false, feedback);
  }

  async function startCamera() {
    if (isRequesting || stream) return;
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
      setCameraUI(false, 'Camera preview needs HTTPS (or localhost) and a browser with camera support. You can still try a sample.');
      return;
    }
    isRequesting = true;
    const request = ++cameraRequest;
    const button = $('[data-action="camera"]');
    button.disabled = true;
    button.textContent = 'Waiting for camera permission…';
    setCameraUI(false, 'Allow camera access in your browser to show a local preview.');
    try {
      const result = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
      if (!alive || request !== cameraRequest) {
        result.getTracks().forEach(track => track.stop());
        return;
      }
      stream = result;
      isRequesting = false;
      const video = $('[data-camera-video]');
      video.srcObject = stream;
      await video.play();
      if (!alive || request !== cameraRequest) return;
      setCameraUI(true, 'Camera preview is active. No recognition or recording is running.');
      stream.getVideoTracks().forEach(track => on(track, 'ended', () => stopCamera('Camera access ended. Enable it again to retry.')));
    } catch (error) {
      if (!alive || request !== cameraRequest) return;
      const explanations = {
        NotAllowedError: 'Camera permission was not granted. Allow it in browser settings, then try again. You can also use a sample.',
        NotFoundError: 'No camera was found. Connect a camera and try again, or explore with a sample.',
        NotReadableError: 'The camera could not start. It may be in use by another app. Close that app and try again.',
        OverconstrainedError: 'This camera does not support the requested preview. Try another camera or use a sample.',
      };
      stopCamera(explanations[error.name] || 'Camera preview could not start. Please try again or use a sample.');
    }
  }

  function switchDirection(direction, focus = false) {
    if (direction === 'text') stopCamera();
    scope.querySelectorAll('[data-direction]').forEach(tab => {
      const active = tab.dataset.direction === direction;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      tab.classList.toggle('is-active', active);
      if (active && focus) tab.focus();
    });
    $('#studio-sign-panel').hidden = direction !== 'sign';
    $('#studio-text-panel').hidden = direction !== 'text';
  }

  function updateCount() {
    $('[data-count]').textContent = `${textarea.value.length} / 500`;
    $('.studio-send').disabled = !normalizeMessage(textarea.value);
  }

  async function copyTranscript() {
    try {
      const text = formatTranscript(messages);
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text);
      else {
        const previous = document.activeElement;
        const temporary = document.createElement('textarea');
        temporary.value = text;
        temporary.setAttribute('readonly', '');
        temporary.className = 'studio-copy-fallback';
        scope.append(temporary);
        temporary.select();
        const copied = document.execCommand('copy');
        temporary.remove();
        previous?.focus();
        if (!copied) throw new Error('Copy unavailable');
      }
      tell('Conversation copied. Sample labels are included.');
    } catch {
      tell('The browser blocked copying. Use Export .txt to save the conversation.');
    }
  }

  function exportTranscript() {
    const blob = new Blob([formatTranscript(messages)], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `signbridge-conversation-${new Date().toISOString().slice(0, 10)}.txt`;
    scope.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    tell('Conversation exported as a text file.');
  }

  on(scope, 'click', event => {
    const direction = event.target.closest('[data-direction]');
    if (direction) return switchDirection(direction.dataset.direction);
    const phrase = event.target.closest('[data-phrase]');
    if (phrase) {
      textarea.value = phrase.dataset.phrase;
      updateCount();
      textarea.focus();
      return;
    }
    const button = event.target.closest('[data-action]');
    if (!button || button.disabled) return;
    switch (button.dataset.action) {
      case 'camera': startCamera(); break;
      case 'camera-stop': stopCamera('Camera stopped. No recording was made.'); break;
      case 'sample':
        $('[data-pending]').hidden = false;
        $('[data-action="confirm-sample"]').focus();
        break;
      case 'confirm-sample':
        addMessage(sample, 'sample');
        $('[data-pending]').hidden = true;
        $('[data-action="sample"]').focus();
        break;
      case 'cancel-sample':
        $('[data-pending]').hidden = true;
        $('[data-action="sample"]').focus();
        break;
      case 'copy': copyTranscript(); break;
      case 'export': exportTranscript(); break;
      case 'clear':
        dialog.returnValue = 'cancel';
        if (typeof dialog.showModal === 'function') dialog.showModal();
        else if (window.confirm('Clear this conversation? Export first if you want to keep it.')) {
          messages = [];
          renderMessages();
          tell('Conversation cleared.');
        }
        break;
      case 'remove': {
        const index = messages.findIndex(message => message.id === Number(button.dataset.id));
        if (index >= 0) messages.splice(index, 1);
        window.speechSynthesis?.cancel();
        renderMessages();
        if ($('#studio-text-tab').getAttribute('aria-selected') === 'true') textarea.focus();
        else $('[data-action="sample"]').focus();
        tell('Message removed.');
        break;
      }
      case 'speak': {
        const message = messages.find(item => item.id === Number(button.dataset.id));
        if (!message || !window.speechSynthesis) break;
        window.speechSynthesis.cancel();
        const speech = new SpeechSynthesisUtterance(message.text);
        speech.lang = 'en-US';
        speech.onerror = () => tell('Speech playback is unavailable in this browser.');
        window.speechSynthesis.speak(speech);
        tell('Reading with your browser’s speech voice. Voice processing depends on your browser.');
        break;
      }
    }
  });
  on($('.studio-tabs'), 'keydown', event => {
    if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
      event.preventDefault();
      const direction = event.key === 'Home' ? 'sign' : event.key === 'End' ? 'text' : event.target.dataset.direction === 'sign' ? 'text' : 'sign';
      switchDirection(direction, true);
    }
  });
  on(textarea, 'input', updateCount);
  on(textarea, 'keydown', event => {
    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      $('[data-compose]').requestSubmit();
    }
  });
  on($('[data-compose]'), 'submit', event => {
    event.preventDefault();
    if (!normalizeMessage(textarea.value)) return;
    addMessage(textarea.value, 'typed');
    textarea.value = '';
    updateCount();
    textarea.focus();
  });
  on(dialog, 'close', () => {
    if (dialog.returnValue === 'clear') {
      messages = [];
      window.speechSynthesis?.cancel();
      renderMessages();
      if ($('#studio-text-tab').getAttribute('aria-selected') === 'true') textarea.focus();
      else $('[data-action="sample"]').focus();
      tell('Conversation cleared.');
    }
  });
  on(document, 'visibilitychange', () => {
    if (document.hidden && (stream || isRequesting)) stopCamera('Camera paused because this tab is no longer visible. Enable it again when you are ready.');
  });
  on(window, 'pagehide', () => stopCamera());
  return () => {
    alive = false;
    abort.abort();
    stopCamera();
    window.speechSynthesis?.cancel();
    if (dialog.open) dialog.close();
    messages = [];
  };
}
