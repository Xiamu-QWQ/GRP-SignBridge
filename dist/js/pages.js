const arrow = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';

const flowContent = {
  sign: {
    title: 'From movement to meaning.',
    summary: 'A signer uses the camera. The recognition module will propose a result, which can be reviewed before it enters the conversation.',
    steps: [
      ['01', 'Camera input', 'A clear framing guide and explicit camera controls.'],
      ['02', 'Recognition adapter', 'A defined connection point for the future ASL model.'],
      ['03', 'Review & confirm', 'Keep the signer in control of what is communicated.'],
      ['04', 'Text & optional speech', 'Present a readable turn in the shared conversation.']
    ],
    note: 'The camera and conversation interface can be explored in the workspace. ASL recognition is awaiting a trained model.'
  },
  text: {
    title: 'Make the reply visible.',
    summary: 'A non-signing user types a reply. The future sign-output module will map supported content to reviewed visual material, with replay controls.',
    steps: [
      ['01', 'Text input', 'Compose a reply at your own pace.'],
      ['02', 'Language adapter', 'Check the message against the supported vocabulary.'],
      ['03', 'Sign renderer', 'A connection point for verified sign clips or another visual method.'],
      ['04', 'Replay & conversation', 'Review the output and keep both sides of the exchange together.']
    ],
    note: 'The message composer and playback layout are ready to explore. Verified ASL output assets and speech recognition will be integrated later.'
  }
};

const milestones = [
  {
    id: 'M1', title: 'Establish the foundations', status: 'current', label: 'In progress',
    subtitle: 'Scope, responsibilities and a place to share the work.',
    deliverables: ['Define representative communication scenarios and the initial vocabulary scope.', 'Agree team responsibilities, requirements and acceptance criteria.', 'Prepare the project website, interface framework and ethics documentation.'],
    acceptance: 'The team and supervisor can review a clear scope, an accessible project website and a set of testable requirements.',
    note: 'Current focus: the website and interaction framework. Ethics materials have been prepared; approval is a separate step.'
  },
  {
    id: 'M2', title: 'Validate the technical route', status: 'planned', label: 'Planned',
    subtitle: 'Prove a small, representative vocabulary first.',
    deliverables: ['Select a small set of representative ASL signs for an initial feasibility study.', 'After the required approvals, trial collection, annotation and data-quality checks.', 'Compare a recognition baseline and a practical route for visual sign output.'],
    acceptance: 'A small reproducible experiment explains successes, failures and the cost of expanding the vocabulary.',
    note: 'The initial 8–12-sign trial is a planning suggestion, subject to the team and supervisor’s review.'
  },
  {
    id: 'M3', title: 'Connect the conversation', status: 'planned', label: 'Planned',
    subtitle: 'Bring the two communication directions together.',
    deliverables: ['Connect camera input, recognition results and the conversation interface.', 'Connect typed input with supported visual sign output.', 'Handle review, retry, replay and clear status feedback throughout the exchange.'],
    acceptance: 'Both users can complete a supported two-way conversation in one application, with understandable recovery when something fails.',
    note: 'The current website prepares the interface. Model and verified media integration belong to this later milestone.'
  },
  {
    id: 'M4', title: 'Broaden coverage thoughtfully', status: 'planned', label: 'Planned',
    subtitle: 'Work toward the 80-word target without losing quality.',
    deliverables: ['Expand the candidate vocabulary as data and model quality allow.', 'Track listed words, model-supported words, available output assets and independently tested words separately.', 'Refine weak cases, consistency and accessibility; integrate speech input where feasible.'],
    acceptance: 'Supported coverage is explicit and evidence-backed, with complete interaction paths for the agreed scenarios.',
    note: '80 words is the project target. It is not a claim about current recognition or output coverage.'
  },
  {
    id: 'M5', title: 'Evaluate, then improve', status: 'planned', label: 'Planned',
    subtitle: 'Turn evidence into a more dependable experience.',
    deliverables: ['Evaluate held-out recognition data using documented train, validation and test splits.', 'Measure response time, unknown-input handling and task completion.', 'Document limitations and compare the effect of targeted improvements.'],
    acceptance: 'Results can be reproduced and connected to requirements, with honest failure analysis and evidence of refinement.',
    note: 'No model accuracy, response-time benchmark or participant-study result is claimed on this website yet.'
  },
  {
    id: 'M6', title: 'Deliver with confidence', status: 'planned', label: 'Planned',
    subtitle: 'Make the project understandable and reproducible.',
    deliverables: ['Verify setup instructions and prepare user and technical documentation.', 'Assemble the report, source code, evaluation evidence and permitted dataset documentation.', 'Rehearse the live or recorded demonstration and prepare the final presentation.'],
    acceptance: 'Another team member can run the system from its documentation, and the team can explain its design, evidence and limitations.',
    note: 'The academic project continues through 2026–27. Detailed dates will follow the team’s agreed schedule.'
  }
];

function pageIntro(kicker, title, text, aside = '') {
  return `<header class="page-intro"><div><p class="eyebrow">${kicker}</p><h1>${title}</h1><p class="page-lead">${text}</p></div>${aside}</header>`;
}

function flowMarkup(key) {
  const flow = flowContent[key];
  return `<div class="flow-copy"><span class="page-overline">The intended experience</span><h3>${flow.title}</h3><p>${flow.summary}</p></div>
    <ol class="flow-steps">${flow.steps.map(([num, title, copy], index) => `<li><span class="step-number">${num}</span><h4>${title}</h4><p>${copy}</p>${index < flow.steps.length - 1 ? `<span class="step-arrow">${arrow}</span>` : ''}</li>`).join('')}</ol>
    <p class="flow-note"><span aria-hidden="true">↳</span> ${flow.note}</p>`;
}

export function renderProject() {
  return `<div class="sb-page project-page">
    ${pageIntro('The project / P03', 'A conversation.<br><em>In both directions.</em>', 'SignBridge explores how thoughtful software and visual language technology can help signing and non-signing people share the same conversation.', '<div class="project-fact"><span>Our focus</span><strong>ASL</strong><p>American Sign Language<br><b>80-word vocabulary target</b></p></div>')}

    <section class="project-purpose" aria-labelledby="purpose-title"><div><p class="eyebrow">The starting point</p><h2 id="purpose-title">Communication is<br>a shared experience.</h2></div><div><p>Understanding a message is only half a conversation. The other half is being able to respond. Our project brings those two directions into one clear, approachable interface.</p><p>We are starting with a defined vocabulary and selected everyday scenarios. The goal is a reliable, evaluated prototype that respects the complexity of ASL and makes its limits clear.</p><div class="purpose-tags"><span>Two-way communication</span><span>Human control</span><span>Visible feedback</span></div></div></section>

    <section class="direction-section" aria-labelledby="direction-title"><div class="page-section-heading"><div><p class="eyebrow">How it fits together</p><h2 id="direction-title">Two paths. One shared space.</h2></div><div class="direction-tabs" role="tablist" aria-label="Communication direction"><button type="button" role="tab" id="flow-sign-tab" aria-controls="flow-panel" aria-selected="true" tabindex="0" data-flow="sign">Sign <span aria-hidden="true">→</span> text</button><button type="button" role="tab" id="flow-text-tab" aria-controls="flow-panel" aria-selected="false" tabindex="-1" data-flow="text">Text <span aria-hidden="true">→</span> sign</button></div></div><div id="flow-panel" class="flow-panel" role="tabpanel" aria-labelledby="flow-sign-tab" tabindex="0">${flowMarkup('sign')}</div></section>

    <section class="architecture-section" aria-labelledby="architecture-title"><div class="page-section-heading"><div><p class="eyebrow">Built to evolve</p><h2 id="architecture-title">Clear boundaries.<br>Room to improve.</h2></div><p>Independent modules let the team develop, test and refine each part without rebuilding the whole experience.</p></div><div class="architecture-grid"><article><span class="module-index">01 / INPUT</span><h3>Start naturally</h3><p>Camera, typed messages and a future speech-input adapter provide clear entry points.</p></article><article><span class="module-index">02 / INTELLIGENCE</span><h3>Connect the models</h3><p>Defined interfaces for recognition and language processing keep future AI integration modular.</p></article><article><span class="module-index">03 / CONVERSATION</span><h3>Keep the context</h3><p>Turn-taking, confirmations, history and recovery help both people follow the exchange.</p></article><article><span class="module-index">04 / OUTPUT</span><h3>Make meaning visible</h3><p>Readable text, optional speech and a future sign renderer share a consistent presentation layer.</p></article></div></section>

    <section class="scope-section" aria-labelledby="scope-title"><div class="page-section-heading"><div><p class="eyebrow">An honest snapshot</p><h2 id="scope-title">What this version is for.</h2></div><p>This release establishes the website and interaction framework. The core recognition and sign-output work comes next.</p></div><div class="scope-table-wrap"><table class="scope-table"><caption class="visually-hidden">Current interface scope and future integration work</caption><thead><tr><th scope="col">Area</th><th scope="col">This web framework</th><th scope="col">Next integration</th></tr></thead><tbody><tr><th scope="row">Sign input</th><td>Camera controls, framing and result layout</td><td>Trained and evaluated ASL recognition</td></tr><tr><th scope="row">Text input</th><td>Message composer and conversation flow</td><td>Supported-language processing and speech input</td></tr><tr><th scope="row">Sign output</th><td>Player layout and clear empty states</td><td>Verified, licensed visual ASL assets</td></tr><tr><th scope="row">Conversation</th><td>Direction switching and history interactions</td><td>Model-connected exchanges and evaluation</td></tr><tr><th scope="row">Evidence</th><td>Project scope and milestone transparency</td><td>Dataset, test results and measured performance</td></tr></tbody></table></div></section>

    <section class="project-faq" aria-labelledby="faq-title"><div><p class="eyebrow">A few useful distinctions</p><h2 id="faq-title">Before you explore.</h2></div><div class="faq-items"><details><summary>Does this version recognise sign language?<span aria-hidden="true">+</span></summary><p>No. This version is the web and interaction framework. Camera preview is an interface feature; it does not currently recognise ASL. The recognition model will be connected and evaluated in a later stage.</p></details><details><summary>Does “80 words” mean 80 signs already work?<span aria-hidden="true">+</span></summary><p>80 words is the intended vocabulary target. We will track candidate words, recognition support, available sign-output assets and independently tested coverage separately as development proceeds.</p></details><details><summary>Why focus on American Sign Language?<span aria-hidden="true">+</span></summary><p>ASL is the language selected for this project. It has its own grammar and is not a universal sign language. We will keep the dataset, model labels and visual output aligned with the chosen language.</p></details><details><summary>How will the project be evaluated?<span aria-hidden="true">+</span></summary><p>The plan includes held-out recognition tests, response-time measurements, robustness checks and representative conversational tasks. Any participant work and data collection must follow the applicable approval and consent process.</p></details></div></section>

    <section class="page-next"><div><p class="eyebrow">Explore the interface</p><h2>See how a conversation<br>could come together.</h2></div><a class="button button-primary" href="#/studio">Open the studio ${arrow}</a></section>
  </div>`;
}

function milestoneDetail(id) {
  const m = milestones.find(item => item.id === id) || milestones[0];
  return `<div class="milestone-detail-heading"><span class="milestone-number">${m.id}</span><span class="stage-status ${m.status}"><i aria-hidden="true"></i>${m.label}</span></div><p class="page-overline">Selected milestone</p><h3>${m.title}</h3><p class="milestone-subtitle">${m.subtitle}</p><h4>Planned deliverables</h4><ul class="deliverable-list">${m.deliverables.map(item => `<li>${item}</li>`).join('')}</ul><div class="acceptance-block"><h4>Ready to move on when</h4><p>${m.acceptance}</p></div><p class="milestone-note">${m.note}</p>`;
}

export function renderProgress() {
  return `<div class="sb-page progress-page">
    ${pageIntro('The roadmap / 2026–27', 'Small steps.<br><em>Meaningful progress.</em>', 'From a clear brief to a dependable prototype. Six milestones keep our design, engineering and evaluation connected.', '<div class="roadmap-intro-note"><span class="stage-status current"><i aria-hidden="true"></i>Current focus</span><strong>Build the foundations.</strong><p>Website & interaction framework</p></div>')}
    <section class="roadmap-section" aria-labelledby="roadmap-title"><div class="page-section-heading"><div><p class="eyebrow">The path ahead</p><h2 id="roadmap-title">A plan with clear checkpoints.</h2></div><p>Milestones describe the intended work. Select a stage to see its deliverables and completion criteria.</p></div><div class="roadmap-filters" role="group" aria-label="Filter milestones"><button type="button" data-stage-filter="all" aria-pressed="true">All stages <span>6</span></button><button type="button" data-stage-filter="current" aria-pressed="false">In progress <span>1</span></button><button type="button" data-stage-filter="planned" aria-pressed="false">Planned <span>5</span></button></div><div class="roadmap-layout"><div class="milestone-list" aria-label="Project milestones">${milestones.map((m, i) => `<button type="button" class="milestone-item ${i === 0 ? 'selected' : ''}" data-milestone="${m.id}" data-stage-status="${m.status}" aria-pressed="${i === 0}" aria-controls="milestone-detail"><span class="milestone-item-number">${m.id}</span><span class="milestone-item-body"><strong>${m.title}</strong><span>${m.subtitle}</span></span><span class="milestone-item-end"><span class="stage-status ${m.status}"><i aria-hidden="true"></i>${m.label}</span>${arrow}</span></button>`).join('')}</div><article id="milestone-detail" class="milestone-detail" aria-live="polite" aria-atomic="true">${milestoneDetail('M1')}</article></div><p class="roadmap-footnote">Planning snapshot · 29 October 2026. Detailed dates and scope may change after team and supervisor review.</p></section>
    <section class="evidence-section" aria-labelledby="evidence-title"><div><p class="eyebrow">What progress means to us</p><h2 id="evidence-title">Show the work.<br>Explain the evidence.</h2><p>A milestone is complete when its acceptance criteria are met. A visual prototype, a trained model and a tested conversation are different achievements.</p></div><div class="evidence-principles"><article><span>01</span><div><h3>Make scope visible</h3><p>Separate interface readiness, vocabulary coverage and model performance.</p></div></article><article><span>02</span><div><h3>Test the whole exchange</h3><p>Check the successful path, recovery, accessibility and the experience of both users.</p></div></article><article><span>03</span><div><h3>Keep a traceable record</h3><p>Connect requirements, implementation decisions and results as the work develops.</p></div></article></div></section>
    <section class="page-next"><div><p class="eyebrow">The people behind the plan</p><h2>A shared project.<br>A shared responsibility.</h2></div><a class="button button-primary" href="#/team">Meet the team ${arrow}</a></section>
  </div>`;
}

const teamMembers = ['Zhihan Yao', 'Zheyu Wang', 'Shuyi Li', 'Zhinan Zheng', 'Yunxi Dong', 'Chongji Zhao'];

export function renderTeam() {
  return `<div class="sb-page team-page">
    ${pageIntro('The team / Team202606', 'Different strengths.<br><em>One shared purpose.</em>', 'We are a six-person Software Engineering Group Project team at the University of Nottingham Ningbo China, developing SignBridge during the 2026–27 academic year.', '<div class="team-mark" aria-label="Six team members"><span>06</span><p>people.<br>one conversation.</p></div>')}
    <section class="team-advisor" aria-labelledby="advisor-title"><div class="advisor-monogram" aria-hidden="true">KL</div><div><p class="eyebrow">Project advisor</p><h2 id="advisor-title">Kian Ming Lim</h2><p>School of Computer Science · University of Nottingham Ningbo China</p></div><div class="advisor-project"><span>COMP2043</span><strong>P03 / SignBridge</strong><p>Team202606 · 2026–27</p></div></section>
    <section class="people-section" aria-labelledby="people-title"><div class="page-section-heading"><div><p class="eyebrow">Meet Team202606</p><h2 id="people-title">Six contributors.<br>One shared project.</h2></div><p>We bring our individual strengths to a shared challenge, learning and building together across the full project.</p></div><div class="people-grid">${teamMembers.map((name, i) => `<article class="person-card"><div class="person-card-top"><div class="person-number" aria-hidden="true">${name.split(' ').map(part => part[0]).join('')}</div><span class="proposed-label">Team202606</span></div><p class="person-label">Team member / 0${i + 1}</p><h3>${name}</h3><div class="person-role"><h4>Project contributor</h4><p>SignBridge · COMP2043 · 2026–27</p></div></article>`).join('')}</div></section>
    <section class="team-principles" aria-labelledby="principles-title"><div class="page-section-heading"><div><p class="eyebrow">How we want to work</p><h2 id="principles-title">Good software is a team effort.</h2></div><p>Clear ownership helps each person contribute. Shared review helps the whole project become stronger.</p></div><div class="values-grid"><article><span class="value-symbol" aria-hidden="true">↔</span><h3>Design with both sides in mind</h3><p>Keep signing and non-signing users present in every interaction decision.</p></article><article><span class="value-symbol" aria-hidden="true">◎</span><h3>Be precise about what works</h3><p>Separate intentions from results and make the current limitations understandable.</p></article><article><span class="value-symbol" aria-hidden="true">↗</span><h3>Learn and improve together</h3><p>Review decisions, share knowledge and use testing evidence to guide the next step.</p></article></div></section>
    <section class="contribution-section" aria-labelledby="contribution-title"><div><p class="eyebrow">A practical contribution model</p><h2 id="contribution-title">Own a part.<br>Understand the whole.</h2></div><div><p>Each workstream should have an owner and a reviewer. Everyone contributes to documentation and testing, and each interface is agreed before modules are connected.</p><ol class="contribution-steps"><li><span>Define</span><p>Agree the task, interfaces and acceptance criteria.</p></li><li><span>Build</span><p>Keep changes reviewable and document the decisions.</p></li><li><span>Review</span><p>Demonstrate the result, record the evidence and decide what comes next.</p></li></ol></div></section>
    <section class="page-next"><div><p class="eyebrow">Follow the project</p><h2>See where<br>we are heading.</h2></div><a class="button button-primary" href="#/progress">Explore the roadmap ${arrow}</a></section>
  </div>`;
}

export function mountPages(root, { notify } = {}) {
  const flowTabs = [...root.querySelectorAll('[data-flow]')];
  const selectFlow = key => {
    if (!flowContent[key]) return;
    flowTabs.forEach(tab => { const selected = tab.dataset.flow === key; tab.setAttribute('aria-selected', String(selected)); tab.tabIndex = selected ? 0 : -1; });
    const panel = root.querySelector('#flow-panel');
    if (panel) { panel.innerHTML = flowMarkup(key); panel.setAttribute('aria-labelledby', `flow-${key}-tab`); }
  };
  const selectMilestone = id => {
    if (!milestones.some(m => m.id === id)) return;
    root.querySelectorAll('[data-milestone]').forEach(button => { const selected = button.dataset.milestone === id; button.classList.toggle('selected', selected); button.setAttribute('aria-pressed', String(selected)); });
    const detail = root.querySelector('#milestone-detail');
    if (detail) detail.innerHTML = milestoneDetail(id);
  };
  const onClick = event => {
    const flow = event.target.closest('[data-flow]');
    if (flow && root.contains(flow)) selectFlow(flow.dataset.flow);
    const milestone = event.target.closest('[data-milestone]');
    if (milestone && root.contains(milestone)) selectMilestone(milestone.dataset.milestone);
    const filter = event.target.closest('[data-stage-filter]');
    if (filter && root.contains(filter)) {
      const selectedFilter = filter.dataset.stageFilter;
      root.querySelectorAll('[data-stage-filter]').forEach(button => button.setAttribute('aria-pressed', String(button === filter)));
      const buttons = [...root.querySelectorAll('[data-milestone]')];
      buttons.forEach(button => { button.hidden = selectedFilter !== 'all' && button.dataset.stageStatus !== selectedFilter; });
      const selected = buttons.find(button => button.getAttribute('aria-pressed') === 'true');
      if (!selected || selected.hidden) { const visible = buttons.find(button => !button.hidden); if (visible) selectMilestone(visible.dataset.milestone); }
    }
  };
  const onKeyDown = event => {
    const tab = event.target.closest('[data-flow]');
    if (!tab || !root.contains(tab)) return;
    const current = flowTabs.indexOf(tab);
    let next = current;
    if (event.key === 'ArrowRight') next = (current + 1) % flowTabs.length;
    else if (event.key === 'ArrowLeft') next = (current - 1 + flowTabs.length) % flowTabs.length;
    else if (event.key === 'Home') next = 0;
    else if (event.key === 'End') next = flowTabs.length - 1;
    else return;
    event.preventDefault();
    selectFlow(flowTabs[next].dataset.flow);
    flowTabs[next].focus();
  };
  root.addEventListener('click', onClick);
  root.addEventListener('keydown', onKeyDown);
  return () => { root.removeEventListener('click', onClick); root.removeEventListener('keydown', onKeyDown); };
}
