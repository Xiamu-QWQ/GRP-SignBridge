export function renderHome() {
  return `
    <div class="container visual-home">
      <section class="visual-hero" aria-labelledby="home-title">
        <div>
          <p class="visual-kicker"><span class="blue-dot"></span> Team202606 · Interface prototype</p>
          <h1 id="home-title">SignBridge:<br><em style="display: block; font-size: 0.45em; line-height: 1.4; margin-top: 15px; font-family: inherit; font-weight: 500; letter-spacing: normal;">An AI-Powered Two-Way Sign Language Communication System</em></h1>
          <p class="visual-lead">SignBridge explores how people can hold a conversation using American Sign Language and written English.</p>
          <div class="hero-actions">
            <a class="button button-primary" href="#/studio">Open the studio <span aria-hidden="true">↗</span></a>
            <a class="button button-secondary" href="#/project">Explore the project</a>
          </div>
        </div>
        <figure class="visual-photo">
          <img src="./assets/conversation.jpg" width="1122" height="1402" fetchpriority="high"
               alt="Two students face each other across a library table, one gesturing as the other listens.">
          <figcaption>AI-generated concept image</figcaption>
        </figure>
      </section>

      <section class="exchange-section" aria-labelledby="exchange-title">
        <div class="visual-section-heading">
          <div>
            <p class="visual-kicker">The conversation</p>
            <h2 id="exchange-title">Two ways to take a turn</h2>
          </div>
          <a class="visual-link" href="#/project">See how it works <span aria-hidden="true">↗</span></a>
        </div>
        <figure class="exchange-map">
          <div class="exchange-surface">
            <div class="exchange-person signing-person">
              <img src="./assets/signer.svg" width="220" height="170" alt="">
              <strong>ASL signer</strong>
            </div>
            <div class="exchange-lanes" role="group" aria-label="Explore the two interface directions">
              <a class="exchange-lane outbound" href="#/studio" aria-label="Explore the sign-to-text interface">
                <span>Sign to text</span><i class="lane-arrow" aria-hidden="true"></i>
              </a>
              <a class="exchange-lane inbound" href="#/studio?direction=text" aria-label="Explore the text-to-sign interface">
                <span>Text to sign</span><i class="lane-arrow" aria-hidden="true"></i>
              </a>
            </div>
            <div class="exchange-person typing-person">
              <img src="./assets/typist.svg" width="220" height="170" alt="">
              <strong>Typing partner</strong>
            </div>
          </div>
          <figcaption><span class="prototype-key">Prototype</span> Import or record a short ASL video, review its translation, and type a reply. ASL playback is planned.</figcaption>
        </figure>
      </section>

      <nav class="project-glance" aria-label="Explore SignBridge">
        <a href="#/project"><strong>80</strong><span>Signs in our target vocabulary</span><i aria-hidden="true">↗</i></a>
        <a href="#/progress"><strong>6</strong><span>Project milestones</span><i aria-hidden="true">↗</i></a>
        <a href="#/team"><strong>6</strong><span>Students on Team202606</span><i aria-hidden="true">↗</i></a>
      </nav>
    </div>`;
}
