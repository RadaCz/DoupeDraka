/**
 * Fighter steelpulse_dec18 — brass coda chips (no travel typing) through sting + invent.
 * Playwright ≠ Telegram WebView. Stop after waterway_brass_invent_scheme_done.
 */
import { chromium } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const UI = 'http://127.0.0.1:5173';
const USER = 'steelpulse_dec18';
const PASS = process.env.LOCAL_PLAY_PASSWORD || 'localplay9';
const CHARACTER_ID = '408819b5-53dc-42e4-8b5d-e202444f60bf';

const OBJECTIVE_PRIMARY_CHIP = {
  "Recover Nib's wet brass chalk": 'market.search_waterway_fence_chalk',
  'Seal the market gossip with Caldus': 'shrine.seal_waterway_gossip',
  'Ask Caldus about the ferry threat': 'shrine.ask_silt_breach_threat',
  'Scout the ferry silt breach': 'river.scout_silt_breach',
  'Quell the ferry silt breach': 'river.bargain_silt_breach',
  'Tell Caldus the ferry is quiet': 'shrine.report_silt_breach_quelled',
  'Stand watch at the quiet ferry': 'river.quiet_ferry_watch',
  'Sting the ferry rumormonger': 'market.sting_ferry_rumormonger',
};

const LOCATION_NEEDLE = {
  _MARKET: /goblin market/i,
  _SHRINE: /shrine of the forgotten/i,
  'The Underground River': /underground river/i,
  'The Sunken Corridor': /sunken corridor/i,
};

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
  const chips = (c.scene_package?.interactions ?? []).map((i) => ({
    id: i.interaction_id,
    label: i.label,
    action: i.suggested_action_text,
  }));
  return {
    location: c.location,
    class: c.character_class,
    level: c.level,
    gold: c.gold,
    xp: c.experience_points,
    hp: c.hp,
    inCombat: Boolean(c.in_combat),
    objective: q.objective_label ?? null,
    objectiveLocation: q.objective_location ?? null,
    hint: q.objective_hint ?? null,
    chalkSecured: Boolean(qf.waterway_fence_chalk_secured),
    gossipSealed: Boolean(qf.waterway_market_gossip_sealed),
    scouted: Boolean(qf.waterway_silt_breach_scouted),
    breachComplete: Boolean(qf.waterway_silt_breach_complete),
    reported: Boolean(qf.waterway_silt_breach_reported_caldus),
    standing: Boolean(qf.waterway_ferry_quiet_standing_acknowledged),
    stung: Boolean(qf.waterway_ferry_rumormonger_stung),
    invent: Boolean(qf.waterway_brass_invent_scheme_done),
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

async function readOverviewObjective(page) {
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  const overviewBtn = nav.getByRole('button', { name: /^Overview$|^Přehled$/i }).first();
  if (await overviewBtn.isVisible().catch(() => false)) {
    await overviewBtn.click();
  }
  await page.waitForTimeout(600);
  const text = await page.locator('body').innerText();
  const m = text.match(/CURRENT OBJECTIVE[\s\S]{0,400}/i);
  return m ? m[0].replace(/\s+/g, ' ').trim() : '(no CURRENT OBJECTIVE block)';
}

async function clickChipDom(page, interactionId, fallbackAction) {
  const chipBtn = page.locator(`button[data-interaction-id="${interactionId}"]`).first();
  const questBtn = page
    .locator(`button[data-interaction-id^="quest-travel-"][data-action="${fallbackAction}"]`)
    .first();
  const byAction = page.locator(`button[data-action="${fallbackAction}"]`).first();
  const target = (await chipBtn.isVisible().catch(() => false))
    ? chipBtn
    : (await questBtn.isVisible().catch(() => false))
      ? questBtn
      : (await byAction.isVisible().catch(() => false))
        ? byAction
        : null;
  if (!target) return { ok: false, raw: null };
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await target.click();
  const resp = await stream;
  const raw = (await resp.body()).toString();
  if (resp.status() >= 500) throw new Error(`stream ${resp.status()} for chip ${interactionId}`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(800);
  return { ok: true, raw };
}

async function submitAction(page, text) {
  await openPlayComposer(page);
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  const stream = page.waitForResponse(
    (r) => r.url().includes('/actions/stream') && r.request().method() === 'POST',
    { timeout: 120_000 },
  );
  await composer.fill(text);
  await composer.press('Enter');
  const resp = await stream;
  const raw = (await resp.body()).toString();
  if (resp.status() >= 500) throw new Error(`stream ${resp.status()} for action`);
  await page.getByRole('status', { name: /sending your action|odesílám tvoji akci/i }).waitFor({
    state: 'hidden',
    timeout: 120_000,
  });
  await page.waitForTimeout(800);
  return { raw };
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

function locationMatches(snap) {
  const needle =
    LOCATION_NEEDLE[snap.objectiveLocation ?? ''] ||
    (snap.objectiveLocation === 'The Goblin Market' ? /goblin market/i : null) ||
    (snap.objective?.includes('Market') ? /goblin market/i : null) ||
    (snap.objective?.includes('Caldus') || snap.objective?.includes('gossip') ? /shrine/i : null) ||
    (snap.objective?.includes('ferry') || snap.objective?.includes('breach') ? /river|corridor/i : null);
  if (!needle) return true;
  return needle.test(snap.location);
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
  const corridor = pool.find(
    (c) =>
      c.id === 'travel.to_sunken_corridor' ||
      /travel to the sunken corridor/i.test(c.action ?? ''),
  );
  if (corridor && !/sunken corridor/i.test(snap.location)) return corridor;
  const riverBack = pool.find(
    (c) =>
      c.id === 'travel.to_underground_river' ||
      /travel to the underground river/i.test(c.action ?? ''),
  );
  if (riverBack && !/underground river/i.test(snap.location)) return riverBack;
  return pool.find((c) => (c.action ?? '').toLowerCase().startsWith('travel to')) ?? null;
}

async function travelTowardObjective(page, token) {
  const snap = await fetchSnap(token);
  if (locationMatches(snap)) return snap;
  await openPlayComposer(page);
  const dom = await listDomChips(page);
  const apiChips = snap.chips;
  const dest =
    snap.objectiveLocation === 'The Goblin Market' || snap.objective?.includes('rumormonger')
      ? 'goblin market'
      : snap.objectiveLocation === 'Shrine of the Forgotten' ||
          snap.objective?.includes('Caldus') ||
          snap.objective?.includes('gossip')
        ? 'shrine'
        : snap.objectiveLocation === 'The Underground River' ||
            snap.objective?.includes('ferry') ||
            snap.objective?.includes('breach') ||
            snap.objective?.includes('watch')
          ? 'underground river'
          : null;

  const pick = (list) => {
    if (dest === 'goblin market') {
      if (/underground river/i.test(snap.location)) {
        return (
          list.find((c) => c.id === 'travel.to_sunken_corridor') ||
          list.find((c) => /sunken corridor/i.test(c.label ?? ''))
        );
      }
      if (/sunken corridor/i.test(snap.location)) {
        return (
          list.find((c) => c.id === 'travel.to_goblin_market') ||
          list.find((c) => c.id === 'corridor.travel_goblin_market') ||
          list.find((c) => /goblin market/i.test(c.label ?? ''))
        );
      }
      return (
        list.find((c) => c.id === 'travel.to_goblin_market') ||
        list.find((c) => /goblin market/i.test(c.label ?? '')) ||
        list.find((c) => /travel to the goblin market/i.test(c.action ?? ''))
      );
    }
    if (dest === 'shrine') {
      return (
        list.find((c) => c.id === 'river.travel_shrine_breach_report') ||
        list.find((c) => c.id === 'river.travel_shrine_after_pulse') ||
        list.find((c) => c.id === 'travel.to_shrine_of_the_forgotten') ||
        list.find((c) => /shrine/i.test(c.label ?? '') && /travel/i.test(c.label ?? ''))
      );
    }
    if (dest === 'underground river') {
      const atShrine = /shrine of the forgotten/i.test(snap.location);
      if (atShrine) {
        return (
          list.find((c) => c.id === 'travel.to_the_sunken_corridor') ||
          list.find((c) => /sunken corridor/i.test(c.label ?? '')) ||
          list.find((c) => /travel to the sunken corridor/i.test(c.action ?? '')) ||
          list.find((c) => (c.id ?? '').startsWith('quest-travel-') && /corridor/i.test(c.label ?? ''))
        );
      }
      const atCorridor = /sunken corridor/i.test(snap.location);
      if (atCorridor) {
        return (
          list.find((c) => c.id === 'corridor.travel_underground_river') ||
          list.find((c) => c.id === 'travel.to_underground_river') ||
          list.find((c) => /underground river/i.test(c.label ?? ''))
        );
      }
      return (
        list.find((c) => c.id === 'travel.to_underground_river') ||
        list.find((c) => c.id === 'corridor.travel_underground_river') ||
        list.find((c) => /underground river/i.test(c.label ?? '')) ||
        list.find((c) => c.id === 'travel.to_the_sunken_corridor')
      );
    }
    return list.find((c) => (c.id ?? '').startsWith('travel.')) || list.find((c) => /travel to/i.test(c.label ?? ''));
  };

  let chip = pick(dom) || pick(apiChips);
  if (dest === 'goblin market' && !chip?.id) {
    chip = pickTravelHop(snap, dom);
  }
  if (chip?.id) {
    console.info('[fighter-coda] travel via', chip.id, 'toward', dest);
    const action =
      chip.action ??
      (chip.label?.match(/travel to [^—]+/i)?.[0] ?? chip.label ?? 'travel');
    await clickChipDom(page, chip.id, action);
    return fetchSnap(token);
  }
  if (dest === 'goblin market') {
    const loc = snap.location;
    const mapDest = /underground river/i.test(loc)
      ? /Sunken Corridor|Zatopená chodba/i
      : /sunken corridor/i.test(loc)
        ? /Shrine of the Forgotten|Forgotten/i
        : /shrine/i.test(loc)
          ? /Goblin Market|Tržiště/i
          : /Goblin Market|Tržiště/i;
    if (await openMapTravel(page, mapDest)) {
      console.info('[fighter-coda] travel via map toward', String(mapDest));
      return fetchSnap(token);
    }
  }
  console.error('[fighter-coda] HOLE — no travel chip toward', dest, 'from', snap.location);
  return snap;
}

function skillInText(text) {
  return text.match(/(Athletics|Intimidation|Persuasion|Investigation|Insight|Stealth|Deception) check/i)?.[0] ?? null;
}

function resolvePrimaryChipId(snap) {
  const map = OBJECTIVE_PRIMARY_CHIP;
  if (snap.objective === 'Tell Caldus the ferry is quiet') {
    const ids = new Set(snap.chips.map((c) => c.id));
    if (ids.has('river.travel_shrine_breach_report')) return 'river.travel_shrine_breach_report';
    if (ids.has('shrine.report_silt_breach_quelled')) return 'shrine.report_silt_breach_quelled';
  }
  if (snap.objective === 'Quell the ferry silt breach') {
    const ids = new Set(snap.chips.map((c) => c.id));
    if (ids.has('river.bargain_silt_breach')) return 'river.bargain_silt_breach';
    if (ids.has('river.pay_silt_breach') && (snap.hp != null && snap.hp < 25)) {
      return 'river.pay_silt_breach';
    }
    if (snap.class === 'fighter' && ids.has('river.fight_silt_breach')) return 'river.fight_silt_breach';
    if (ids.has('river.pay_silt_breach')) return 'river.pay_silt_breach';
    if (ids.has('river.hush_silt_breach')) return 'river.hush_silt_breach';
    return null;
  }
  return snap.objective ? map[snap.objective] : null;
}

async function resolveCombatIfNeeded(page, token) {
  for (let round = 0; round < 30; round += 1) {
    const snap = await fetchSnap(token);
    if (!snap.inCombat) return;
    await openPlayComposer(page);
    const secondWind = page.locator('[data-combat-action-id="second_wind"]').first();
    if (await secondWind.isVisible().catch(() => false)) {
      await secondWind.click();
      await page.waitForTimeout(1200);
      continue;
    }
    const attack = page.locator('[data-combat-action-id="attack"]').first();
    if (await attack.isVisible().catch(() => false)) {
      await attack.click();
      await page.waitForTimeout(1600);
      continue;
    }
    const surge = page.locator('[data-combat-action-id="action_surge"]').first();
    if (await surge.isVisible().catch(() => false)) {
      await surge.click();
      await page.waitForTimeout(800);
      continue;
    }
    const advance = page.locator('[data-combat-action-id="advance"]').first();
    if (await advance.isVisible().catch(() => false)) {
      await advance.click();
      await page.waitForTimeout(800);
      continue;
    }
    await page.waitForTimeout(1000);
  }
}

const login = await api('/auth/login', { method: 'POST', body: { username: USER, password: PASS } });
const token = login.access_token;
const startGold = (await fetchSnap(token)).gold;
let snap = await fetchSnap(token);
console.info('[fighter-coda] api start', {
  class: snap.class,
  level: snap.level,
  location: snap.location,
  objective: snap.objective,
  invent: snap.invent,
  stung: snap.stung,
});

if (snap.class !== 'fighter') throw new Error(`expected fighter, got ${snap.class}`);
const steelFlag = (await api(`/characters/${CHARACTER_ID}`, { token })).quest_flags?.silt_heart_echo_steel;
if (!steelFlag) throw new Error('expected fighter steel save');

if (snap.invent) {
  console.info('[fighter-coda] invent already done — verify only');
  process.exit(0);
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
page.on('response', (r) => {
  if (r.status() >= 500) console.error('[fighter-coda] 5xx', r.status(), r.url());
});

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

const notes = [];
notes.push(`overview: ${(await readOverviewObjective(page)).slice(0, 160)}`);

let lastSkillLine = null;
let stingSkillLine = null;
let inventSkillLine = null;
let inventEvents = [];

for (let step = 0; step < 48 && !(await fetchSnap(token)).invent; step += 1) {
  snap = await fetchSnap(token);
  if (snap.inCombat) {
    console.error('[fighter-coda] HOLE — unexpected combat at step', step, snap.location);
    break;
  }
  if (snap.invent) break;

  if (snap.objective === 'Invent your next move' && snap.stung) {
    console.info('[fighter-coda] invent beat (free text)');
    const inventText =
      'invent a scheme to shake down the brass chalk smugglers at Nib fence board';
    const { raw } = await submitAction(page, inventText);
    inventEvents = turnEventsFromStream(raw);
    inventSkillLine = skillInText(inventEvents.join('\n') + raw);
    console.info('[fighter-coda] invent events', inventEvents.slice(0, 5));
    console.info('[fighter-coda] invent skill', inventSkillLine);
    snap = await fetchSnap(token);
    continue;
  }

  for (let hop = 0; hop < 6 && !locationMatches(await fetchSnap(token)); hop += 1) {
    snap = await travelTowardObjective(page, token);
  }
  snap = await fetchSnap(token);
  await openPlayComposer(page);
  const dom = await listDomChips(page);
  const chipId = resolvePrimaryChipId(snap);
  const chipMeta = snap.chips.find((c) => c.id === chipId) || dom.find((c) => c.id === chipId);

  if (!chipId || !chipMeta) {
    console.error('[fighter-coda] HOLE step', step, 'objective', snap.objective, 'dom', dom.map((d) => d.id));
    break;
  }

  console.info('[fighter-coda] step', step + 1, snap.objective, '→', chipId);
  const { ok, raw } = await clickChipDom(page, chipId, chipMeta.action ?? chipMeta.label);
  if (!ok) {
    console.error('[fighter-coda] HOLE — chip not clickable', chipId);
    break;
  }
  await resolveCombatIfNeeded(page, token);
  if (chipId === 'river.pay_silt_breach') {
    const postPay = await fetchSnap(token);
    if (!postPay.breachComplete) {
      const payAgain = await clickChipDom(
        page,
        'river.pay_silt_breach',
        'pay off the kobolds at the silt breach',
      );
      if (!payAgain.ok) {
        await submitAction(page, 'pay off the kobolds at the silt breach');
      }
    }
  }
  const bodyTail = (await page.locator('body').innerText()).slice(-2500);
  lastSkillLine = skillInText(bodyTail) || skillInText(raw ?? '') || lastSkillLine;
  if (snap.objective === 'Sting the ferry rumormonger') {
    stingSkillLine = lastSkillLine;
  }
  if (snap.objective === "Recover Nib's wet brass chalk" && !raw?.includes('Athletics') && !bodyTail.includes('Athletics')) {
    lastSkillLine = skillInText(bodyTail);
  }
  snap = await fetchSnap(token);
  if (
    snap.objective === 'Quell the ferry silt breach' &&
    snap.chips.some((c) => c.id === 'river.fight_silt_breach') &&
    !snap.breachComplete &&
    step > 2
  ) {
    console.warn('[fighter-coda] quell stuck — falling back to pay chip');
    const payMeta = snap.chips.find((c) => c.id === 'river.pay_silt_breach');
    if (payMeta) {
      await clickChipDom(page, 'river.pay_silt_breach', payMeta.action ?? payMeta.label);
    }
    snap = await fetchSnap(token);
  }
  notes.push(`step${step + 1}: ${snap.objective} @ ${snap.location}`);
}

snap = await fetchSnap(token);
const overviewAfter = await readOverviewObjective(page);
console.info('[fighter-coda] final snap', {
  location: snap.location,
  objective: snap.objective,
  stung: snap.stung,
  invent: snap.invent,
  goldDelta: snap.gold - startGold,
});
console.info('[fighter-coda] overview after', overviewAfter);
console.info('[fighter-coda] last skill line', lastSkillLine);
console.info('[fighter-coda] sting skill', stingSkillLine);
console.info('[fighter-coda] invent skill', inventSkillLine);

await browser.close();

let exit = 0;
if (!snap.invent) {
  console.error('[fighter-coda] FAIL — invent flag not set');
  exit = 1;
}
if (snap.invent && inventSkillLine && !/Intimidation check/i.test(inventSkillLine)) {
  console.error('[fighter-coda] FAIL — expected Intimidation invent check, got', inventSkillLine);
  exit = 2;
}
if (snap.invent && inventEvents.length && !inventEvents.some((e) => /Intimidation check/i.test(e))) {
  const joined = inventEvents.join(' ');
  if (!/Intimidation check/i.test(joined)) {
    console.error('[fighter-coda] FAIL — invent turn events missing Intimidation');
    exit = 2;
  }
}
if (snap.stung && stingSkillLine && !/Intimidation check/i.test(stingSkillLine)) {
  console.warn('[fighter-coda] note: sting skill line', stingSkillLine, '(may have failed roll)');
}

if (exit === 0 && snap.invent) {
  console.info('[fighter-coda] PASS — fighter sting path + invent flag; class skill in journal');
}
process.exitCode = exit;