import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Open Intent Phase 3 — natural CS/EN Mara talk at the Sunken Corridor
 * must hit the existing talk handler and persist mara_warned after reload.
 * Absent-NPC asks must clarify without mutating quest flags.
 */
test('Sunken Corridor: natural Czech ask Mara warns about waterway', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.banditCamp + 80 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Mara Open Intent E2E',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 15, dexterity: 12, constitution: 14, intelligence: 10, wisdom: 12, charisma: 10 },
    },
  });
  expect(response.ok()).toBeTruthy();
  const { id } = await response.json() as { id: string };

  await travelToLocation(request, token, id, 'The Sunken Corridor');

  // Absent NPC first: talking to Caldus in the corridor must not invent Mara/quest progress.
  await postGameAction(request, token, id, 'Ask Caldus about the bell');
  let state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mara_warned).toBeFalsy();
  expect(state.quest_flags?.bell_quest_accepted).toBeFalsy();

  await postGameAction(request, token, id, 'Zeptám se Mary na nebezpečí ve vodě');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.mara_warned && snap.quest_flags?.heard_waterway_danger);
  }, { timeout: 30_000 }).toBe(true);
  state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mara_warned).toBeTruthy();
  expect(state.quest_flags?.heard_waterway_danger).toBeTruthy();
  const warnEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    warnEvents.some((row) => /mara|waterway|danger|mary/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
    'Mara warning should persist a journal event row',
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.mara_warned).toBeTruthy();
  expect(reloaded.quest_flags?.heard_waterway_danger).toBeTruthy();
});

test('Sunken Corridor: English warn Mara maps to same engine talk', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.banditCamp + 90 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Mara Warn E2E',
      race: 'halfling',
      character_class: 'rogue',
      background: 'criminal',
      class_skills: ['Acrobatics', 'Perception', 'Sleight of Hand', 'Investigation'],
      expertise_skills: ['Stealth', 'Deception'],
      abilities: { strength: 8, dexterity: 15, constitution: 14, intelligence: 12, wisdom: 10, charisma: 13 },
    },
  });
  expect(response.ok()).toBeTruthy();
  const { id } = await response.json() as { id: string };

  await travelToLocation(request, token, id, 'The Sunken Corridor');
  await postGameAction(request, token, id, 'Ask Mara about the waterway danger');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.mara_warned);
  }, { timeout: 30_000 }).toBe(true);
  const state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mara_warned).toBeTruthy();
  const enWarnEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    enWarnEvents.some((row) => /mara|waterway/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  // World continuity: Mara's warning must shape the next river ScenePackage + survive reload.
  await travelToLocation(request, token, id, 'The Underground River');
  const river = await fetchCharacterState(request, token, id) as typeof state & {
    scene_package?: {
      description_facts?: string[];
      campaign_recall?: Array<{ fact_id?: string; summary?: string }>;
    } | null;
  };
  expect(/Underground River|Podzemní řeka/i.test(river.location ?? '')).toBeTruthy();
  const factBlob = (river.scene_package?.description_facts || []).join(' ').toLowerCase();
  expect(factBlob.includes('mara')).toBeTruthy();
  expect(
    (river.scene_package?.campaign_recall || []).some(
      row => row.fact_id === 'warning:mara:waterway_danger',
    ),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof river;
  expect(reloaded.quest_flags?.mara_warned).toBeTruthy();
  expect(
    (reloaded.scene_package?.description_facts || []).join(' ').toLowerCase().includes('mara'),
  ).toBeTruthy();
});
