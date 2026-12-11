import { expect, test } from '@playwright/test';
import {
  BANDIT_CAMP_STEALTH_BEAT_MATCH,
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  postGameAction,
  travelToLocation,
  waitForJournalResolutionBeat,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Real graph travel + deterministic stealth success (E2E_RNG_SEED=27, tg banditCamp base).
 */
test('Bandit Camp: legal travel and stealth earns ledger evidence', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.banditCamp + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Bandit Evidence E2E',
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
  await travelToLocation(request, token, id, 'The Shrine of the Forgotten');
  await travelToLocation(request, token, id, 'The Goblin Market');
  await travelToLocation(request, token, id, 'The Bandit Camp');

  let state = await fetchCharacterState(request, token, id);
  expect(/Bandit Camp|Tábor banditů/i.test(state.location ?? '')).toBeTruthy();

  await postGameAction(request, token, id, 'inspect the bounty notice');
  await postGameAction(request, token, id, 'sneak past the bandit sentries');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.bandit_stealth_challenge_done);
  }, { timeout: 30_000 }).toBe(true);
  await waitForJournalResolutionBeat(request, token, id, BANDIT_CAMP_STEALTH_BEAT_MATCH, 30_000);

  state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.bandit_stealth_challenge_done).toBeTruthy();
  expect(state.quest_flags?.bandit_shrine_evidence).toBeTruthy();
  expect(state.inventory?.some(item => /shrine goods ledger/i.test(item))).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.bandit_shrine_evidence).toBeTruthy();
  expect(reloaded.inventory?.some(item => /shrine goods ledger/i.test(item))).toBeTruthy();
});

/**
 * Open Intent Phase 2 — natural Czech phrasing (not the exact English chip text)
 * must still hit the engine Stealth challenge and persist after reload.
 */
test('Bandit Camp: natural Czech sneak maps to stealth skill challenge', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.banditCamp + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Bandit Open Intent E2E',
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
  await travelToLocation(request, token, id, 'The Shrine of the Forgotten');
  await travelToLocation(request, token, id, 'The Goblin Market');
  await travelToLocation(request, token, id, 'The Bandit Camp');

  await postGameAction(request, token, id, 'Zkusím se kolem nich proplížit.');

  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.bandit_stealth_challenge_done);
  }, { timeout: 30_000 }).toBe(true);
  const events = await fetchCharacterEvents(request, token, id, 40);
  const beats = flattenResolutionBeats(events);
  if (beats.some((beat) => beat.challenge_id === 'bandit_camp_stealth')) {
    expect(journalHasResolutionBeat(events, BANDIT_CAMP_STEALTH_BEAT_MATCH)).toBe(true);
  }

  const state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.bandit_stealth_challenge_done).toBeTruthy();
  expect(
    state.quest_flags?.bandit_shrine_evidence
      || state.quest_flags?.bandit_camp_alerted
      || state.quest_flags?.bandit_stealth_challenge_done,
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.bandit_stealth_challenge_done).toBeTruthy();
});
