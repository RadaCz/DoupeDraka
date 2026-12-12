/**
 * Sunken Corridor Open Intent — natural CS/EN free text → existing handlers via API play path.
 * (Composer Mini App coverage still covered for Mara talk; this gates Lite→engine mapping.)
 */
import { expect, test } from '@playwright/test';
import {
  CORRIDOR_STALKER_OUTCOME_BEAT_MATCH,
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  postGameAction,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import { apiTelegramToken, signedTelegramInitData } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Corridor: natural Czech listen maps to waterway danger discovery', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.corridorOpenIntent + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Corridor Open Intent E2E',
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
  const { id } = await response.json() as { id: string };

  await travelToLocation(request, token, id, 'The Sunken Corridor');
  let state = await fetchCharacterState(request, token, id);
  expect(/Sunken Corridor|Potopen/i.test(state.location ?? '')).toBeTruthy();

  await postGameAction(request, token, id, 'Poslouchám vodu ve škvíře.');
  state = await fetchCharacterState(request, token, id);
  expect(
    state.quest_flags?.heard_waterway_danger || state.quest_flags?.mara_warned,
    'Czech listen should surface waterway danger via existing focused inspect',
  ).toBeTruthy();

  const verify = await request.get(`${E2E_API_BASE}/characters/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(verify.ok()).toBeTruthy();
  const reloaded = await verify.json() as typeof state;
  expect(reloaded.quest_flags?.heard_waterway_danger || reloaded.quest_flags?.mara_warned).toBeTruthy();
});

test('Corridor: English stalker listen after Mara warning hits stalker path', async ({ request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.corridorOpenIntent + 40 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Corridor Stalker Intent E2E',
      race: 'human',
      character_class: 'fighter',
      abilities: {
        strength: 15,
        dexterity: 14,
        constitution: 14,
        intelligence: 12,
        wisdom: 12,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const { id } = await response.json() as { id: string };

  await travelToLocation(request, token, id, 'The Sunken Corridor');
  await postGameAction(request, token, id, 'talk to Mara about the waterway danger');
  let state = await fetchCharacterState(request, token, id);
  expect(state.quest_flags?.mara_warned || state.quest_flags?.heard_waterway_danger).toBeTruthy();

  await postGameAction(request, token, id, 'I listen for the waterway stalker.');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, id);
    return Boolean(snap.quest_flags?.corridor_stalker_spooked || snap.quest_flags?.stalker_trail_found);
  }, { timeout: 60_000 }).toBe(true);
  state = await fetchCharacterState(request, token, id);
  // Stalker challenge resolves once — success trails or failure spook.
  const stalkerTouched = Boolean(
    state.quest_flags?.corridor_stalker_spooked
      || state.quest_flags?.stalker_trail_found,
  );
  expect(stalkerTouched, 'EN stalker listen should resolve the corridor stalker challenge').toBeTruthy();
  const events = await fetchCharacterEvents(request, token, id, 80);
  const beats = flattenResolutionBeats(events);
  if (beats.some((beat) => beat.kind === 'saving_throw' || beat.kind === 'check')) {
    expect(journalHasResolutionBeat(events, CORRIDOR_STALKER_OUTCOME_BEAT_MATCH)).toBe(true);
  }
});
