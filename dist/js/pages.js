import { flowContent, flowMarkup } from './project.js';
export { renderProject } from './project.js';

const arrow = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';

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

const journeyEntries = [
  { date: '2026-10-21', tag: 'Meeting', title: 'Formal meeting with supervisor' },
  { date: '2026-10-27', tag: 'Submission', title: 'Submitted ethics approval' },
  { date: '2026-10-30', tag: 'Meeting', title: 'Formal meeting with supervisor' }
];

function pageIntro(kicker, title, text, aside = '') {
  return `<header class="page-intro"><div><p class="eyebrow">${kicker}</p><h1>${title}</h1>${text ? `<p class="page-lead">${text}</p>` : ''}</div>${aside}</header>`;
}

function milestoneDetail(id) {
  const m = milestones.find(item => item.id === id) || milestones[0];
  return `<div class="milestone-detail-heading"><span class="milestone-number">${m.id}</span><span class="stage-status ${m.status}"><i aria-hidden="true"></i>${m.label}</span></div><p class="page-overline">Selected milestone</p><h3>${m.title}</h3><p class="milestone-subtitle">${m.subtitle}</p><h4>Planned deliverables</h4><ul class="deliverable-list">${m.deliverables.map(item => `<li>${item}</li>`).join('')}</ul><div class="acceptance-block"><h4>Ready to move on when</h4><p>${m.acceptance}</p></div><p class="milestone-note">${m.note}</p>`;
}

export function renderProgress() {
  return `<div class="sb-page progress-page">
    ${pageIntro('The roadmap / 2026–27', 'Small steps.<br><em>Meaningful progress.</em>', 'From a clear brief to a dependable prototype. Six milestones keep our design, engineering and evaluation connected.', '<div class="roadmap-intro-note"><span class="stage-status current"><i aria-hidden="true"></i>Current focus</span><strong>Build the foundations.</strong><p>Website & interaction framework</p></div>')}
    <section class="roadmap-section" aria-labelledby="roadmap-title"><div class="page-section-heading"><div><p class="eyebrow">The path ahead</p><h2 id="roadmap-title">A plan with clear checkpoints.</h2></div><p>Milestones describe the intended work. Select a stage to see its deliverables and completion criteria.</p></div><div class="roadmap-filters" role="group" aria-label="Filter milestones"><button type="button" data-stage-filter="all" aria-pressed="true">All stages <span>6</span></button><button type="button" data-stage-filter="current" aria-pressed="false">In progress <span>1</span></button><button type="button" data-stage-filter="planned" aria-pressed="false">Planned <span>5</span></button></div><div class="roadmap-layout"><div class="milestone-list" aria-label="Project milestones">${milestones.map((m, i) => `<button type="button" class="milestone-item ${i === 0 ? 'selected' : ''}" data-milestone="${m.id}" data-stage-status="${m.status}" aria-pressed="${i === 0}" aria-controls="milestone-detail"><span class="milestone-item-number">${m.id}</span><span class="milestone-item-body"><strong>${m.title}</strong><span>${m.subtitle}</span></span><span class="milestone-item-end"><span class="stage-status ${m.status}"><i aria-hidden="true"></i>${m.label}</span>${arrow}</span></button>`).join('')}</div><article id="milestone-detail" class="milestone-detail" aria-live="polite" aria-atomic="true">${milestoneDetail('M1')}</article></div><p class="roadmap-footnote">Planning snapshot · 29 October 2026. Detailed dates and scope may change after team and supervisor review.</p></section>
        <section class="journey-section" aria-labelledby="journey-log-title"><div class="page-section-heading"><div><p class="eyebrow">Project log</p><h2 id="journey-log-title">What we’ve done<br>so far.</h2></div><p>A dated record of meetings, submissions and decisions as the project moves forward.</p></div><ol class="journey-timeline">${journeyEntries.map(entry => `<li><div class="journey-date"><time datetime="${entry.date}">${new Date(`${entry.date}T00:00:00`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })}</time></div><div class="journey-entry"><span class="journey-tag">${entry.tag}</span><h3>${entry.title}</h3></div></li>`).join('')}</ol></section>
    <section class="maintenance-section" aria-labelledby="maintenance-title"><div class="page-section-heading"><div><p class="eyebrow">Maintenance log</p><h2 id="maintenance-title">How this site<br>has changed.</h2></div><p>A running record of updates to the SignBridge website. Each entry notes the date and what changed.</p></div><ol class="maintenance-log"><li><div class="maintenance-date"><span>Latest</span><time datetime="2026-11-01">1 Nov 2026</time></div><div class="maintenance-body"><h3>Visual refresh and content revision</h3><ul><li>Switched the palette from green to blue</li><li>Trimmed body copy across the site</li><li>Added new content modules</li></ul></div></li><li><div class="maintenance-date"><span>Published</span><time datetime="2026-10-29">29 Oct 2026</time></div><div class="maintenance-body"><h3>Site established</h3><ul><li>First public version of the project website</li><li>Home, project, journey and team pages</li><li>Interactive communication studio prototype</li></ul></div></li></ol></section>
    <section class="page-next"><div><p class="eyebrow">The people behind the plan</p><h2>A shared project.<br>A shared responsibility.</h2></div><a class="button button-primary" href="#/team">Meet the team ${arrow}</a></section>
  </div>`;
}

const teamMembers = [
  { name: 'Zhihan Yao', role: 'Team leader', focus: '' },
  { name: 'Zheyu Wang', role: 'Team member', focus: '' },
  { name: 'Shuyi Li', role: 'Team member', focus: '' },
  { name: 'Zhinan Zheng', role: 'Team member', focus: '' },
  { name: 'Yunxi Dong', role: 'Team member', focus: '' },
  { name: 'Chongji Zhao', role: 'Team member', focus: '' }
];

export function renderTeam() {
  return `<div class="sb-page team-page">
    ${pageIntro('The team / Team202606', 'People are our<br><em>best feature.</em>', '', '<div class="team-mark" aria-label="Six team members"><span>06</span><p>people.<br>one conversation.</p></div>')}
    <section class="team-advisor" aria-labelledby="advisor-title"><div class="advisor-monogram" aria-hidden="true">KL</div><div><p class="eyebrow">Project advisor</p><h2 id="advisor-title">Kian Ming Lim</h2><p>School of Computer Science · University of Nottingham Ningbo China</p></div><div class="advisor-project"><span>COMP2043</span><strong>P03 / SignBridge</strong><p>Team202606 · 2026–27</p></div></section>
    <section class="people-section" aria-labelledby="people-title"><div class="page-section-heading"><div><p class="eyebrow">Meet Team202606</p><h2 id="people-title">Six contributors.<br>One shared project.</h2></div><p>We bring our individual strengths to a shared challenge, learning and building together across the full project.</p></div><div class="people-grid">${teamMembers.map(member => `<article class="person-card"><div class="person-card-top"><div class="person-number" aria-hidden="true">${member.name.split(' ').map(part => part[0]).join('')}</div>${member.focus ? `<span class="proposed-label">${member.focus}</span>` : ''}</div><h3>${member.name}</h3><div class="person-role"><h4>${member.role}</h4><p>SignBridge · COMP2043 · 2026–27</p></div></article>`).join('')}</div></section>
    <section class="contribution-section" aria-labelledby="contribution-title"><div><p class="eyebrow">A practical contribution model</p><h2 id="contribution-title">Own a part.<br>Understand the whole.</h2></div><div><p>Each workstream should have an owner and a reviewer. Everyone contributes to documentation and testing, and each interface is agreed before modules are connected.</p><ol class="contribution-timeline"><li><span class="timeline-dot" aria-hidden="true">01</span><div><h3>Agree</h3><p>Agree the task, interfaces and acceptance criteria.</p></div></li><li><span class="timeline-dot" aria-hidden="true">02</span><div><h3>Build</h3><p>Keep changes reviewable and document the decisions.</p></div></li><li><span class="timeline-dot" aria-hidden="true">03</span><div><h3>Review</h3><p>Demonstrate the result, record the evidence and decide what comes next.</p></div></li></ol></div></section>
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
