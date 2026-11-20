// Locate Python 3.12 without assuming the project owner's local paths.
import { spawnSync, spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

if (Number(process.versions.node.split('.')[0]) < 20) {
  console.error('SignBridge requires Node.js 20 or later. Install Node.js 22 and rerun this command.');
  process.exit(1);
}

const root = fileURLToPath(new URL('../', import.meta.url));
const runtime = resolve(root, process.env.SIGNBRIDGE_RUNTIME || '../runtime/unisign-stage-a');
const existing = resolve(root, process.env.SIGNBRIDGE_PYTHON || resolve(runtime, process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python'));
const explicit = process.env.SIGNBRIDGE_SETUP_PYTHON;
const candidates = explicit ? [[explicit]] : [
  ...(existsSync(existing) ? [[existing]] : []),
  ['python3.12'], ['py', '-3.12'], ['python3'], ['python'],
];
let interpreter;
for (const [command, ...prefix] of candidates) {
  const result = spawnSync(command, [...prefix, '-c', 'import sys; print("%s.%s" % sys.version_info[:2])'],
    { cwd: root, encoding: 'utf8', timeout: 5000 });
  if (result.status === 0 && result.stdout.trim() === '3.12') { interpreter = [command, ...prefix]; break; }
}
if (!interpreter) {
  console.error('Python 3.12 was not found. Install Python 3.12, then rerun this command. If it is installed elsewhere, set SIGNBRIDGE_SETUP_PYTHON to its executable. See docs/team-quickstart.md.');
  process.exit(1);
}
const child = spawn(interpreter[0], [...interpreter.slice(1), 'scripts/team_runtime.py', ...process.argv.slice(2)],
  { cwd: root, stdio: 'inherit', env: process.env });
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => child.kill(signal));
child.on('error', error => { console.error(error.message); process.exitCode = 1; });
child.on('exit', code => { process.exitCode = code ?? 1; });
