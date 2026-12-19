/**
 * Cleric PulseBind — travel to Mara (no typing) + pilgrim-fear chip (Chromium).
 * Playwright ≠ Telegram WebView.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = 'blindtest_dec18';
const PASS = process.env.LOCAL_PLAY_PASSWORD || 'localplay9';
const CHARACTER_ID = 'e03a0739-7948-4325-97f1-e878a4c36693';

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

async function fetchSnap(token) {
  const c = await api(`/characters/${CHARACTER_ID}`, { token });
  const q = c.scene_package?.quest_context ?? {};
  const qf = c.quest_flags ?? {};
  return {
    location: c.location,
    invent: qf.waterway_brass_invent_scheme_done,
    sting: qf.waterway_ferry_rumormonger_stung,
    objective: q.objective_label ?? null,
  };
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

async function listChips(page) {
  const chips = page.locator('button[data-interaction-id]');
  const n = await chips.count();
  const out = [];
  for (let i = 0; i < n; i += 1) {
    const el = chips.nth(i);
    out.push({
      id: await el.getAttribute('data-interaction-id'),
      label: (await el.innerText()).trim().slice(0, 100),
    });
  }
  return out;
}

async function clickChip(page, interactionId) {
  const chipBtn = page.locator(`button[data-interaction-id="${interactionId}"]`).first();
  await chipBtn.waitFor({ state: 'visible', timeout: 30_000 });
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await chipBtn.click();
  const resp = await stream;
  if (resp.status() >= 500) throw new Error(`stream ${resp.status()} for chip ${interactionId}`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(800);
}

async function openMapTravel(page, destPattern) {
  await openPlayComposer(page);
  const mapBtn = page.getByRole('button', { name: /^Travel$|^Cestovat$/i }).first();
  if (!(await mapBtn.isVisible().catch(() => false))) return false;
  await mapBtn.click();
  const dest = page.getByRole('button', { name: destPattern }).first();
  if (!(await dest.isVisible({ timeout: 12_000 }).catch(() => false))) return false;
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await dest.click();
  const setOut = page.getByRole('button', { name: /Set out|Vydat se|Vyrazit/i });
  if (await setOut.isVisible({ timeout: 5_000 }).catch(() => false)) {
    await setOut.click();
  }
  const resp = await stream;
  if (resp.status() >= 500) throw new Error(`stream ${resp.status()} for map travel`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(800);
  return true;
}

async function travelToCorridor(page, token) {
  let snap = await fetchSnap(token);
  if (snap.location.includes('Corridor')) return snap;
  await openPlayComposer(page);
  let chips = await listChips(page);
  for (const id of ['travel.to_sunken_corridor', 'travel.to_the_sunken_corridor']) {
    const hit = chips.find((c) => c.id === id);
    if (hit) {
      await clickChip(page, id);
      snap = await fetchSnap(token);
      if (snap.location.includes('Corridor')) return snap;
      chips = await listChips(page);
    }
  }
  if (await openMapTravel(page, /Sunken Corridor|Potopená chodba/i)) {
    snap = await fetchSnap(token);
    if (snap.location.includes('Corridor')) return snap;
  }
  const labelHop = chips.find((c) => /corridor|chodba/i.test(c.label));
  if (labelHop) {
    await clickChip(page, labelHop.id);
    snap = await fetchSnap(token);
  }
  return snap;
}

const login = await api('/auth/login', { method: 'POST', body: { username: USER, password: PASS } });
const token = login.access_token;
const start = await fetchSnap(token);
console.info('[mara-fear] api start', start);
if (!start.sting || !start.invent) {
  console.error('[mara-fear] save missing post-invent prerequisites');
  process.exitCode = 2;
  process.exit(2);
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });

await page.addInitScript(
  ({ token, characterId }) => {
    sessionStorage.setItem('dd_browser_session_token', token);
    localStorage.setItem('active_character_id', characterId);
    localStorage.setItem('app_locale', 'en');
  },
  { token, characterId: CHARACTER_ID },
);

await page.goto(UI, { waitUntil: 'domcontentloaded', timeout: 60_000 });
await page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i }).waitFor({
  timeout: 90_000,
});

let snap = await travelToCorridor(page, token);
console.info('[mara-fear] at', snap.location);

await openPlayComposer(page);
const chips = await listChips(page);
const fearChip = chips.find((c) => c.id === 'corridor.ask_mara_pilgrims_fear');
if (!fearChip) {
  console.error('[mara-fear] HOLE — no corridor.ask_mara_pilgrims_fear');
  for (const ch of chips) console.info('  ', ch.id, '|', ch.label);
  await browser.close();
  process.exitCode = 3;
  process.exit(3);
}

await clickChip(page, 'corridor.ask_mara_pilgrims_fear');
const tail = (await page.locator('body').innerText()).slice(-600).replace(/\s+/g, ' ');
console.info('[mara-fear] tail', tail);

const ok =
  /Mara names what pilgrims still fear|empty ferry chains/i.test(tail) &&
  !/does not go as planned/i.test(tail);

await browser.close();
if (!ok) {
  console.error('[mara-fear] FAIL — generic filler or missing resolution');
  process.exitCode = 4;
} else {
  console.info('[mara-fear] PASS — chip resolves pilgrim fear');
}