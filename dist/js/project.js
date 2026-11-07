export const flowContent = {
  sign: {
    title: 'From a sign to a message',
    steps: [
      { art: 'clip', title: 'Capture a sign', detail: 'One complete sign in a video clip.' },
      { art: 'candidate', title: 'Suggest a word', detail: 'The model proposes a label.' },
      { art: 'review', title: 'Review the word', detail: 'Confirm the label or try again.' },
      { art: 'chat', title: 'Share the turn', detail: 'Add the word to the conversation.' }
    ]
  },
  text: {
    title: 'From a reply to a sign',
    steps: [
      { art: 'type', title: 'Type a reply', detail: 'Write a message in English.' },
      { art: 'match', title: 'Find a match', detail: 'Look for a supported ASL entry.' },
      { art: 'video', title: 'Show the sign', detail: 'Play the reviewed clip for that entry.' },
      { art: 'chat', title: 'Take another turn', detail: 'Replay the clip or continue the chat.' }
    ]
  }
};

export function flowMarkup(direction) {
  const flow = flowContent[direction];
  const cards = flow.steps.map((step, index) => `
    <li class="atlas-step">
      <div class="atlas-art">
        <span class="atlas-index" aria-hidden="true">0${index + 1}</span>
        <svg viewBox="0 0 200 120" aria-hidden="true" focusable="false">
          <use href="./assets/flow-art.svg#${step.art}"></use>
        </svg>
      </div>
      <h3>${step.title}</h3>
      <p>${step.detail}</p>
    </li>`).join('');
  return `
    <figure class="atlas-figure route-${direction}">
      <figcaption><strong>${flow.title}</strong><span class="plan-key">Planned workflow</span></figcaption>
      <ol class="atlas-steps" aria-label="${flow.title}">${cards}</ol>
    </figure>`;
}

export function renderProject() {
  return `
    <div class="container project-page visual-project">
      <header class="atlas-intro">
        <div>
          <p class="visual-kicker"><span class="blue-dot"></span> Project P03 · SignBridge</p>
          <h1>Inside <em>SignBridge.</em></h1>
          <p class="visual-lead">Our first goal is to recognise one complete ASL sign in a video and let the signer confirm the word.</p>
        </div>
        <div class="vocabulary-tile">
          <svg viewBox="0 0 100 80" aria-hidden="true" focusable="false">
            <defs><pattern id="vocabulary-dots" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="2.6" fill="#6E94B9"/></pattern></defs>
            <rect width="100" height="80" fill="url(#vocabulary-dots)"/>
          </svg>
          <div><strong>80 <small>signs</small></strong><span>Target vocabulary</span></div>
        </div>
      </header>

      <section class="atlas-section" aria-labelledby="flow-title">
        <div class="visual-section-heading">
          <div>
            <p class="visual-kicker">Interaction design</p>
            <h2 id="flow-title">Follow one turn</h2>
          </div>
          <div class="atlas-tabs" role="tablist" aria-label="Communication direction">
            <button type="button" role="tab" id="flow-sign-tab" aria-controls="flow-panel" aria-selected="true" data-flow="sign">Sign to text</button>
            <button type="button" role="tab" id="flow-text-tab" aria-controls="flow-panel" aria-selected="false" tabindex="-1" data-flow="text">Text to sign</button>
          </div>
        </div>
        <div id="flow-panel" role="tabpanel" aria-labelledby="flow-sign-tab" tabindex="0">${flowMarkup('sign')}</div>
      </section>

      <section class="capability-section" aria-labelledby="capability-title">
        <div class="visual-section-heading">
          <div>
            <p class="visual-kicker">Project scope</p>
            <h2 id="capability-title">What works today?</h2>
          </div>
        </div>
        <div class="capability-board">
          <article class="capability-now">
            <h3><span class="board-key now-key" aria-hidden="true">✓</span> In the studio</h3>
            <ul><li>Camera preview (HTTPS or localhost)</li><li>Sample review and typed replies</li><li>Conversation history and export</li></ul>
            <a class="visual-link" href="#/studio">Try the interface <span aria-hidden="true">↗</span></a>
          </article>
          <article class="capability-next">
            <h3><span class="board-key next-key" aria-hidden="true">◷</span> In the plan</h3>
            <ul><li>Single-sign recognition</li><li>Verified ASL video playback</li><li>Speech input</li></ul>
            <a class="visual-link" href="#/progress">View the milestones <span aria-hidden="true">↗</span></a>
          </article>
        </div>
        <details class="atlas-detail">
          <summary>How will the team evaluate the system?<span aria-hidden="true">+</span></summary>
          <p>We plan to test unseen sign clips, measure response times and observe whether people can complete a two-way exchange. Participant testing requires approval and consent.</p>
        </details>
      </section>
    </div>`;
}
