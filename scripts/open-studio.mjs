// One command for a full local test: reuse a running service or start it, then open the studio.
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const port = Number(process.env.PORT || 4174);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT must be an integer from 1 to 65535.');
const base = `http://127.0.0.1:${port}`;
const url = `${base}/#/studio`;
const noOpen = process.argv.includes('--no-open');

async function runningService() {
  try {
    const response = await fetch(`${base}/api/v2/status`, { signal: AbortSignal.timeout(1500) });
    if (!response.ok) return null;
    const status = await response.json();
    if (status.sign_language !== 'ASL' || status.example_only !== false) return null;
    const avatar = await fetch(`${base}/api/v2/asl-videos/status`, { signal: AbortSignal.timeout(1500) });
    const avatarStatus = avatar.ok ? await avatar.json() : null;
    return { ...status, hasAvatarRoute: avatarStatus?.renderer === 'local-asl-avatar' };
  } catch { return null; }
}

const supportsStudio = status => status?.api_version === '2.2.0' && status.default_mode === 'auto' && status.hasAvatarRoute;
const release = JSON.parse(readFileSync(new URL('../artifacts/vocabulary/manifest.json', import.meta.url), 'utf8'));

function openStudio() {
  console.log(`\nSignBridge video test: ${url}\nImport labelled samples from test_videoSample/, or open the camera and choose Start recording.\n`);
  if (noOpen) return;
  const executable = process.platform === 'darwin' ? 'open' : process.platform === 'win32' ? 'cmd' : 'xdg-open';
  const args = process.platform === 'win32' ? ['/c', 'start', '', url] : [url];
  const browser = spawn(executable, args, { stdio: 'ignore' });
  browser.on('error', () => console.log(`Open this address in your browser: ${url}`));
  browser.unref();
}

const existing = await runningService();
if (existing && !supportsStudio(existing)) {
  console.error(`Stop the older SignBridge server on port ${port}, then run npm run studio to load this version of the studio.`);
  process.exitCode = 1;
} else if (existing?.state === 'ready' && (!existing.vocabulary?.available ||
           existing.vocabulary.revision !== release['asl20-head.npz'].sha256)) {
  console.error(`The server on port ${port} has not loaded the team's vocabulary weights. Stop it with Ctrl+C, run npm run setup, then npm run studio.`);
  process.exitCode = 1;
} else if (existing) {
  console.log('Using the running local ASL service.');
  openStudio();
} else {
  const server = spawn(process.execPath, ['server.mjs'], {
    cwd: root, stdio: 'inherit', env: { ...process.env, PORT: String(port) },
  });
  let exited = false;
  server.on('error', error => { exited = true; console.error(error.message); process.exitCode = 1; });
  server.on('exit', code => { exited = true; process.exitCode = code ?? 0; });
  for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => server.kill(signal));
  const deadline = Date.now() + 20000;
  while (!exited && Date.now() < deadline) {
    if (supportsStudio(await runningService())) { openStudio(); break; }
    await new Promise(resolve => setTimeout(resolve, 250));
  }
  if (!exited && Date.now() >= deadline) console.error('The server is still starting. See the logs above and docs/web-video-workflow.md.');
}
