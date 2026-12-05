import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  leaveCombatIfNeeded,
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
  ACTION_TEXTBOX,
  SEND_ACTION_BTN,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

/**
 * Cellar panel journey aligned with Open Intent M1.3:
 * inspect → force (Athletics) via real UI — no API flag seeding for opened panel.
 */
test('cellar panel: discover → force open → persist → travel to corridor', async ({ page, request }, testInfo) => {
  const telegramId = 765_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeWizardFighter(page, 'Cellar Panel');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.locator('.play-immersive-place').filter({ hasText: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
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

  // Listen must inform without opening (M1.3 contract).
  const listenInput = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await listenInput.fill('Zaposlouchám se.');
  const streamListen = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  await streamListen;
  await waitForAdventureComposerIdle(page);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_opened).toBeFalsy();

  // Force open via existing force interaction (Athletics). Retry through combat noise if needed.
  for (let attempt = 0; attempt < 8; attempt += 1) {
    state = await fetchCharacterState(request, token, characterId!);
    if (state.quest_flags?.cellar_panel_opened) break;
    if (state.in_combat) {
      await leaveCombatIfNeeded(request, token, characterId!, 40);
      await syncCombatOrAdventurePlay(page);
      continue;
    }
    const forceChip = page.locator('[data-interaction-id="cellar.panel_force"]');
    if (await forceChip.count()) {
      await expect(forceChip).toBeVisible({ timeout: 15_000 });
      const streamForce = playStreamResponse(page);
      await forceChip.click();
      await streamForce;
      await waitForAdventureComposerIdle(page);
    } else {
      await listenInput.fill('Zapřu se do kamene ramenem.');
      const streamForceText = playStreamResponse(page);
      await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
      await streamForceText;
      await waitForAdventureComposerIdle(page);
    }
  }

  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return Boolean(next.quest_flags?.cellar_panel_opened);
  }, { timeout: 45_000 }).toBe(true);

  const solved = await fetchCharacterState(request, token, characterId!);
  expect(solved.quest_flags?.cellar_panel_lore_awarded).toBeTruthy();
  expect(solved.xp).toBeGreaterThanOrEqual(15);

  await leaveCombatIfNeeded(request, token, characterId!, 40);
  await syncCombatOrAdventurePlay(page);

  // Prefer stable interaction id; fall back to travel label if chip key is generic travel.
  const corridorChip = page.locator('[data-interaction-id="cellar.passage_to_corridor"]').or(
    page.getByRole('button', { name: /Travel to The Sunken Corridor|Cesta do Potopen/i }),
  );
  await expect(corridorChip.first()).toBeVisible({ timeout: 20_000 });
  const streamTravel = playStreamResponse(page);
  await corridorChip.first().click();
  await streamTravel;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return next.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);
});
