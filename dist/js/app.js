import { renderHome } from './home.js';

const main = document.querySelector('#main');
const nav = document.querySelector('#site-nav');
const menu = document.querySelector('.menu-toggle');
const dialog = document.querySelector('#site-dialog');
const arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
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
    if (path === '/') markup = renderHome();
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
    content.innerHTML='<p class="eyebrow">A transparent starting point</p><h2 id="dialog-title">An interface, ready to grow.</h2><p>This is the SignBridge web framework by Team202606. The studio lets you explore input, message review, turn-taking, history and browser controls.</p><p>The Sign → Text studio uses local ASL models for complete signs and sentences. Review the English result before adding it to your conversation. Text → Video renders short English phrases locally as silent 2D ASL animations. Review the signing before sharing.</p><p>Camera recording starts only after you choose it and a three-second countdown. No microphone is used. Saved recordings can be trimmed before analysis. Video is sent to this translation server only when you choose Translate; temporary media is deleted after processing. Results expire from server memory after 15 minutes. Conversation text stays in this tab; export it before leaving or reloading.</p><p>The homepage photo is an AI-generated concept image featuring fictional people. It is not a team photo or an ASL teaching resource.</p>';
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
