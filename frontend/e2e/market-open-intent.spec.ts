/**
 * Goblin Market Open Intent — natural CS/EN free text → existing handlers via API play path.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

async function createFighter(request: Parameters<typeof fetchCharacterState>[0], token: string, name: string) {
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name,
      race: 'human',
      character_class: 'fighter',
      abilities: {
        strength: 15,
        dexterity: 12,
        constitution: 14,
        intelligence: 12,
        wisdom: 12,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const body = await response.json() as { id: string };
  return body.id;
}

async function reachMarketWithBellQuest(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await postGameAction(request, token, characterId, 'inspect the brass token in the silt');
  let state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.disc_clue_sunken_corridor).toBe(true);
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await postGameAction(request, token, characterId, 'talk to Caldus about the shrine bell');
  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.bell_quest_accepted).toBeTruthy();
  await travelToLocation(request, token, characterId, 'The Goblin Market');
  state = await fetchCharacterState(request, token, characterId);
  expect(/Goblin Market|Gobliní/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('Market: natural Czech ask-bell maps to Nib quest step', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.marketOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'Market Open Intent CS');

  await reachMarketWithBellQuest(request, token, id);
  await postGameAction(request, token, id, 'Zeptám se Niba na ukradený zvon.');
  let state = await fetchCharacterState(request, token, id);
  const failed = Boolean(state.quest_flags?.nib_bell_persuasion_failed);
  expect(state.quest_flags?.bell_acquired || failed).toBe(true);
  const firstApproach = (await fetchCharacterEvents(request, token, id, 12))
    .slice().reverse().find(row => /Persuasion check:/i.test(row.result));
  expect(firstApproach?.result).toMatch(/Persuasion check:.*vs DC 12 — (success|failure)/i);
  if (failed) {
    expect(state.quest_flags?.bell_acquired).toBeFalsy();
    await postGameAction(request, token, id, 'confront Nib with the broken-moon brass token');
    await postGameAction(request, token, id, 'ask Nib about the shrine bell');
    await expect.poll(async () => {
      const snap = await fetchCharacterState(request, token, id);
      return Boolean(snap.quest_flags?.bell_acquired);
    }, { timeout: 30_000 }).toBe(true);
    state = await fetchCharacterState(request, token, id);
  }
  expect(state.quest_flags?.bell_acquired, 'The social approach or corridor proof must recover the bell').toBeTruthy();
  expect(state.inventory?.some(item => /shrine bell/i.test(item))).toBeTruthy();
  const bellEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    bellEvents.some((row) => /bell|nib|shrine/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.bell_acquired).toBeTruthy();
});

test('Market: English stall inspect hits focused discovery', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.marketOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'Market Open Intent EN');

  await reachMarketWithBellQuest(request, token, id);
  await postGameAction(request, token, id, "I'll inspect Nib's stall carefully.");
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.bell_market_rumor);
  }, { timeout: 60_000 }).toBe(true);

  const state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.bell_market_rumor, 'Stall inspect should set market rumor clue').toBeTruthy();
  const rumorEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    rumorEvents.some((row) => /stall|nib|inspect|rumor/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();
});
