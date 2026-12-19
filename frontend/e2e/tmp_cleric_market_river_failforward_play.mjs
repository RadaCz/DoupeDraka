/**
 * Cleric PulseBind — river brass intent at Market must fail-forward (travel hint), not offline filler.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = 'pulse_dec18_play';
const PASS = process.env.LOCAL_PLAY_PASSWORD || 'localplay9';
const CHARACTER_ID = 'a63126fa-e9fb-417e-b611-6d7d6c6dac18';

async function api(path, { method = 'GET', token, body } = {}) {
  const res = await fetch(`${API}${path}`, {
    method,
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(body ? { 'Content-Type': 'application/json' } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`${method} ${path} ${res.status}: ${text.slice(0, 400)}`);
  return JSON.parse(text);
}

async function openPlayComposer(page) {
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  if (await composer.isVisible().catch(() => false)) return;
  const continueBtn = page.getByRole('button', { name: /continue adventure|pokračovat/i });
  if (await continueBtn.isVisible().catch(() => false)) {
    await continueBtn.click();
  } else {
    await page
      .getByRole('navigation', { name: /Main navigation|Hlavní navigace/i })
      .getByRole('button', { name: /^Adventure$|^Play$|^Hra$|^Dobrodružství$/i })
      .click({ timeout: 15_000 });
  }
  await composer.waitFor({ state: 'visible', timeout: 90_000 });
}

async function submitAction(page, text) {
  await openPlayComposer(page);
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await composer.fill(text);
  await page.getByRole('button', { name: /send action|odeslat akci/i }).click();
  const resp = await stream;
  const raw = (await resp.body()).toString();
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(600);
  return raw;
}

const login = await api('/auth/login', { method: 'POST', body: { username: USER, password: PASS } });
const token = login.access_token;
const c = await api(`/characters/${CHARACTER_ID}`, { token });
if (!/goblin market/i.test(c.location)) {
  console.error('[failforward] ABORT — expected Market, got', c.location);
  process.exit(2);
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
await page.addInitScript(
  ({ token: t, characterId }) => {
    sessionStorage.setItem('dd_browser_session_token', t);
    localStorage.setItem('active_character_id', characterId);
    localStorage.setItem('app_locale', 'en');
  },
  { token, characterId: CHARACTER_ID },
);
await page.goto(UI, { waitUntil: 'domcontentloaded', timeout: 60_000 });
await page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i }).waitFor({
  timeout: 90_000,
});
const raw = await submitAction(page, 'search the river crossing for leftover brass buyers');
const body = await page.locator('body').innerText();
await browser.close();

const ok =
  /Underground River/i.test(raw) &&
  /Travel to the Underground River/i.test(raw) &&
  !/takes it without wasted words/i.test(raw);
console.info('[failforward] stream ok', ok);
console.info('[failforward] body has travel hint', /Travel to the Underground River/i.test(body));
process.exit(ok ? 0 : 1);