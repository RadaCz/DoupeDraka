/**
 * Alpha 1.0 — Stage A (real Mini App UI, not preview HTML).
 * Wizard → Whispering Cellar → free-text panel inspect → Scene Context + composer
 * readable at 320/375/430 with live engine state. Playwright ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page, type Response } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import { dismissTurnMomentIfPresent, resumeAdventureAfterReload } from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeWizardFighter,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'alpha-chapter-ui');
const WIDTHS = [320, 375, 430] as const;

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

async function shot(page: Page, name: string) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 812 });
    await page.waitForTimeout(160);
    await page.screenshot({
      path: join(SHOT_DIR, `${name}-${width}px.png`),
      fullPage: true,
    });
  }
}

async function sendComposer(page: Page, text: string): Promise<Response> {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  const response = await pending;
  await waitForAdventureComposerIdle(page);
  return response;
}

test('Alpha stage A: cellar Play UI after free-text inspect (real state)', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.alphaChapterUi + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Alpha Stage Cellar');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 30_000 });
  await waitForAdventureComposerReady(page);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();

  await sendComposer(page, 'Prohlédnu si škrábance kolem desky.');
  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.quest_flags?.cellar_panel_marked || state.quest_flags?.disc_clue_whispering_cellar,
    'Cellar free-text inspect should mark the panel clue via existing engine discovery',
  ).toBeTruthy();

  const worldLocation = page.getByTestId('play-world-location');
  await expect(worldLocation).toBeVisible();
  await expect(page.locator('.play-location-badge')).toHaveCount(0);
  const locationBox = await worldLocation.boundingBox();
  expect(locationBox, 'world-stage location title should render with size').toBeTruthy();
  expect(locationBox!.width).toBeGreaterThan(40);
  expect(locationBox!.width).toBeLessThanOrEqual(430);

  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible();
  await expect(scene).toHaveClass(/play-situation/);
  await expect(page.getByRole('textbox', { name: ACTION_TEXTBOX })).toBeVisible();

  // Reload must keep panel clue + cellar location (Alpha persistence honesty).
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 30_000 });
  const reloaded = await fetchCharacterState(request, token, characterId!);
  expect(/Whispering Cellar|Šeptající/i.test(reloaded.location ?? '')).toBeTruthy();
  expect(
    reloaded.quest_flags?.cellar_panel_marked || reloaded.quest_flags?.disc_clue_whispering_cellar,
  ).toBeTruthy();
  const activeAfterReload = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(activeAfterReload).toBe(characterId);

  await shot(page, 'alpha-cellar-after-inspect');
});

/**
 * Opening slice of the owner chapter list only: wizard create → cellar panel →
 * hidden passage → reload in the corridor. Not the Bell Warden, not the whole chapter.
 * Auth/state reads only. No API story fixtures.
 */
test('Wizard opening: create, open the cellar panel, reach the corridor, reload', async ({ page, request }) => {
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.chapterOneWizardOpening);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Lyra Opening');
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('wizard');
  expect(state.known_spells ?? []).toContain('Fire Bolt');
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();

  await sendComposer(page, 'Prohlédnu si škrábance kolem desky.');
  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.quest_flags?.cellar_panel_marked || state.quest_flags?.disc_clue_whispering_cellar,
  ).toBeTruthy();

  for (let attempt = 0; attempt < 8 && !state.quest_flags?.cellar_panel_opened; attempt += 1) {
    expect(state.in_combat, 'Working the panel pins should stay out of combat').toBeFalsy();
    const chip = page.locator('[data-interaction-id="cellar.panel_dex"]');
    if (await chip.isVisible().catch(() => false)) {
      await dismissTurnMomentIfPresent(page);
      const stream = playStreamResponse(page);
      await chip.click();
      await stream;
      await waitForAdventureComposerIdle(page);
      await dismissTurnMomentIfPresent(page);
    } else {
      await sendComposer(page, 'work the panel mechanism');
    }
    state = await fetchCharacterState(request, token, characterId!);
  }
  expect(state.quest_flags?.cellar_panel_opened, 'Dexterity work should open the cellar panel').toBe(true);

  const passage = page.locator('[data-interaction-id="cellar.passage_to_corridor"]');
  if (await passage.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await passage.click();
    await stream;
    await waitForAdventureComposerIdle(page);
  } else {
    await sendComposer(page, 'travel to The Sunken Corridor');
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(/Sunken Corridor|Potopen/i.test(state.location ?? '')).toBeTruthy();
  expect(state.quest_flags?.cellar_panel_opened).toBe(true);
  await expect(page.getByTestId('play-world-location')).toContainText(/Sunken Corridor|Potopen/i);

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const reloaded = await fetchCharacterState(request, token, characterId!);
  expect(reloaded.character_class).toBe('wizard');
  expect(reloaded.known_spells ?? []).toContain('Fire Bolt');
  expect(/Sunken Corridor|Potopen/i.test(reloaded.location ?? '')).toBeTruthy();
  expect(reloaded.quest_flags?.cellar_panel_opened).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
  await shot(page, 'wizard-opening-corridor');
});
