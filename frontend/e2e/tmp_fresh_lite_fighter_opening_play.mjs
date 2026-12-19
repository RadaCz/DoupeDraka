/**
 * Fresh Lite Fighter — cellar → corridor → shrine Caldus/bell opening beat.
 * Chip + alternate phrasing + unexpected free-text where it matters. Playwright ≠ WebView.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = `litefresh_${Date.now().toString(36).slice(-7)}`;
const PASS = 'localplay9';
const HOLES = [];
const travelNotes = { shrine: 'not tested', market: 'not tested', method: null, mapFallback: false };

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

async function registerAndLogin() {
  const cred = { username: USER, password: PASS };
  try {
    await api('/auth/register', { method: 'POST', body: cred });
  } catch (err) {
    if (!/409|already/i.test(String(err))) throw err;
  }
  const login = await api('/auth/login', { method: 'POST', body: cred });
  return login.access_token;
}

async function streamSubmit(page, { chip, text }) {
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  if (chip) {
    await chip.click();
  } else {
    const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
    await composer.fill(text);
    await composer.press('Enter');
  }
  const resp = await stream;
  const status = resp.status();
  const bodyPreview = status >= 400 ? (await resp.text()).slice(0, 200) : '';
  if (status >= 500) HOLES.push(`HTTP ${status} on stream: ${bodyPreview}`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  return status;
}

function chipList(page) {
  return page.evaluate(() =>
    Array.from(document.querySelectorAll('[data-interaction-id]')).map((el) => ({
      id: el.getAttribute('data-interaction-id'),
      label: el.textContent?.replace(/\s+/g, ' ').trim().slice(0, 120),
    })),
  );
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

async function listDomChips(page) {
  const chips = page.locator('button[data-interaction-id]');
  const n = await chips.count();
  const out = [];
  for (let i = 0; i < n; i += 1) {
    const el = chips.nth(i);
    out.push({
      id: await el.getAttribute('data-interaction-id'),
      label: (await el.innerText()).trim().slice(0, 120),
      action: await el.getAttribute('data-action'),
    });
  }
  return out;
}

async function clickTravelChip(page, travelChip) {
  const id = travelChip.id;
  const action = travelChip.action ?? 'travel to The Shrine of the Forgotten';
  const chipBtn = page.locator(`button[data-interaction-id="${id}"]`).first();
  const questBtn = page
    .locator(`button[data-interaction-id^="quest-travel-"][data-action="${action}"]`)
    .first();
  const byAction = page.locator(`button[data-action="${action}"]`).first();
  const target = (await chipBtn.isVisible().catch(() => false))
    ? chipBtn
    : (await questBtn.isVisible().catch(() => false))
      ? questBtn
      : (await byAction.isVisible().catch(() => false))
        ? byAction
        : null;
  if (!target) return false;
  await streamSubmit(page, { chip: target });
  return true;
}

async function openMapTravelToShrine(page) {
  await openPlayComposer(page);
  const mapChip = page.locator('button[data-interaction-id="travel"]');
  const mapBtn = (await mapChip.isVisible().catch(() => false))
    ? mapChip
    : page.getByRole('button', { name: /^Travel$|^Cestovat$/i }).first();
  if (!(await mapBtn.isVisible().catch(() => false))) return false;
  await mapBtn.click();
  await page.getByTestId('map-fantasy-screen').waitFor({ state: 'visible', timeout: 15_000 }).catch(() => undefined);
  const dest = page
    .getByRole('button', { name: /Shrine of the Forgotten|shrine|Svatyni zapomenutých/i })
    .first();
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
  if (resp.status() >= 500) HOLES.push(`map travel stream ${resp.status()}`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  return resp.status() < 500;
}

async function travelToShrineNoTyping(page, token, characterId) {
  for (let hop = 0; hop < 4; hop += 1) {
    const state = await snapState(token, characterId);
    if (/shrine of the forgotten/i.test(state.location)) {
      travelNotes.shrine = travelNotes.method ? 'PASS' : 'PASS (already at shrine)';
      return state;
    }
    await openPlayComposer(page);
    const dom = await listDomChips(page);
    console.info('[play] travel hop', hop, 'dom chips', dom.map((c) => c.id).join(', '));
    const travelChip =
      dom.find((c) => c.id === 'travel.to_shrine_of_the_forgotten') ||
      dom.find((c) => c.id?.startsWith('quest-travel-') && /shrine/i.test(c.action ?? '')) ||
      dom.find((c) => (c.action ?? '').toLowerCase().startsWith('travel to the shrine')) ||
      dom.find((c) => c.id?.startsWith('quest-travel-'));

    let moved = false;
    if (travelChip) {
      moved = await clickTravelChip(page, travelChip);
      if (moved) travelNotes.method = `chip:${travelChip.id}`;
    }
    if (!moved) {
      travelNotes.mapFallback = true;
      moved = await openMapTravelToShrine(page);
      if (moved) travelNotes.method = 'map:Shrine';
    }
    if (!moved) {
      travelNotes.shrine = 'FAIL';
      HOLES.push(`no click travel to shrine on hop ${hop} at ${state.location}; chips=${dom.map((d) => d.id).join('|')}`);
      return state;
    }
  }
  return snapState(token, characterId);
}

async function snapState(token, characterId) {
  const char = await api(`/characters/${characterId}`, { token });
  const scene = char.scene_package || {};
  const chips = (scene.interactions ?? []).map((i) => ({
    id: i.interaction_id,
    label: i.label,
    action: i.suggested_action_text,
  }));
  return {
    location: char.location,
    objective: scene.quest_context?.objective_label || scene.objective_label || '',
    hint: scene.quest_context?.objective_hint || scene.objective_hint || '',
    flags: char.quest_flags || {},
    journalLen: (char.journal_events || []).length,
    inCombat: Boolean(char.in_combat),
    chips,
    gold: char.gold,
  };
}

function pickTravelHop(snap, dom) {
  const pool = [...dom, ...snap.chips];
  const market = pool.find((c) => /travel to the goblin market/i.test(c.action ?? ''));
  if (market) return market;
  const shrine = pool.find(
    (c) =>
      c.id === 'travel.to_shrine_of_the_forgotten' ||
      /travel to the shrine of the forgotten/i.test(c.action ?? ''),
  );
  if (shrine && !/shrine of the forgotten/i.test(snap.location)) return shrine;
  const river = pool.find(
    (c) =>
      c.id === 'travel.to_underground_river' ||
      /travel to the underground river/i.test(c.action ?? ''),
  );
  if (river && !/underground river/i.test(snap.location)) return river;
  const corridor = pool.find(
    (c) =>
      c.id === 'travel.to_sunken_corridor' ||
      /travel to the sunken corridor/i.test(c.action ?? ''),
  );
  if (corridor && !/sunken corridor/i.test(snap.location)) return corridor;
  return (
    pool.find((c) => c.id?.startsWith('quest-travel-')) ??
    pool.find((c) => (c.action ?? '').toLowerCase().startsWith('travel to')) ??
    null
  );
}

async function clickChipDom(page, interactionId, fallbackAction) {
  const chipBtn = page.locator(`button[data-interaction-id="${interactionId}"]`).first();
  const questBtn = page
    .locator(
      `button[data-interaction-id^="quest-travel-"][data-action="${fallbackAction ?? ''}"]`,
    )
    .first();
  const byAction = page.locator(`button[data-action="${fallbackAction ?? ''}"]`).first();
  const target = (await chipBtn.isVisible().catch(() => false))
    ? chipBtn
    : (await questBtn.isVisible().catch(() => false))
      ? questBtn
      : (await byAction.isVisible().catch(() => false))
        ? byAction
        : null;
  if (!target) return false;
  await streamSubmit(page, { chip: target });
  await page.waitForTimeout(800);
  return true;
}

async function openMapTravel(page, destPattern) {
  await openPlayComposer(page);
  const mapChip = page.locator('button[data-interaction-id="travel"]');
  const mapBtn = (await mapChip.isVisible().catch(() => false))
    ? mapChip
    : page.getByRole('button', { name: /^Travel$|^Cestovat$/i }).first();
  if (!(await mapBtn.isVisible().catch(() => false))) return false;
  await mapBtn.click();
  await page
    .getByTestId('map-fantasy-screen')
    .waitFor({ state: 'visible', timeout: 15_000 })
    .catch(() => undefined);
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
  if (resp.status() >= 500) HOLES.push(`map travel stream ${resp.status()}`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(800);
  return resp.status() < 500;
}

async function travelToMarketNoTyping(page, token, characterId) {
  for (let hop = 0; hop < 12; hop += 1) {
    const snap = await snapState(token, characterId);
    if (/goblin market/i.test(snap.location)) {
      travelNotes.market = travelNotes.method ? 'PASS' : 'PASS (already at market)';
      return snap;
    }
    if (snap.inCombat) {
      HOLES.push('entered combat before reaching market');
      return snap;
    }
    await openPlayComposer(page);
    const dom = await listDomChips(page);
    console.info('[play] market hop', hop, snap.location, dom.map((c) => c.id).join(', '));
    const travelChip = pickTravelHop(snap, dom);
    let moved = false;
    if (travelChip?.id) {
      moved = await clickChipDom(
        page,
        travelChip.id,
        travelChip.action ?? travelChip.label ?? 'travel',
      );
      if (moved) travelNotes.method = `chip:${travelChip.id}`;
    }
    if (!moved) {
      travelNotes.mapFallback = true;
      const loc = snap.location;
      const mapDest = /underground river/i.test(loc)
        ? /Sunken Corridor|Zatopená chodba/i
        : /sunken corridor/i.test(loc)
          ? /Shrine of the Forgotten|Forgotten/i
          : /shrine/i.test(loc)
            ? /Goblin Market|Tržiště|Goblin/i
            : /Goblin Market|Tržiště|Goblin/i;
      moved = await openMapTravel(page, mapDest);
      if (moved) travelNotes.method = `map:${String(mapDest)}`;
    }
    if (!moved) {
      travelNotes.market = 'FAIL';
      HOLES.push(
        `no click travel to market on hop ${hop} at ${snap.location}; chips=${dom.map((d) => d.id).join('|')}`,
      );
      return snap;
    }
  }
  return snapState(token, characterId);
}

const token = await registerAndLogin();
console.info('[play] browser account', USER);

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });

await page.addInitScript((tok) => {
  sessionStorage.setItem('dd_browser_session_token', tok);
  localStorage.setItem('app_locale', 'en');
}, token);

await page.goto(UI, { waitUntil: 'domcontentloaded', timeout: 60_000 });

// Character wizard — Lite Fighter
const createHero = page.getByRole('button', { name: /create your character|vytvořit postavu/i });
await createHero.waitFor({ state: 'visible', timeout: 90_000 });
const liteHint = page.locator('.home-lite-hint, .mana-card-lite-hint');
if (await liteHint.isVisible().catch(() => false)) {
  console.info('[play] lite hint visible on home (no hero yet)');
}
await createHero.click();
await page.waitForTimeout(800);
const stepBtn = /step-by-step wizard|průvodce krok za krokem/i;
const contBtn = /^Continue$|^Pokračovat$/i;
const enterBtn = /enter the adventure|vstoupit do dobrodružství|vstoupit/i;
await page.locator('button').filter({ hasText: stepBtn }).first().click();
const pick = async (label) => {
  const re = new RegExp(`^${label}(?=$|\\s|·)`, 'i');
  await page.getByRole('button', { name: re }).click();
};
await pick('Human');
await page.getByRole('button', { name: contBtn }).click();
await pick('Fighter');
await page.getByRole('button', { name: contBtn }).click();
await pick('Folk Hero');
for (let i = 0; i < 4; i += 1) {
  const dueling = page.getByRole('button', { name: /Dueling|Souboj/i });
  if (await dueling.isVisible().catch(() => false)) await dueling.click();
  await page.getByRole('button', { name: contBtn }).click();
}
await page.getByLabel(/character name|jméno postavy/i).fill('Lite Fresh Finn');
await page.getByRole('button', { name: contBtn }).click();
await page.getByRole('heading', { name: /meet your adventurer|tvůj hrdina|poznej svého/i }).waitFor({ timeout: 30_000 });
await page.getByRole('button', { name: enterBtn }).click();
await page.getByRole('heading', { name: /whispering cellar|šeptající sklep/i }).waitFor({ timeout: 60_000 });

await page.getByRole('navigation').getByRole('button', { name: /^Overview$|^Přehled$/i }).click();
const h1 = await page.getByRole('heading', { level: 1 }).innerText().catch(() => '(no h1)');
console.info('[play] fresh overview h1:', h1);
if (!/adventure begins/i.test(h1)) {
  HOLES.push(`Expected fresh "adventure begins" on overview, got: ${h1}`);
}

let characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
for (let i = 0; i < 20 && !characterId; i += 1) {
  await page.waitForTimeout(400);
  characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
}
if (!characterId) HOLES.push('active_character_id never set after creation');
if (!characterId) {
  await browser.close();
  console.info('holes', HOLES);
  process.exit(1);
}
let state = await snapState(token, characterId);
console.info('[play] start', state);

// Adventure tab
const advNav = page.getByRole('navigation').getByRole('button', { name: /^Adventure$|^Play$|^Hra$|^Dobrodružství$/i });
await advNav.click();
await page.getByRole('button', { name: /continue adventure|pokračovat v dobrodružství/i }).click().catch(() => undefined);
await page.getByRole('heading', { name: /Cellar|Sklep/i }).waitFor({ timeout: 60_000 });

// Obvious: inspect chip
const inspect = page.locator('[data-interaction-id="cellar.inspect_panel"]');
if (!(await inspect.isVisible().catch(() => false))) {
  HOLES.push('cellar.inspect_panel chip missing on fresh cellar');
} else {
  await streamSubmit(page, { chip: inspect });
}
state = await snapState(token, characterId);
console.info('[play] after inspect', state);
if (!state.flags.cellar_panel_marked && !state.journalLen) {
  HOLES.push('inspect panel did not mark panel or journal empty');
}

// Alternate phrasing: free-text force (fighter may also have panel_force chip)
const forceChip = page.locator('[data-interaction-id="cellar.panel_force"]');
if (await forceChip.isVisible().catch(() => false)) {
  await streamSubmit(page, { chip: forceChip });
} else {
  await streamSubmit(page, { text: 'wrench the loose stone panel with my shield' });
}
state = await snapState(token, characterId);
console.info('[play] after panel open', state);
// Travel corridor — quest-travel chip or passage chip (panel may stay sealed on failed Athletics)
const corridorChip = page.locator('[data-interaction-id="cellar.passage_to_corridor"]');
const questCorridor = page.locator('button[data-interaction-id^="quest-travel-"][data-action*="Sunken Corridor"]');
if (await corridorChip.isVisible().catch(() => false)) {
  await streamSubmit(page, { chip: corridorChip });
} else if (await questCorridor.isVisible().catch(() => false)) {
  await streamSubmit(page, { chip: questCorridor.first() });
} else {
  await streamSubmit(page, { chip: page.locator('[data-interaction-id="travel.to_sunken_corridor"]').first() });
}
for (let i = 0; i < 15; i += 1) {
  state = await snapState(token, characterId);
  if (/sunken corridor/i.test(state.location)) break;
  await page.waitForTimeout(500);
}
console.info('[play] corridor arrival', state);
let chips = await chipList(page);
console.info('[play] corridor chips', chips.map((c) => c.id).join(', '));

if (!/sunken corridor/i.test(state.location)) {
  HOLES.push(`not in corridor after travel: ${state.location}`);
}

const objectiveUi = await page
  .getByTestId('adventure-scene-objective')
  .innerText()
  .catch(() => '');
if (objectiveUi?.trim()) {
  console.info('[play] objective UI:', objectiveUi.slice(0, 120));
}

const genericMara = chips.filter((c) => c.id === 'corridor.talk_mara');
if (genericMara.length && chips.length < 4) {
  HOLES.push(`corridor feels thin: mostly generic talk_mara + ${chips.length} chips`);
}

// Obvious: study brass token
const brass = page.locator('[data-interaction-id="corridor.inspect_brass_token"]');
if (await brass.isVisible().catch(() => false)) {
  await streamSubmit(page, { chip: brass });
} else {
  HOLES.push('corridor.inspect_brass_token missing fresh');
}
state = await snapState(token, characterId);
chips = await chipList(page);
console.info('[play] after brass', state, chips.map((c) => c.id).join(', '));

// Travel to shrine — chip or Map/Travel only (no typing)
state = await travelToShrineNoTyping(page, token, characterId);
console.info('[play] shrine arrival', state, 'travelNotes', travelNotes);
if (!/shrine of the forgotten/i.test(state.location)) {
  HOLES.push(`failed to reach shrine without typing: ${state.location}`);
}

const caldusChip = page.locator('[data-interaction-id="shrine.talk_caldus_bell"]');
chips = await chipList(page);
console.info('[play] shrine chips', chips.map((c) => c.id).join(', '));

if (!(await caldusChip.isVisible().catch(() => false))) {
  const genericCaldus = chips.filter((c) => /talk|caldus/i.test(c.label || ''));
  HOLES.push(`shrine.talk_caldus_bell missing; generic: ${JSON.stringify(genericCaldus)}`);
} else {
  await streamSubmit(page, { chip: caldusChip });
}
state = await snapState(token, characterId);
console.info('[play] after bell quest', state);
if (!state.flags.bell_quest_accepted) {
  HOLES.push('bell_quest_accepted not set after Caldus bell talk');
}

// Reload home — should be welcome back now
await page.getByRole('navigation').getByRole('button', { name: /^More$|^Více$|^Overview$|^Přehled$/i }).first().click().catch(() => undefined);
await page.getByRole('button', { name: /^Overview$|^Přehled$/i }).click().catch(async () => {
  await page.getByRole('navigation').getByRole('button', { name: /^Overview$|^Přehled$/i }).click();
});
await page.waitForTimeout(800);
const h1b = await page.getByRole('heading', { level: 1 }).innerText().catch(() => '');
console.info('[play] overview after bell h1:', h1b);
if (!/welcome back/i.test(h1b)) {
  HOLES.push(`expected Welcome back after progress, got: ${h1b}`);
}

// Second session beat: market + Nib (chips only for travel)
await advNav.click();
await page.getByRole('button', { name: /continue adventure|pokračovat v dobrodružství/i }).click().catch(() => undefined);
await openPlayComposer(page);

state = await travelToMarketNoTyping(page, token, characterId);
console.info('[play] market arrival', state, 'travelNotes', travelNotes);
if (!/goblin market/i.test(state.location)) {
  HOLES.push(`failed to reach market without typing: ${state.location}`);
} else {
  chips = await chipList(page);
  console.info('[play] market chips', chips.map((c) => c.id).join(', '));
  const objectiveMarket = await page
    .getByTestId('adventure-scene-objective')
    .innerText()
    .catch(() => '');
  console.info('[play] market objective UI:', objectiveMarket.slice(0, 160));
  if (!state.objective?.trim() && !objectiveMarket?.trim()) {
    HOLES.push('empty objective at market (API + Play UI)');
  } else if (!state.objective?.trim()) {
    HOLES.push('empty scene_package objective at market on arrival');
  }

  const nibChip = page.locator('[data-interaction-id="market.ask_nib_bell"]');
  const brassPress = page.locator('[data-interaction-id="market.press_brass_moon_token"]');
  if (await brassPress.isVisible().catch(() => false)) {
    await streamSubmit(page, { chip: brassPress });
    state = await snapState(token, characterId);
    console.info('[play] after brass press on Nib', state.flags);
  }
  if (!(await nibChip.isVisible().catch(() => false))) {
    HOLES.push(
      `market.ask_nib_bell missing at market; chips=${chips.map((c) => c.id).join('|')}`,
    );
  } else {
    await streamSubmit(page, { chip: nibChip });
    state = await snapState(token, characterId);
    console.info('[play] after ask Nib bell', state);
    const gotBell =
      state.flags.bell_acquired || state.flags.bell_found || state.flags.nib_bell_persuasion_failed;
    if (!gotBell) {
      HOLES.push('no bell_acquired/bell_found/nib_bell_persuasion_failed after market.ask_nib_bell');
    }
    if (state.inCombat) {
      console.info('[play] STOP: combat started at Nib');
    }
  }
}

await browser.close();

console.info('\n=== PLAY NOTES ===');
console.info('user', USER, 'character', characterId);
console.info('travelWithoutTyping', travelNotes);
console.info('holes', HOLES.length ? HOLES : ['none observed']);
process.exitCode = HOLES.length ? 1 : 0;