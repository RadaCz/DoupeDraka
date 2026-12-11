/**
 * Forgotten Crypt Open Intent — natural CS/EN free text → existing relic handlers via API.
 */
import { expect, test } from '@playwright/test';
import {
  CRYPT_RELIC_SKILL_BEAT_MATCH,
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  postGameAction,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

async function createWizard(request: Parameters<typeof fetchCharacterState>[0], token: string, name: string) {
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name,
      race: 'human',
      character_class: 'wizard',
      abilities: {
        strength: 8,
        dexterity: 12,
        constitution: 12,
        intelligence: 16,
        wisdom: 14,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const body = await response.json() as { id: string };
  return body.id;
}

async function reachCrypt(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Underground River');
  await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
  const state = await fetchCharacterState(request, token, characterId);
  expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('Crypt: natural Czech inspect maps to sarcophagus discovery', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.cryptOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createWizard(request, token, 'Crypt Open Intent CS');

  await reachCrypt(request, token, id);
  await postGameAction(request, token, id, 'Prohlédnu si prasklý sarkofág.');

  const state = await fetchCharacterState(request, token, id);
  expect(
    state.quest_flags?.crypt_sarcophagus_inspected,
    'Czech sarcophagus inspect should set crypt_sarcophagus_inspected',
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.crypt_sarcophagus_inspected).toBeTruthy();
});

test('Crypt: English relic study hits skill challenge path', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.cryptOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createWizard(request, token, 'Crypt Open Intent EN');

  await reachCrypt(request, token, id);
  await postGameAction(request, token, id, "I'll inspect the cracked sarcophagus.");
  let state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.crypt_sarcophagus_inspected).toBeTruthy();

  await postGameAction(request, token, id, "I'll investigate the relic wards.");
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(
      snap.quest_flags?.crypt_relic_claimed
        || snap.quest_flags?.crypt_echo_shadow_spawned
        || snap.in_combat,
    );
  }, { timeout: 60_000 }).toBe(true);
  state = await fetchCharacterState(request, token, id);
  const relicTouched = Boolean(
    state.quest_flags?.crypt_relic_claimed
      || state.quest_flags?.crypt_echo_shadow_spawned
      || state.in_combat,
  );
  expect(relicTouched, 'EN relic study should resolve the crypt skill challenge').toBeTruthy();
  const events = await fetchCharacterEvents(request, token, id, 80);
  const beats = flattenResolutionBeats(events);
  if (beats.some((beat) => beat.kind === 'check' && beat.challenge_id === 'crypt_echo_relic')) {
    expect(journalHasResolutionBeat(events, CRYPT_RELIC_SKILL_BEAT_MATCH)).toBe(true);
  }
});
