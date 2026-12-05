/**
 * Visual proof for Adventure Scene Context using the real React preview page.
 * Not part of CI. Usage (with vite already running on :5173, or this starts it):
 *   node scripts/capture-scene-context.mjs
 */
import { chromium } from '@playwright/test';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const outDir = path.resolve(root, '../docs/pr-screenshots/scene-context');
fs.mkdirSync(outDir, { recursive: true });

const fixtures = ['cellar-open-intent', 'cellar-after-turn', 'shrine-caldus', 'market-nib', 'cellar-reload'];
const widths = [320, 375, 430];
const port = 5179;
const base = `http://127.0.0.1:${port}/scene-context-preview.html`;

function wait(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function waitForServer(url, attempts = 40) {
  for (let i = 0; i < attempts; i += 1) {
    try {
      const res = await fetch(url);
      if (res.ok || res.status === 404) return;
    } catch {
      // retry
    }
    await wait(250);
  }
  throw new Error(`Vite preview did not start: ${url}`);
}

const vite = spawn(
  process.platform === 'win32' ? 'npx.cmd' : 'npx',
  ['vite', '--host', '127.0.0.1', '--port', String(port), '--strictPort'],
  { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], shell: process.platform === 'win32' },
);

let viteLog = '';
vite.stdout.on('data', chunk => { viteLog += chunk.toString(); });
vite.stderr.on('data', chunk => { viteLog += chunk.toString(); });

try {
  await waitForServer(`${base}?fixture=cellar-after-turn`);
  const browser = await chromium.launch();
  for (const fixture of fixtures) {
    for (const width of widths) {
      const page = await browser.newPage({
        viewport: { width, height: 780, deviceScaleFactor: 2 },
      });
      await page.goto(`${base}?fixture=${fixture}`, { waitUntil: 'networkidle' });
      await page.waitForSelector('[data-testid="adventure-scene-context"]');
      // Expand story scenes for detail proof; keep cellar-reload collapsed (post-reload compact).
      if (fixture !== 'cellar-reload') {
        const toggle = page.getByRole('button', { name: /Zobrazit scénu|Show scene/i });
        if (await toggle.count()) await toggle.click();
        await page.waitForSelector('.adventure-scene-body');
      }
      const file = path.join(outDir, `${fixture}-${width}px.png`);
      await page.locator('.adventure-screen').screenshot({ path: file });
      console.log('wrote', path.relative(root, file));
      await page.close();
    }
  }
  await browser.close();
} finally {
  vite.kill('SIGTERM');
}

if (viteLog.includes('error')) {
  console.error(viteLog.slice(-2000));
}
console.log('done', outDir);
