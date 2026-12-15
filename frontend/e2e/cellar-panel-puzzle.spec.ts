import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
} from './chapter-one-e2e-helpers.ts';
import { completeCellarPanelViaUi } from './chapter-one-complete-ui-helpers.ts';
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
 * Cellar panel journey: inspect → one force attempt → legal alternative if needed → persist → travel.
 * Every interaction is through the Mini App; API calls only read persisted state.
 */
test('cellar panel: discover → force open → persist → travel to corridor', async ({ page, request }, testInfo) => {
  const telegramId = 765_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await page.setViewportSize({ width: 320, height: 640 });

  await completeWizardFighter(page, 'Cellar Panel');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByTestId('play-world-location').or(
    page.getByRole('heading', { name: CELLAR_HEADING }),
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

  const sceneDetails = page.getByRole('button', { name: /Scene details|Podrobnosti scény/i });
  await expect(sceneDetails).toBeVisible();
  await sceneDetails.click();
  const sceneContext = page.getByTestId('adventure-scene-context');
  await expect(sceneContext).toHaveClass(/is-open/);
  await expect(sceneContext.getByTestId('play-situation-risk')).toContainText(/A miss spends this approach/i);
  await expect(sceneContext.getByTestId('play-situation-risk')).toContainText(/Noise may draw a threat/i);
  await expect(sceneContext.getByTestId('play-situation-risk')).toContainText(/survey to find a way in without a roll/i);
  await expect(sceneContext.getByTestId('scene-context-approaches')).toContainText(/miss spends this approach/i);
  const forceApproach = page.getByTestId('scene-approach-cellar.panel_force');
  await expect(forceApproach).toBeVisible();
  const forceBounds = await forceApproach.boundingBox();
  expect(forceBounds?.width).toBeGreaterThan(0);

  // Listen must inform without opening (M1.3 contract).
  const listenInput = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await listenInput.fill('Zaposlouchám se.');
  const streamListen = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  await streamListen;
  await waitForAdventureComposerIdle(page);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_opened).toBeFalsy();

  await completeCellarPanelViaUi(page, request, token, characterId!, 'cellar.panel_force');

  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return Boolean(next.quest_flags?.cellar_panel_opened);
  }, { timeout: 45_000 }).toBe(true);

  const solved = await fetchCharacterState(request, token, characterId!);
  expect(
    solved.quest_flags?.cellar_panel_force_spent || solved.quest_flags?.cellar_panel_noise_alert,
    'The preferred Athletics attempt must either be spent on a miss or leave its disclosed noise consequence on success.',
  ).toBeTruthy();
  expect(solved.quest_flags?.cellar_panel_lore_awarded).toBeTruthy();
  expect(solved.xp).toBeGreaterThanOrEqual(15);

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
