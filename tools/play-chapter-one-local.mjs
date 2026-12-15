/**
 * Local human play: Mini App UI in a normal browser (no Telegram required).
 * Starts API + Vite, opens http://127.0.0.1:5173 — create a browser account,
 * pick a class, play Chapter One through the Bell Warden at your own pace.
 *
 * Usage (repo root):
 *   node tools/play-chapter-one-local.mjs
 *   npm run play:chapter-one   (from frontend/)
 */
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { logPythonSelection, resolveProjectPython } from '../frontend/e2e/resolve-python.mjs';

if (process.version !== 'v24.24.0') {
  console.error(`[play] Node 24.24.0 is required; received ${process.version} at ${process.execPath}`);
  process.exit(1);
}

const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const frontendRoot = join(repoRoot, 'frontend');
const API_PORT = 8000;
const VITE_PORT = 5173;
const PLAY_URL = `http://127.0.0.1:${VITE_PORT}`;
const API_HEALTH = `http://127.0.0.1:${API_PORT}/health`;

const dbDir = join(repoRoot, 'data');
mkdirSync(dbDir, { recursive: true });
const dbPath = join(dbDir, 'local-chapter-one.db').replace(/\\/g, '/');
const databaseUrl = `sqlite+aiosqlite:///${dbPath}`;

const children = [];
let shuttingDown = false;

function die(message, code = 1) {
  console.error(`[play] ${message}`);
  shutdown(code);
}

function shutdown(code = 0) {
  if (shuttingDown) return;
  shuttingDown = true;
  for (const child of children) {
    if (!child?.pid) continue;
    if (process.platform === 'win32') {
      spawnSync('taskkill', ['/PID', String(child.pid), '/T', '/F'], { encoding: 'utf8', windowsHide: true });
    } else {
      try {
        child.kill('SIGTERM');
      } catch {
        /* gone */
      }
    }
  }
  process.exit(code);
}

async function waitForUrl(url, label, attempts = 60) {
  for (let i = 0; i < attempts; i += 1) {
    try {
      const res = await fetch(url, { signal: AbortSignal.timeout(1500) });
      if (res.ok) {
        console.info(`[play] ${label} ready (${url})`);
        return;
      }
    } catch {
      /* retry */
    }
    await new Promise(r => setTimeout(r, 1000));
  }
  die(`${label} did not become ready at ${url}`, 1);
}

function assertPortFree(port) {
  if (process.platform === 'win32') {
    const listed = spawnSync(
      'powershell.exe',
      [
        '-NoProfile',
        '-Command',
        `(Get-NetTCPConnection -LocalPort ${port} -ErrorAction SilentlyContinue | Where-Object { $_.State -eq 'Listen' }).Count`,
      ],
      { encoding: 'utf8' },
    );
    const count = Number.parseInt((listed.stdout || '').trim(), 10);
    if (count > 0) {
      die(`Port ${port} is already in use. Stop the other server or close Playwright E2E (uses 8001/5174).`, 1);
    }
    return;
  }
  const out = spawnSync('lsof', ['-ti', `tcp:${port}`], { encoding: 'utf8' });
  if ((out.stdout || '').trim()) {
    die(`Port ${port} is already in use.`, 1);
  }
}

function openBrowser(url) {
  const platform = process.platform;
  if (platform === 'win32') {
    spawn('cmd', ['/c', 'start', '', url], { detached: true, stdio: 'ignore' }).unref();
    return;
  }
  if (platform === 'darwin') {
    spawn('open', [url], { detached: true, stdio: 'ignore' }).unref();
    return;
  }
  spawn('xdg-open', [url], { detached: true, stdio: 'ignore' }).unref();
}

function ensureFrontendDeps() {
  const viteBin = join(frontendRoot, 'node_modules', 'vite', 'bin', 'vite.js');
  if (existsSync(viteBin)) return;
  console.info('[play] Installing frontend dependencies (first run)…');
  const npmCli = join(dirname(process.execPath), 'node_modules', 'npm', 'bin', 'npm-cli.js');
  if (!existsSync(npmCli)) {
    die(`[play] Could not find npm beside the pinned Node runtime: ${npmCli}`);
  }
  const npmVersion = spawnSync(process.execPath, [npmCli, '--version'], { cwd: frontendRoot, encoding: 'utf8' });
  if (npmVersion.status !== 0 || npmVersion.stdout.trim() !== '11.21.3') {
    die(`[play] npm 11.21.3 is required beside Node 24.24.0; found ${npmVersion.stdout.trim() || 'unknown'}`);
  }
  const install = spawnSync(process.execPath, [npmCli, 'ci'], { cwd: frontendRoot, stdio: 'inherit' });
  if (install.status !== 0) {
    die('npm ci failed in frontend/. Install Node.js 24.24.0 (npm 11.21.3) and retry.', install.status || 1);
  }
}

let python;
try {
  python = resolveProjectPython();
  logPythonSelection(python);
} catch (error) {
  die(error instanceof Error ? error.message : String(error), 1);
}

assertPortFree(API_PORT);
assertPortFree(VITE_PORT);
ensureFrontendDeps();

const apiEnv = {
  ...process.env,
  DATABASE_URL: databaseUrl,
  DB_BOOTSTRAP: 'create_all',
  LLM_PROVIDER: 'fallback',
  APP_ENVIRONMENT: 'development',
  CORS_ORIGINS: `http://localhost:${VITE_PORT},http://127.0.0.1:${VITE_PORT},http://localhost:5174,http://127.0.0.1:5174`,
};

const api = spawn(
  python.path,
  ['-m', 'uvicorn', 'app.api:app', '--host', '127.0.0.1', '--port', String(API_PORT)],
  { cwd: repoRoot, env: apiEnv, stdio: 'inherit', windowsHide: false },
);
children.push(api);

const viteBin = join(frontendRoot, 'node_modules', 'vite', 'bin', 'vite.js');
const vite = spawn(
  process.execPath,
  [viteBin, '--host', '127.0.0.1', '--port', String(VITE_PORT), '--strictPort'],
  {
    cwd: frontendRoot,
    env: {
      ...process.env,
      VITE_API_URL: '/api',
      VITE_API_PROXY_TARGET: `http://127.0.0.1:${API_PORT}`,
    },
    stdio: 'inherit',
    windowsHide: false,
  },
);
children.push(vite);

api.once('error', err => die(`API failed to start: ${err.message}`, 1));
vite.once('error', err => die(`Vite failed to start: ${err.message}`, 1));

for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
  process.on(signal, () => shutdown(0));
}

console.info('');
console.info('══════════════════════════════════════════════════════════════');
console.info('  Doupě Draka — Chapter One (local browser play)');
console.info('══════════════════════════════════════════════════════════════');
console.info(`  Game URL: ${PLAY_URL}`);
console.info('  1) Create account → pick username + password (6+ characters)');
console.info('  2) Create your character → Human / Elf / Dwarf / Halfling + class');
console.info('  3) Play through Chapter One to the Bell Warden fight');
console.info('  Progress is saved in data/local-chapter-one.db');
console.info('  Press Ctrl+C in this window to stop the servers.');
console.info('══════════════════════════════════════════════════════════════');
console.info('');

await waitForUrl(API_HEALTH, 'API');
await waitForUrl(PLAY_URL, 'Mini App');
openBrowser(PLAY_URL);

api.once('exit', code => {
  if (code && code !== 0) console.error(`[play] API exited with code ${code}`);
  shutdown(code || 0);
});
vite.once('exit', code => {
  if (code && code !== 0) console.error(`[play] Vite exited with code ${code}`);
  shutdown(code || 0);
});
