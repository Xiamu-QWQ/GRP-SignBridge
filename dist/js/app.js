const main = document.querySelector('#main');
const nav = document.querySelector('#site-nav');
const menu = document.querySelector('.menu-toggle');
const dialog = document.querySelector('#site-dialog');
const arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
const hand = '<svg viewBox="0 0 90 100" aria-hidden="true"><path d="M32 84c-8-7-13-17-15-26l-5-16c-2-7 7-10 10-4l8 15V20c0-7 10-7 10 0v24V12c0-7 10-7 10 0v32V19c0-7 10-7 10 0v28V29c0-7 10-7 10 0v32c0 10-4 18-13 25"/><path d="M30 53c7-5 15-3 21 4M31 85h26M36 91h19"/></svg>';
const info = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8"/><path d="M10 9v5M10 5v1"/></svg>';
let cleanup = () => {};
let routeNumber = 0;
let toastTimer;
let hasRendered = false;
export function notify(message) {
  const toast = document.querySelector('#toast');
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add('visible');
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 4000);
}

function home() {
  return `<div class="container">
    <section class="hero" aria-labelledby="home-title">
      <div class="hero-copy">
        <p class="eyebrow">Human connection. Thoughtfully reimagined.</p>
        <h1 id="home-title">Every voice.<br>Every gesture.<br><em>Closer together.</em></h1>
        <p class="hero-description">A conversation should belong to everyone. We’re building a bridge between sign language and words, one meaningful connection at a time.</p>
        <div class="hero-actions"><a class="button button-primary" href="#/studio">Explore the studio ${arrow}</a><a class="button button-secondary" href="#/project">Discover our project</a></div>
        <div class="hero-footnote"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1l5 2v4c0 3-2 5-5 7-3-2-5-4-5-7V3z"/><path d="M5.5 7.5L7 9l3.5-3.5"/></svg>Interface prototype · Built with accessibility in mind</div>
      </div>
      <div class="hero-visual">
        <img class="hero-photo" src="./assets/conversation.jpg" width="1122" height="1402" alt="Concept image of two students connecting through an attentive conversation" fetchpriority="high">
        <div class="hero-image-label"><i></i> EVERY CONVERSATION MATTERS</div>
        <div class="hero-caption"><div><span>Less distance. More understanding.</span><p>Connection starts<br>with being understood.</p></div><a class="circle-arrow" href="#/project" aria-label="Discover the SignBridge project">↗</a></div>
        <small class="image-credit">AI-generated concept image</small>
      </div>
    </section>
    <div class="scope-strip" aria-label="Project scope, not performance claims"><div class="scope-item"><strong>ASL</strong><span>Our chosen<br>sign language</span></div><div class="scope-item"><strong>80</strong><span>Words in our<br>target vocabulary</span></div><div class="scope-item"><strong>02</strong><span>Directions.<br>One conversation.</span></div><div class="scope-item"><strong>06</strong><span>Students building<br>a shared vision</span></div></div>
    <section aria-labelledby="directions-title"><div class="section-top"><div><p class="eyebrow">Two ways. A shared understanding.</p><h2 class="section-heading" id="directions-title">Meet in the middle.</h2></div><p>Designed around a simple idea: both sides of a conversation deserve to be heard.</p></div>
      <div class="direction-grid">
        <article class="direction-card"><div class="direction-art" aria-hidden="true"><div class="art-screen">${hand}</div><span class="art-arrow">→</span><div class="art-bubble"><small>Conversation concept</small>Hello there.</div></div><div class="direction-copy"><small>01 / Sign → Text</small><h3>Your hands. Your words.</h3><p>A space to sign, review a result, and share it in the conversation. A clear path from gesture to understanding.</p><a class="text-link" href="#/studio">Explore sign input <span aria-hidden="true">↗</span></a></div></article>
        <article class="direction-card"><div class="direction-art" aria-hidden="true"><div class="art-bubble"><small>Conversation concept</small>Nice to meet you.</div><span class="art-arrow">→</span><div class="art-screen">${hand}</div></div><div class="direction-copy"><small>02 / Text → Sign</small><h3>Your words. A new way.</h3><p>Write a message and follow the flow toward visual sign output, with room to pause, replay, and respond.</p><a class="text-link" href="#/studio?direction=text">Explore text input <span aria-hidden="true">↗</span></a></div></article>
      </div>
      <p class="prototype-band">${info}This release explores the interface. Sign recognition and verified ASL playback will be connected in a later stage.</p>
    </section>
    <section class="mission-section" aria-label="Our design philosophy"><p class="eyebrow">People first. Always.</p><div><blockquote>Good technology should make a conversation feel more human.</blockquote><p>SignBridge is a student research project exploring everyday communication between Deaf, hard-of-hearing and hearing people. Our focus is a thoughtful, limited-vocabulary experience shaped by testing and feedback.</p><div class="principle-row"><span>Clear, readable interfaces</span><span>Visible system states</span><span>Control stays with you</span></div></div></section>
    <section class="process-section" aria-labelledby="process-title"><div class="process-top"><div><p class="eyebrow">Built around the conversation</p><h2 id="process-title">A little less friction.<br>A little more connection.</h2></div><p>From the first input to the next reply, every step has a clear place in the flow.</p></div><div class="process-steps"><div class="process-step"><span>01 / EXPRESS</span><h3>Choose your way.</h3><p>Switch naturally between sign input and text input in a shared workspace.</p></div><div class="process-step"><span>02 / CONFIRM</span><h3>Keep your meaning.</h3><p>Review a message before adding it. Retry or edit when something isn’t right.</p></div><div class="process-step"><span>03 / CONNECT</span><h3>Keep it flowing.</h3><p>Follow both sides of the conversation, revisit messages, and take a transcript with you.</p></div></div><a class="text-link" href="#/studio">Try the interface <span aria-hidden="true">↗</span></a></section>
    <section class="home-journal" aria-labelledby="journey-title"><div><p class="eyebrow">A project in the making</p><h2 class="section-heading" id="journey-title">Small steps.<br>Purposeful progress.</h2><p>From a shared idea to a tested prototype. Follow the milestones guiding our work, and see what comes next.</p><a class="text-link" href="#/progress">Follow our journey <span aria-hidden="true">↗</span></a></div><div class="journal-list"><a class="journal-row" href="#/progress"><span>01</span><div><strong>Lay the foundations</strong><small>In progress · Scope, team & website</small></div><i aria-hidden="true">↗</i></a><a class="journal-row" href="#/progress"><span>02</span><div><strong>Explore the possibilities</strong><small>Planned · Data & technical validation</small></div><i aria-hidden="true">↗</i></a><a class="journal-row" href="#/progress"><span>03</span><div><strong>Bring both sides together</strong><small>Planned · Two-way prototype</small></div><i aria-hidden="true">↗</i></a></div></section>
    <section class="cta-section"><div><h2>Take a seat.<br>Start a conversation.</h2><p>Explore the experience we’re building, one interaction at a time.</p></div><a class="button button-primary" href="#/studio">Enter the studio ${arrow}</a></section>
  </div>`;
}

async function renderRoute() {
  const thisRoute = ++routeNumber;
  cleanup();
  cleanup = () => {};
  closeMenu();
  const [path = '/', query = ''] = (location.hash.slice(1) || '/').split('?');
  nav.querySelectorAll('[data-route]').forEach(link => {
    if (link.dataset.route === path) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  const titles = {'/':'Every conversation matters','/project':'The project','/progress':'Our journey','/team':'The team','/studio':'Communication studio'};
  document.title = `${titles[path] || 'Page not found'} — SignBridge`;
  main.setAttribute('aria-busy','true');
  try {
    let markup;
    let mount;
    if (path === '/') markup = home();
    else if (path === '/studio') {
      const module = await import('./studio.js');
      markup = module.renderStudio();
      mount = module.mountStudio;
    } else if (['/project','/progress','/team'].includes(path)) {
      const module = await import('./pages.js');
      markup = ({'/project':module.renderProject,'/progress':module.renderProgress,'/team':module.renderTeam})[path]();
      mount = module.mountPages;
    } else markup = `<div class="route-error"><p class="eyebrow">A small detour</p><h1>This page isn’t here.</h1><p>Let’s get you back to the conversation.</p><a class="button button-primary" href="#/">Back to home ${arrow}</a></div>`;
    if(thisRoute !== routeNumber) return;
    main.innerHTML = markup;
    cleanup = mount?.(main,{notify}) || (()=>{});
    if (path === '/studio' && new URLSearchParams(query).get('direction') === 'text') {
      const textTab = [...main.querySelectorAll('[role="tab"]')].find(el => /text.*sign/i.test(el.textContent));
      textTab?.click();
    }
    window.scrollTo({top:0,behavior:'instant'});
    if (hasRendered) main.focus({preventScroll:true});
    hasRendered = true;
  } catch(error) {
    if (thisRoute !== routeNumber) return;
    console.error('Page load failed',error);
    main.innerHTML = '<div class="route-error"><h1>Let’s try that again.</h1><p>This page could not load. Please check your connection and refresh.</p><button class="button button-primary" id="retry-page">Retry page</button></div>';
    main.querySelector('#retry-page').addEventListener('click',renderRoute);
  } finally { if (thisRoute === routeNumber) main.removeAttribute('aria-busy'); }
}

function closeMenu(){nav.classList.remove('open');menu.setAttribute('aria-expanded','false');menu.setAttribute('aria-label','Open navigation');}
menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Close navigation':'Open navigation');});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && nav.classList.contains('open')){closeMenu();menu.focus();}});
document.addEventListener('click',e=>{if(!e.target.closest('.site-header'))closeMenu();const open=e.target.closest('[data-open]');if(open)openDialog(open.dataset.open);});
nav.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu();});

function getSettings(){try{return JSON.parse(localStorage.getItem('signbridge-preferences') || '{}')}catch{return {}}}
function applySettings(settings){for(const name of ['large-text','high-contrast','reduced-motion'])document.documentElement.classList.toggle(name,settings[name] === true);}
applySettings(getSettings());
function openDialog(type) {
  const content=document.querySelector('#dialog-content');
  if(type==='accessibility') {
    const settings=getSettings();
    content.innerHTML=`<p class="eyebrow">Make yourself comfortable</p><h2 id="dialog-title">Your reading preferences.</h2><p>Choose the settings that work best for you. All pages can also be explored with a keyboard.</p><div class="settings-list">${[['large-text','Larger body text','A little more room for every word.'],['high-contrast','Higher contrast','Darker supporting text and clearer borders.'],['reduced-motion','Reduce motion','Keep transitions still and predictable.']].map(([id,label,desc])=>`<label for="pref-${id}"><span>${label}<small>${desc}</small></span><input id="pref-${id}" type="checkbox" data-preference="${id}" ${settings[id]?'checked':''}></label>`).join('')}</div><p class="settings-note">Only these display preferences are saved on this browser.</p>`;
    content.querySelectorAll('[data-preference]').forEach(input=>input.addEventListener('change',()=>{settings[input.dataset.preference]=input.checked;applySettings(settings);try{localStorage.setItem('signbridge-preferences',JSON.stringify(settings));}catch{notify('Preferences applied for this visit; browser storage is unavailable.');}}));
  } else {
    content.innerHTML='<p class="eyebrow">A transparent starting point</p><h2 id="dialog-title">An interface, ready to grow.</h2><p>This is the SignBridge web framework by Team202606. The studio lets you explore input, message review, turn-taking, history and browser controls.</p><p>Sign recognition and verified ASL media are not connected yet. Sample messages are labelled examples; they are never camera recognition results.</p><p>Camera preview starts only when you choose it. This site does not record or upload camera video. Conversation text stays in this tab and clears when you leave the studio or reload. You can export it yourself.</p><p>The homepage photo is an AI-generated concept image featuring fictional people. It is not a team photo or an ASL teaching resource.</p>';
  }
  dialog.showModal();
}
document.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',event=>{if(event.target===dialog){const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}});
document.querySelector('.skip-link').addEventListener('click',event=>{event.preventDefault();main.focus({preventScroll:true});main.scrollIntoView({block:'start'});});
window.addEventListener('hashchange',renderRoute);
window.addEventListener('pagehide',()=>cleanup());
window.addEventListener('pageshow',event=>{if(event.persisted)renderRoute();});
renderRoute();
