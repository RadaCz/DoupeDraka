import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  postGameAction,
  syncCombatOrAdventurePlay,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  playStreamResponse,
  signedTelegramInitData,
  mockTelegramWebApp,
  completeWizardFighter,
  waitForAdventureComposerReady,
  waitForAdventureComposerIdle,
  CELLAR_HEADING,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

async function leaveCombatViaApi(
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  for (let i = 0; i < 6; i += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (!state.in_combat) return;
    await postGameAction(request, token, characterId, 'flee');
  }
}

async function ensureCellarTrackDiscovered(
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  for (let i = 0; i < 30; i += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.disc_track_whispering_cellar) return;
    if (state.in_combat) {
      await postGameAction(request, token, characterId, 'flee');
      continue;
    }
    await postGameAction(request, token, characterId, 'search The Whispering Cellar');
  }
}

test('cellar panel: discover → solve → persist → travel to corridor', async ({ page, request }, testInfo) => {
  const telegramId = 765_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeWizardFighter(page, 'Cellar Panel');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const inspectChip = page.locator('.suggested-actions-row button').filter({
    hasText: /stone panel|kamennou desku|Inspect the stone/i,
  });
  await expect(inspectChip.first()).toBeVisible({ timeout: 15_000 });
  const streamInspect = playStreamResponse(page);
  await inspectChip.first().click();
  await streamInspect;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  await ensureCellarTrackDiscovered(request, token, characterId!);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.disc_track_whispering_cellar);
  }, { timeout: 60_000 }).toBe(true);

  await leaveCombatViaApi(request, token, characterId!);
  await syncCombatOrAdventurePlay(page);

  const recallChip = page.locator('.suggested-actions-row button').filter({
    hasText: /tracks to open|stopy k otevření|Use the tracks/i,
  });
  await expect(recallChip.first()).toBeVisible({ timeout: 20_000 });
  const streamSolve = playStreamResponse(page);
  await recallChip.first().click();
  await streamSolve;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_opened);
  }, { timeout: 30_000 }).toBe(true);

  const solved = await fetchCharacterState(request, token, characterId!);
  expect(solved.quest_flags?.cellar_panel_lore_awarded).toBeTruthy();
  expect(solved.xp).toBeGreaterThanOrEqual(15);

  await leaveCombatViaApi(request, token, characterId!);
  await syncCombatOrAdventurePlay(page);

  const corridorChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Sunken Corridor|Potopen|hidden passage|skrytým průchodem|Travel to The Sunken/i,
  });
  await expect(corridorChip.first()).toBeVisible({ timeout: 20_000 });
  const streamTravel = playStreamResponse(page);
  await corridorChip.first().click();
  await streamTravel;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);
});