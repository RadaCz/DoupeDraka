/**
 * Forgotten Crypt: verify on-site objective copy, optional fight chip, one study beat.
 * STOP before bind/silence/fight resolution paths. Playwright ≠ WebView.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = process.env.LITE_BELL_USER || 'litefresh_xtw32t7';
const PASS = process.env.LOCAL_PLAY_PASSWORD || 'localplay9';
const CHARACTER_ID =
  process.env.LITE_BELL_CHARACTER_ID || '67a196df-9af1-4a9e-86fe-a608c2831b52';
const STUDY_ID = 'crypt.study_echo_ward';

const HOLES = [];
const REPORT = {};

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

async function snapState(token, label) {
  const char = await api(`/characters/${CHARACTER_ID}`, { token });
  const scene = char.scene_package || {};
  const qc = scene.quest_context || {};
  const flags = char.quest_flags || {};
  return {
    label,
    location: char.location,
    objective: qc.objective_label || '',
    hint: qc.objective_hint || '',
    step: qc.main_quest_step_id || '',
    in_combat: !!char.in_combat,
    flags: {
      echo_ward_quest_accepted: !!flags.echo_ward_quest_accepted,
      echo_ward_studied: !!flags.echo_ward_studied,
      echo_ward_study_failed: !!flags.echo_ward_study_failed,
      echo_ward_trap_disarmed: !!flags.echo_ward_trap_disarmed,
      echo_ward_complete: !!flags.echo_ward_complete,
    },
    chipIds: (scene.interactions ?? []).map((i) => i.interaction_id),
  };
}

async function readObjective(page) {
  const hint = await page.getByTestId('play-situation-objective-hint').innerText().catch(() => '');
  const overview = await page.getByTestId('overview-objective').innerText().catch(() => '');
  const label = await page.locator('.play-situation-objective-label').innerText().catch(() => '');
  return { hint: hint.trim(), overview: overview.trim(), playLabel: label.trim() };
}

async function listDomChipIds(page) {
  const chips = page.locator('button[data-interaction-id]');
  const n = await chips.count();
  const out = [];
  for (let i = 0; i < n; i += 1) {
    const el = chips.nth(i);
    if (await el.isVisible().catch(() => false)) {
      out.push(await el.getAttribute('data-interaction-id'));
    }
  }
  return out;
}

async function streamClick(page, locator) {
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 180_000 },
  );
  await locator.click();
  const resp = await stream;
  if (resp.status() >= 500) HOLES.push(`HTTP ${resp.status()} on stream`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 180_000,
  });
  await page.waitForTimeout(800);
}

async function openPlay(page) {
  await page.getByRole('navigation').getByRole('button', { name: /^Adventure$|^Play$|^Hra$|^Dobrodružství$/i }).click();
  await page.getByRole('button', { name: /continue adventure|pokračovat v dobrodružství/i }).click().catch(() => undefined);
  await page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i }).waitFor({ state: 'visible', timeout: 90_000 });
}

const token = await api('/auth/login', { method: 'POST', body: { username: USER, password: PASS } }).then(
  (j) => j.access_token,
);

REPORT.before = await snapState(token, 'before');
console.info('[crypt-study] BEFORE', JSON.stringify(REPORT.before, null, 2));

if (!/Forgotten Crypt|Zapomenut/i.test(REPORT.before.location ?? '')) {
  HOLES.push(`hero not at Forgotten Crypt (${REPORT.before.location})`);
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
await page.addInitScript(
  ({ tok, cid }) => {
    sessionStorage.setItem('dd_browser_session_token', tok);
    localStorage.setItem('active_character_id', cid);
    localStorage.setItem('app_locale', 'en');
  },
  { tok: token, cid: CHARACTER_ID },
);
await page.goto(UI, { waitUntil: 'domcontentloaded', timeout: 60_000 });
await openPlay(page);

REPORT.uiPlayBefore = await readObjective(page);
if (/travel to the forgotten crypt/i.test(REPORT.uiPlayBefore.hint)) {
  HOLES.push('Play objective hint still says travel while on-site');
}
if (/travel to the forgotten crypt/i.test(REPORT.before.hint)) {
  HOLES.push('API objective_hint still says travel while on-site');
}

await page.getByRole('navigation').getByRole('button', { name: /^Overview$|^Přehled$/i }).click();
await page.waitForTimeout(400);
REPORT.uiOverviewBefore = await readObjective(page);
if (/travel to the forgotten crypt/i.test(REPORT.uiOverviewBefore.overview)) {
  HOLES.push('Overview objective still says travel while on-site');
}
await page.getByRole('navigation').getByRole('button', { name: /^Adventure$|^Play$|^Hra$|^Dobrodružství$/i }).click();

REPORT.domBefore = await listDomChipIds(page);
REPORT.fightVisibleBefore = REPORT.domBefore.includes('crypt.fight_echo_ward');
REPORT.studyVisibleBefore = REPORT.domBefore.includes(STUDY_ID);

if (!REPORT.before.chipIds.includes(STUDY_ID)) {
  HOLES.push('study chip missing from API');
} else if (!REPORT.studyVisibleBefore) {
  HOLES.push('study chip not visible on Play row');
}

if (HOLES.length === 0 && REPORT.before.flags.echo_ward_studied) {
  REPORT.skippedStudy = 'already studied';
} else if (HOLES.length === 0) {
  const study = page.locator(`[data-interaction-id="${STUDY_ID}"]`).first();
  await streamClick(page, study);
  REPORT.afterStudy = await snapState(token, 'after-study');
  REPORT.domAfter = await listDomChipIds(page);
  REPORT.uiPlayAfter = await readObjective(page);
  console.info('[crypt-study] AFTER STUDY', JSON.stringify(REPORT.afterStudy, null, 2));
  if (!REPORT.afterStudy.flags.echo_ward_studied && !REPORT.afterStudy.flags.echo_ward_study_failed) {
    HOLES.push('study beat did not set echo_ward_studied or echo_ward_study_failed');
  }
  if (REPORT.afterStudy.in_combat) {
    HOLES.push('unexpected combat after study only');
  }
  if (REPORT.domAfter.includes(STUDY_ID) && REPORT.afterStudy.flags.echo_ward_studied) {
    HOLES.push('study chip still visible after success');
  }
}

await browser.close();
console.info('\n=== CRYPT STUDY REPORT ===');
console.info(JSON.stringify(REPORT, null, 2));
console.info('holes', HOLES.length ? HOLES : ['none']);
process.exit(HOLES.length ? 1 : 0);