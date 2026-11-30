import { renderVideoFlow, mountVideoFlow } from './video-flow.js';
import { mountSignProduction } from './sign-production.js';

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
  return ['SignBridge — conversation', 'ASL translations are machine-generated and reviewed by the user.', '', ...messages.map(message => `[${new Date(message.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}] ${message.kind === 'translation' ? 'REVIEWED ASL TRANSLATION' : 'TYPED MESSAGE'}\n${message.text}\n`)].join('\n');
}

export function renderStudio() {
  return `<section class="studio-page" aria-labelledby="studio-heading">
    <div class="studio-topline"><a href="#/" class="studio-back">← Back to home</a><span class="studio-prototype"><span></span> ASL VIDEO TRANSLATION</span></div>
    <div class="studio-intro"><div><p class="studio-eyebrow">THE COMMUNICATION STUDIO</p><h1 id="studio-heading">A little closer to<br><em>understanding.</em></h1></div><p>Bring a short ASL video, or record your own.<br>Translate, review, and keep the conversation going.</p></div>
    <div class="studio-workspace">
      <section class="studio-input" aria-label="Conversation input">
        <div class="studio-tabs" role="tablist" aria-label="Communication direction">
          <button type="button" class="studio-tab is-active" role="tab" id="studio-sign-tab" aria-selected="true" aria-controls="studio-sign-panel" data-direction="sign">${icon('camera')} Sign <span aria-hidden="true">→</span> Text</button>
          <button type="button" class="studio-tab" role="tab" id="studio-text-tab" aria-selected="false" aria-controls="studio-text-panel" tabindex="-1" data-direction="text">${icon('text')} Text <span aria-hidden="true">→</span> Video</button>
        </div>
        <div id="studio-sign-panel" role="tabpanel" aria-labelledby="studio-sign-tab">
          ${renderVideoFlow()}
        </div>
        <div id="studio-text-panel" role="tabpanel" aria-labelledby="studio-text-tab" hidden>
          <form class="studio-compose" data-compose>
            <label for="studio-message">English phrase</label>
            <textarea id="studio-message" name="message" maxlength="500" rows="3" placeholder="Try “Hello” or “Thank you”." aria-describedby="studio-message-count studio-input-help"></textarea>
            <div class="studio-compose-meta"><span id="studio-input-help">Ctrl / ⌘ + Enter to add to conversation</span><span id="studio-message-count" data-count>0 / 500</span></div>
            <div class="studio-generation-actions">
              <button type="button" class="studio-btn studio-btn-primary" data-avatar-generate aria-describedby="studio-avatar-help" disabled>${icon('play')} Generate video</button>
              <button type="submit" class="studio-btn studio-btn-outline studio-send" disabled>${icon('arrow')} Add to conversation</button>
            </div>
            <section class="studio-generation" aria-label="ASL avatar video">
              <video data-avatar-player controls muted playsinline preload="metadata" aria-label="Generated ASL video" hidden></video>
              <div class="studio-generation-info">
                <p data-avatar-status role="status">Connecting to the local renderer…</p>
                <a class="studio-text-button" data-avatar-download download="signbridge-asl.mp4" hidden>Download MP4</a>
              </div>
              <p id="studio-avatar-help">Review the signing before sharing.</p>
            </section>
            <div class="studio-phrases" aria-label="Suggested messages"><button type="button" data-phrase="Hello!">Say hello</button><button type="button" data-phrase="Please repeat.">Ask to repeat</button><button type="button" data-phrase="Thank you!">Say thank you</button></div>
          </form>
        </div>
      </section>
      <section class="studio-conversation" aria-labelledby="studio-conversation-heading"><header><div><p class="studio-eyebrow">SHARED SPACE</p><h2 id="studio-conversation-heading">Your conversation <span class="studio-count"><b data-message-total>0</b><span class="studio-sr"> messages</span></span></h2></div><span class="studio-session-dot" role="img" title="Only kept for this visit" aria-label="Only kept for this visit"></span></header>
        <div class="studio-conversation-body"><div class="studio-transcript-empty" data-transcript-empty><div class="studio-conversation-symbol" aria-hidden="true"><span>“</span><span>”</span></div><h3>Every conversation<br>starts somewhere.</h3><p>Translate a video or type a reply.<br>Your exchange will appear here.</p></div><ol class="studio-message-list" data-transcript aria-label="Conversation messages"></ol></div>
        <footer class="studio-transcript-footer"><p>${icon('lock')} Kept in this tab only. Export before you leave.</p><div><button type="button" class="studio-tool" data-action="copy" disabled>${icon('copy')} Copy</button><button type="button" class="studio-tool" data-action="export" disabled>${icon('download')} Export .txt</button><button type="button" class="studio-tool studio-clear" data-action="clear" disabled>${icon('trash')} Clear</button></div></footer>
      </section>
    </div>
    <div class="studio-below"><div>${icon('spark')}<p><strong>Before you share.</strong> Check the words, especially time and negation, before adding them to the conversation.</p></div><a href="#/project">Explore the project ${icon('arrow')}</a></div>
    <p class="studio-global-status" data-studio-status role="status" aria-live="polite"></p>
    <dialog class="studio-dialog studio-generation-error" data-avatar-error aria-labelledby="studio-avatar-error-title" aria-describedby="studio-avatar-error-detail">
      <form method="dialog">
        <h2 id="studio-avatar-error-title">Could not generate ASL video</h2>
        <p id="studio-avatar-error-detail" data-avatar-error-detail></p>
        <button type="submit" class="studio-btn studio-btn-primary" autofocus>Back to text</button>
      </form>
    </dialog>
    <dialog class="studio-dialog" data-clear-dialog aria-labelledby="studio-dialog-title" aria-describedby="studio-dialog-description"><form method="dialog"><span class="studio-dialog-icon">${icon('trash')}</span><h2 id="studio-dialog-title">Start a new conversation?</h2><p id="studio-dialog-description">This removes the messages in this tab. Export a copy first if you would like to keep them.</p><div><button class="studio-btn studio-btn-outline" value="cancel" autofocus>Keep conversation</button><button class="studio-btn studio-btn-primary" value="clear">Clear conversation</button></div></form></dialog>
  </section>`;
}

export function mountStudio(root, { notify = () => {}, captureDependencies } = {}) {
  const scope = root.querySelector('.studio-page');
  if (!scope) return () => {};
  const $ = selector => scope.querySelector(selector);
  const abort = new AbortController();
  const on = (element, event, listener) => element.addEventListener(event, listener, { signal: abort.signal });
  let messages = [];
  let nextId = 1;
  let alive = true;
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
    $('[data-transcript]').innerHTML = messages.map((message, index) => `<li class="studio-message ${message.kind === 'translation' ? 'studio-message-translation' : 'studio-message-typed'}" data-message-id="${message.id}"><div class="studio-message-meta"><span>${message.kind === 'translation' ? 'REVIEWED ASL TRANSLATION' : 'TYPED MESSAGE'}</span><time datetime="${new Date(message.time).toISOString()}">${new Date(message.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time></div><p>${escapeHTML(message.text)}</p><div class="studio-message-actions">${'speechSynthesis' in window ? `<button type="button" data-action="speak" data-id="${message.id}" aria-label="Read message ${index + 1} of ${messages.length} aloud" title="Uses your browser’s speech voice">${icon('volume')} Read aloud</button>` : ''}<button type="button" data-action="remove" data-id="${message.id}" aria-label="Remove message ${index + 1} of ${messages.length}">${icon('close')} Remove</button></div></li>`).join('');
    for (const action of ['copy', 'export', 'clear']) $(`[data-action="${action}"]`).disabled = !messages.length;
    const body = $('.studio-conversation-body');
    body.scrollTop = body.scrollHeight;
  }

  function addMessage(text, kind, metadata = {}) {
    const normalized = kind === 'translation' ? String(text).trim().slice(0, 10000) : normalizeMessage(text);
    if (!normalized) return;
    messages.push({ id: nextId++, text: normalized, kind, time: Date.now(), ...metadata });
    renderMessages();
    tell(kind === 'translation' ? 'Reviewed ASL translation added.' : 'Message added.');
  }

  const videoFlow = mountVideoFlow(scope, {
    notify, captureDependencies, addTranslation: (text, metadata) => addMessage(text, 'translation', metadata),
  });
  const updateGenerationControls = mountSignProduction(scope, textarea, abort.signal);

  function switchDirection(direction, focus = false) {
    if (direction === 'text') videoFlow.suspend();
    if (direction === 'sign') $('[data-avatar-player]').pause();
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
    updateGenerationControls();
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
      tell('Conversation copied. Translation and typed-message labels are included.');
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
        else $('[data-video-action="choose"]').focus();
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
      else $('[data-video-action="choose"]').focus();
      tell('Conversation cleared.');
    }
  });
  return () => {
    alive = false;
    abort.abort();
    videoFlow.destroy();
    window.speechSynthesis?.cancel();
    if (dialog.open) dialog.close();
    messages = [];
  };
}
