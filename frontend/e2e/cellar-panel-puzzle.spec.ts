import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  leaveCombatIfNeeded,
  postGameAction,
  refreshAdventureUiAfterFixtureMutation,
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

async function ensureCellarTrackDiscovered(
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  for (let i = 0; i < 30; i += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.disc_track_whispering_cellar) return;
    if (state.in_combat) {
      await leaveCombatIfNeeded(request, token, characterId, 40);
      continue;
    }
    await postGameAction(request, token, characterId, 'search The Whispering Cellar');
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.quest_flags?.disc_track_whispering_cellar).toBeTruthy();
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

  const inspectChip = page.locator('[data-interaction-id="cellar.inspect_panel"]');
  await expect(inspectChip).toBeVisible({ timeout: 15_000 });
  const streamInspect = playStreamResponse(page);
  await inspectChip.click();
  await streamInspect;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  await ensureCellarTrackDiscovered(request, token, characterId!);
  await leaveCombatIfNeeded(request, token, characterId!, 40);
  const mid = await fetchCharacterState(request, token, characterId!);
  expect(mid.in_combat).toBeFalsy();

  // API discovery/combat leave — force chip refresh; stale journal is not enough.
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!, {
    expectChip: /recall|panel|Desku|desku|Vzpom/i,
  });

  const recallChip = page.locator('[data-interaction-id="cellar.panel_recall"]');
  await expect(recallChip).toBeVisible({ timeout: 20_000 });
  const streamSolve = playStreamResponse(page);
  await recallChip.click();
  await streamSolve;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_opened);
  }, { timeout: 30_000 }).toBe(true);

  const solved = await fetchCharacterState(request, token, characterId!);
  expect(solved.quest_flags?.cellar_panel_lore_awarded).toBeTruthy();
  expect(solved.xp).toBeGreaterThanOrEqual(15);

  await leaveCombatIfNeeded(request, token, characterId!, 40);
  await syncCombatOrAdventurePlay(page);

  const corridorChip = page.locator('[data-interaction-id="cellar.passage_to_corridor"]');
  await expect(corridorChip).toBeVisible({ timeout: 20_000 });
  const streamTravel = playStreamResponse(page);
  await corridorChip.click();
  await streamTravel;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);
});