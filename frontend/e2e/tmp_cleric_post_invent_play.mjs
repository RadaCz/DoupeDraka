/**
 * Cleric PulseBind — post-sting Invent your next move (Insight), overlay after.
 * Playwright ≠ Telegram WebView. Local :8000/:5173 + local-chapter-one.db.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = 'pulse_dec18_play';
const PASS = process.env.LOCAL_PLAY_PASSWORD || 'localplay9';
const CHARACTER_ID = 'a63126fa-e9fb-417e-b611-6d7d6c6dac18';
const EXPECT_INVENT_GP = 12;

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
  const chips = (c.scene_package?.interactions ?? []).map((i) => ({
    id: i.interaction_id,
    label: i.label,
  }));
  return {
    location: c.location,
    class: c.character_class,
    gold: c.gold,
    stung: Boolean(c.quest_flags?.waterway_ferry_rumormonger_stung),
    invent: Boolean(c.quest_flags?.waterway_brass_invent_scheme_done),
    wardenChip: chips.some((x) => /warden|report_warden/i.test(x.id)),
    objective: q.objective_label ?? null,
    hint: q.objective_hint ?? null,
    chips,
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

async function readOverviewBlock(page) {
  const link = page.getByRole('link', { name: /Overview|Home|Přehled/i }).first();
  if (await link.isVisible().catch(() => false)) {
    await link.click();
    await page.waitForTimeout(700);
  }
  const text = await page.locator('body').innerText();
  const m = text.match(/CURRENT OBJECTIVE[\s\S]{0,360}/i);
  return {
    hasInvent: /invent your next move/i.test(text),
    block: m ? m[0].replace(/\s+/g, ' ').trim() : '(no CURRENT OBJECTIVE)',
  };
}

async function submitAction(page, text) {
  await openPlayComposer(page);
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  await composer.click();
  await composer.fill('');
  await composer.pressSequentially(text, { delay: 5 });
  const send = page.getByRole('button', { name: /send action|odeslat akci/i });
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await send.click();
  const resp = await stream;
  if (resp.status() >= 500) throw new Error(`stream ${resp.status()} for "${text.slice(0, 60)}"`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(600);
  const raw = (await resp.body()).toString();
  return { raw, tail: raw.slice(-900) };
}

function turnEventsFromStream(raw) {
  const m = raw.match(/event: turn\s*data: (\{.*?\})\s*event:/s);
  if (!m) return [];
  try {
    const turn = JSON.parse(m[1]);
    return turn.events ?? [];
  } catch {
    return [];
  }
}

const login = await api('/auth/login', { method: 'POST', body: { username: USER, password: PASS } });
const token = login.access_token;
const startGold = (await fetchSnap(token)).gold;
let snap = await fetchSnap(token);
console.info('[api] start', snap);
if (snap.class !== 'cleric') throw new Error(`expected cleric, got ${snap.class}`);
if (!snap.stung) throw new Error('save not post-sting');
if (snap.invent) throw new Error('invent already done — use fresh post-sting save');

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

let overview = await readOverviewBlock(page);
console.info('[chromium] overview before invent', overview.block);
console.info('[chromium] overview has invent text', overview.hasInvent);

await openPlayComposer(page);
const playBefore = await page.locator('body').innerText();
console.info('[chromium] play has invent objective', /invent your next move/i.test(playBefore));

const inventText =
  'read the ferry grease trail and trace the brass chalk smugglers at Nib fence';
const inventStream = await submitAction(page, inventText);
const inventEvents = turnEventsFromStream(inventStream.raw);
console.info('[chromium] invent turn events', inventEvents.slice(0, 4));
console.info('[chromium] invent stream tail', inventStream.tail.replace(/\s+/g, ' ').slice(-520));

snap = await fetchSnap(token);
console.info('[api] after invent', {
  invent: snap.invent,
  gold: snap.gold,
  goldDelta: snap.gold - startGold,
  objective: snap.objective,
  hint: snap.hint?.slice(0, 120),
});

overview = await readOverviewBlock(page);
console.info('[chromium] overview after invent', overview.block);

let secondIntentNote = '(skipped — not needed)';
if (overview.hasInvent) {
  const secondText = 'search the river crossing for leftover brass buyers';
  const secondStream = await submitAction(page, secondText);
  const offlineFiller = /takes it without wasted words|slips away from you/i.test(secondStream.raw);
  const failForward = /Underground River/i.test(secondStream.raw) && /Travel to the Underground River/i.test(secondStream.raw);
  secondIntentNote = offlineFiller
    ? `dead-end narration: ${secondStream.tail.replace(/\s+/g, ' ').slice(-200)}`
    : failForward
      ? `fail-forward travel hint: ${secondStream.tail.replace(/\s+/g, ' ').slice(-220)}`
      : `resolved (skill/mechanical): ${secondStream.tail.replace(/\s+/g, ' ').slice(-220)}`;
  console.info('[chromium] second intent', secondIntentNote);
  overview = await readOverviewBlock(page);
  console.info('[chromium] overview after second', overview.block);
}

await browser.close();

const failures = [];
const inventJournal = inventEvents.join('\n');
if (!/Insight check/i.test(inventJournal) && !/Insight check/i.test(inventStream.raw)) {
  failures.push(`expected Insight check in turn events: ${inventJournal.slice(-200)}`);
}
if (!/waterway_brass_invent_scheme/i.test(inventStream.raw)) {
  failures.push('missing waterway_brass_invent_scheme challenge in stream');
}
if (/slips away from you/i.test(inventStream.raw) && !/Insight check/i.test(inventJournal)) {
  failures.push('invent fell through to offline narration without mechanic line');
}
if (!snap.invent) failures.push('waterway_brass_invent_scheme_done flag false');
if (snap.gold - startGold !== EXPECT_INVENT_GP) {
  failures.push(`gold delta ${snap.gold - startGold}, expected ${EXPECT_INVENT_GP} once`);
}
if (snap.objective !== 'Invent your next move') {
  failures.push(`unexpected objective after invent: ${snap.objective}`);
}
if (snap.wardenChip) failures.push('stale warden report chip visible during invent beat');

if (failures.length) {
  console.error('[cleric-invent] FAIL', failures);
  process.exit(1);
}
console.info('[cleric-invent] PASS — Insight invent; flag set; gold once; overlay still Invent your next move');
console.info('[cleric-invent] second-intent', secondIntentNote);