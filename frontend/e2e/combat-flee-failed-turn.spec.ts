import { expect, test } from '@playwright/test';
import {
  closeCombatTurnIfStalled,
  fetchCharacterJournalText,
  fetchCharacterState,
  postGameAction,
  seedCellarGoblinCombat,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

/** E2E_RNG_SEED=27 + tg 776000092 + name "Flee Fail Rogue" → failed DEX vs DC 10 flee. */
const FLEE_FAIL_TELEGRAM_OFFSET = 92;

test.describe.configure({ mode: 'serial' });

test('Schválená pravidla §3 — neúspěšný útěk, hráč dál jedná', async ({ request }, testInfo) => {
  test.setTimeout(120_000);
  const token = await apiTelegramToken(
    request,
    signedTelegramInitData(E2E_TELEGRAM_ID.classIdentity + FLEE_FAIL_TELEGRAM_OFFSET + testInfo.workerIndex),
  );

  const created = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Flee Fail Rogue',
      race: 'halfling',
      character_class: 'rogue',
      background: 'criminal',
      class_skills: ['Acrobatics', 'Perception', 'Sleight of Hand', 'Investigation'],
      abilities: { strength: 8, dexterity: 8, constitution: 14, intelligence: 10, wisdom: 12, charisma: 10 },
    },
  });
  expect(created.ok()).toBeTruthy();
  const { id: rogueId } = await created.json() as { id: string };

  await seedCellarGoblinCombat(request, token, rogueId);

  let state = await fetchCharacterState(request, token, rogueId);
  const hpBefore = state.hp ?? 1;
  const foeHpBefore = state.combatant?.hp ?? 0;
  const moveBefore = state.combat_movement_remaining_ft ?? 30;
  const distBefore = state.combat_distance_ft ?? 5;

  expect(state.combat_turn).toBe('player');
  expect(state.combat_flags?.action_used).toBeFalsy();

  await postGameAction(request, token, rogueId, 'flee');
  state = await fetchCharacterState(request, token, rogueId);

  const eventsRes = await request.get(`${E2E_API_BASE}/characters/${rogueId}/events?limit=3`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(eventsRes.ok()).toBeTruthy();
  const events = (await eventsRes.json()) as Array<{ action?: string; result?: string }>;
  const fleeEvent = events.find(row => row.action?.toLowerCase() === 'flee') ?? events[0];
  expect(fleeEvent?.result ?? '').toMatch(/fail to break away/i);
  expect(fleeEvent?.result ?? '').toMatch(/5 vs DC 10|vs DC 10/i);

  expect(state.in_combat).toBe(true);
  expect(state.combat_turn).toBe('player');
  expect(state.combat_flags?.action_used).toBe(true);
  expect(state.combat_flags?.bonus_action_used).toBeFalsy();
  expect((state.hp ?? 0)).toBeGreaterThanOrEqual(hpBefore - 1);
  expect(state.combatant?.hp ?? 0).toBe(foeHpBefore);

  await postGameAction(request, token, rogueId, 'step back 10 ft');
  state = await fetchCharacterState(request, token, rogueId);
  expect(state.combat_distance_ft).toBeGreaterThan(distBefore);
  expect((state.combat_movement_remaining_ft ?? 0)).toBeLessThan(moveBefore);

  await postGameAction(request, token, rogueId, 'dash');
  state = await fetchCharacterState(request, token, rogueId);
  expect(state.combat_flags?.bonus_action_used).toBe(true);
  expect(state.combat_turn).toBe('player');

  await postGameAction(request, token, rogueId, 'end turn');
  await closeCombatTurnIfStalled(request, token, rogueId);
  state = await fetchCharacterState(request, token, rogueId);
  expect(state.combat_turn === 'enemy' || state.combat_turn === 'player').toBeTruthy();
});