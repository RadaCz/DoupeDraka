/**
 * Vault of Echoes Open Intent — natural CS/EN free text → existing handlers via API.
 */
import { expect, test } from '@playwright/test';
import {
  completeBellQuestViaEngine,
  fetchCharacterEvents,
  fetchCharacterState,
  leaveCombatIfNeeded,
  postGameAction,
  travelToLocation,
  unlockVaultViaCaldusAfterBell,
  VAULT_FALLING_STONES_BEAT_MATCH,
  waitForJournalResolutionBeat,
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

async function reachVaultAfterBell(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await completeBellQuestViaEngine(request, token, characterId);
  await unlockVaultViaCaldusAfterBell(request, token, characterId);
  // Shrine is not adjacent to Vault — hop Corridor first (locations.py graph).
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Vault of Echoes');
  await leaveCombatIfNeeded(request, token, characterId, 40);
  const state = await fetchCharacterState(request, token, characterId);
  expect(/Vault of Echoes|Trezor|Echoes|Krypt echa/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('Vault: natural Czech free-prisoner after hazard maps to mercy flag', async ({ request }, testInfo) => {
  test.setTimeout(240_000);
  const telegramId = E2E_TELEGRAM_ID.vaultOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'Vault Open Intent CS');

  await reachVaultAfterBell(request, token, id);
  // Exact survey phrasing used by ScenePackage + saving-throw E2E (triggers falling stones).
  await postGameAction(request, token, id, 'look around the vault');
  let state = await fetchCharacterState(request, token, id);
  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await leaveCombatIfNeeded(request, token, id, 40);
    await postGameAction(request, token, id, 'search The Vault of Echoes');
    state = await fetchCharacterState(request, token, id);
  }
  expect(
    state.quest_flags?.vault_falling_stones_triggered,
    'Vault survey/look should trigger falling-stones hazard before captive mercy',
  ).toBeTruthy();
  await waitForJournalResolutionBeat(request, token, id, VAULT_FALLING_STONES_BEAT_MATCH, 45_000);

  await leaveCombatIfNeeded(request, token, id, 40);
  await postGameAction(request, token, id, 'Osvobodím vězně z řetězů.');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.mc_freed_prisoner);
  }, { timeout: 30_000 }).toBe(true);
  state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mc_freed_prisoner, 'Czech free should set mc_freed_prisoner').toBeTruthy();
  const mercyEvents = await fetchCharacterEvents(request, token, id, 40);
  expect(
    mercyEvents.some((row) => /prisoner|captive|vězn|free|osvobod/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.mc_freed_prisoner).toBeTruthy();
});

test('Vault: English abandon-prisoner after hazard maps to abandon flag', async ({ request }, testInfo) => {
  test.setTimeout(240_000);
  const telegramId = E2E_TELEGRAM_ID.vaultOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const id = await createFighter(request, token, 'Vault Open Intent EN');

  await reachVaultAfterBell(request, token, id);
  // Same hazard gate as Czech free — prove EN abandon Open Intent without crypt relic travel.
  await postGameAction(request, token, id, 'look around the vault');
  let state = await fetchCharacterState(request, token, id);
  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await leaveCombatIfNeeded(request, token, id, 40);
    await postGameAction(request, token, id, 'search The Vault of Echoes');
    state = await fetchCharacterState(request, token, id);
  }
  expect(
    state.quest_flags?.vault_falling_stones_triggered,
    'Vault survey/look should trigger falling-stones hazard before captive abandon',
  ).toBeTruthy();
  await waitForJournalResolutionBeat(request, token, id, VAULT_FALLING_STONES_BEAT_MATCH, 45_000);

  await leaveCombatIfNeeded(request, token, id, 40);
  await postGameAction(request, token, id, 'Leave them and move on.');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.mc_abandoned_prisoner);
  }, { timeout: 30_000 }).toBe(true);
  state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mc_abandoned_prisoner, 'EN abandon should set mc_abandoned_prisoner').toBeTruthy();
  const abandonEvents = await fetchCharacterEvents(request, token, id, 40);
  expect(
    abandonEvents.some((row) => /leave|abandon|prisoner|captive|move on/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.mc_abandoned_prisoner).toBeTruthy();
});
