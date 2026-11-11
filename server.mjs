// Launch the same-origin app in the isolated inference environment.
import { existsSync } from 'node:fs';
import { spawn } from 'node:child_process';
import {fileURLToPath} from 'node:url';
import { resolve } from 'node:path';
const root = fileURLToPath(new URL('.', import.meta.url));
const runtime = process.env.SIGNBRIDGE_RUNTIME || resolve(root, '../runtime/unisign-stage-a');
const python = process.env.SIGNBRIDGE_PYTHON || resolve(runtime, process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python');
if (!existsSync(python)) {
  console.error('Inference environment not found. Run npm run setup first; then npm run doctor. See docs/team-quickstart.md or set SIGNBRIDGE_PYTHON for a prepared environment.');
  process.exit(1);
}
const child = spawn(python, ['-m', 'api.server'], {
  cwd: root, stdio: 'inherit', env: { ...process.env, SIGNBRIDGE_RUNTIME: runtime },
});
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => child.kill(signal));
child.on('error', error => { console.error(error.message); process.exitCode = 1; });
child.on('exit', code => { process.exitCode = code ?? 0; });
