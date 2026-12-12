/**
 * Underground River Open Intent — natural CS/EN free text → existing handlers via API.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  HERO_ATHLETICS_CHECK_BEAT_MATCH,
  journalHasResolutionBeat,
  leaveCombatIfNeeded,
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

async function reachRiver(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Underground River');
  await leaveCombatIfNeeded(request, token, characterId, 40);
  const state = await fetchCharacterState(request, token, characterId);
  expect(/Underground River|Podzemní řeka|Podzemni/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('River: natural Czech inspect maps to ferry clue flag', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.riverOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'River Open Intent CS');

  await reachRiver(request, token, id);
  await postGameAction(request, token, id, 'Prohlédnu si zlomený řetěz přívozu.');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.disc_clue_underground_river);
  }, { timeout: 30_000 }).toBe(true);
  const state = await fetchCharacterState(request, token, id);
  expect(
    state.quest_flags?.disc_clue_underground_river,
    'Czech ferry inspect should set disc_clue_underground_river',
  ).toBeTruthy();
  const inspectEvents = await fetchCharacterEvents(request, token, id, 30);
  expect(
    inspectEvents.some((row) => /chain|ferry|řetěz|prevoz|převoz/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.disc_clue_underground_river).toBeTruthy();
});

test('River: English secure-chain hits athletics approach path', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.riverOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'River Open Intent EN');

  await reachRiver(request, token, id);
  await postGameAction(request, token, id, "I'll inspect the broken ferry chain.");
  let state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.disc_clue_underground_river).toBeTruthy();

  await leaveCombatIfNeeded(request, token, id, 40);
  await postGameAction(request, token, id, 'Secure the ferry chain.');
  state = await fetchCharacterState(request, token, id);
  const crossingTouched = Boolean(
    state.quest_flags?.river_chain_secured
      || state.quest_flags?.river_chain_slipped
      || state.quest_flags?.river_acrobatics_crossed
      || state.quest_flags?.river_acrobatics_slipped,
  );
  expect(crossingTouched, 'EN secure should resolve the river chain athletics path').toBeTruthy();
  const secureEvents = await fetchCharacterEvents(request, token, id, 40);
  const secureBeats = flattenResolutionBeats(secureEvents);
  if (secureBeats.some((beat) => String(beat.skill ?? '').toLowerCase() === 'athletics')) {
    expect(journalHasResolutionBeat(secureEvents, HERO_ATHLETICS_CHECK_BEAT_MATCH)).toBe(true);
  }
});
