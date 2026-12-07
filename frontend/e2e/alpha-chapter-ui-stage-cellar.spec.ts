/**
 * Alpha 1.0 — Stage A (real Mini App UI, not preview HTML).
 * Wizard → Whispering Cellar → free-text panel inspect → Scene Context + composer
 * readable at 320/375/430 with live engine state. Playwright ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page, type Response } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen, waitForQuestFlag, type CharacterSnapshot } from './chapter-one-e2e-helpers.ts';
import {
  completeBanditEvidenceAndRefuseViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  presentLedgerToCaldusViaUi,
  reloadAndAssertChapterComplete,
  recoverAtSafeHubViaUi,
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  resumeAdventureAfterReload,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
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
  MAIN_NAV,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(600_000);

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
 * Sequential slice through the freed captive, the Bell Warden, then telling Caldus.
 * Chapter complete and that report survive reload, and they are still there after
 * leaving for the hub and coming back to the adventure. Not a claim that every class is finished.
 * Auth/state reads only. No API story fixtures.
 */
test('Wizard: defeats the Bell Warden, tells Caldus, leaves, and comes back', async ({ page, request }) => {
  test.setTimeout(720_000);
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

  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  await submitAdventureAction(page, 'talk to Caldus');
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_accepted');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_quest_accepted).toBe(true);
  expect(inventoryHasShrineBell(state)).toBe(false);
  await expect(page.getByRole('log', { name: /adventure journal|dobrodru/i })).toContainText(
    /Caldus|zvon|bell|Goblin Market|quest|úkol/i,
  );

  await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
  const nib = page.locator('[data-interaction-id="market.ask_nib_bell"]');
  if (await nib.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await nib.click();
    await stream;
    await waitForAdventureComposerIdle(page);
  } else {
    await submitAdventureAction(page, 'ask Nib about the shrine bell');
  }
  await waitForQuestFlag(request, token, characterId!, 'bell_acquired');
  state = await fetchCharacterState(request, token, characterId!);
  expect(inventoryHasShrineBell(state), 'Nib should hand the shrine bell to the wizard').toBe(true);
  expect(/Goblin Market|Gobliní trh/i.test(state.location ?? '')).toBeTruthy();

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const withBell = await fetchCharacterState(request, token, characterId!);
  expect(withBell.character_class).toBe('wizard');
  expect(withBell.quest_flags?.bell_quest_accepted).toBe(true);
  expect(withBell.quest_flags?.bell_acquired).toBe(true);
  expect(inventoryHasShrineBell(withBell)).toBe(true);
  expect(withBell.quest_flags?.bell_quest_complete).not.toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine|Forgotten|Svatyn/i);
  const returnBell = page.locator('[data-interaction-id="shrine.return_bell"]');
  if (await returnBell.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await returnBell.click();
    await stream;
    await waitForAdventureComposerIdle(page);
  } else {
    await submitAdventureAction(page, 'return the shrine bell to Caldus');
  }
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_complete');
  state = await fetchCharacterState(request, token, characterId!);
  expect(inventoryHasShrineBell(state), 'Returning the bell should take it out of the pack').toBe(false);
  expect(state.quest_flags?.vault_unlocked).not.toBe(true);

  const vaultTalk = page.locator('[data-interaction-id="shrine.talk_caldus_vault"]');
  if (await vaultTalk.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await vaultTalk.click();
    await stream;
    await waitForAdventureComposerIdle(page);
  } else {
    await submitAdventureAction(page, 'talk to Caldus about the vault of echoes');
  }
  await waitForQuestFlag(request, token, characterId!, 'vault_unlocked');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_hint_given).toBe(true);
  expect(/Shrine|Forgotten|Svatyn/i.test(state.location ?? '')).toBeTruthy();

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const unlocked = await fetchCharacterState(request, token, characterId!);
  expect(unlocked.character_class).toBe('wizard');
  expect(unlocked.quest_flags?.bell_quest_complete).toBe(true);
  expect(unlocked.quest_flags?.vault_unlocked).toBe(true);
  expect(inventoryHasShrineBell(unlocked)).toBe(false);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bandit_shrine_evidence).toBeTruthy();
  expect(state.quest_flags?.mc_refused_bandit).toBeTruthy();
  expect(state.quest_flags?.vault_unlocked).toBe(true);

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const refused = await fetchCharacterState(request, token, characterId!);
  expect(refused.character_class).toBe('wizard');
  expect(refused.quest_flags?.bandit_shrine_evidence).toBeTruthy();
  expect(refused.quest_flags?.mc_refused_bandit).toBeTruthy();
  expect(refused.quest_flags?.vault_unlocked).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await presentLedgerToCaldusViaUi(page, request, token, characterId!);
  await waitForQuestFlag(request, token, characterId!, 'vault_briefed_bandits');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_briefed_bandits).toBeTruthy();
  expect(/Shrine|Forgotten|Svatyn/i.test(state.location ?? '')).toBeTruthy();

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  // Each reload signs the Mini App in again. Five API keys are kept, so this
  // long playpass drops the original inspect token. Read with a fresh login.
  const readToken = await apiTelegramToken(request, initData);
  const briefed = await fetchCharacterState(request, readToken, characterId!);
  expect(briefed.character_class).toBe('wizard');
  expect(briefed.quest_flags?.vault_briefed_bandits).toBeTruthy();
  expect(briefed.quest_flags?.mc_refused_bandit).toBeTruthy();
  expect(briefed.quest_flags?.vault_unlocked).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await recoverAtSafeHubViaUi(page, request, readToken, characterId!);
  await completeVaultDescentViaUi(page, request, readToken, characterId!);
  state = await fetchCharacterState(request, readToken, characterId!);
  expect(state.level).toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);
  expect(state.quest_flags?.chapter_one_complete).not.toBe(true);
  expect(state.in_combat).toBeFalsy();

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  let playToken = await apiTelegramToken(request, initData);
  const descended = await fetchCharacterState(request, playToken, characterId!);
  expect(descended.character_class).toBe('wizard');
  expect(descended.level).toBeGreaterThanOrEqual(3);
  expect(descended.quest_flags?.vault_first_descent_story_awarded).toBe(true);
  expect(descended.quest_flags?.vault_briefed_bandits).toBeTruthy();
  expect(descended.quest_flags?.chapter_one_complete).not.toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  if (!/Vault of Echoes|Krypt echa/i.test(descended.location ?? '')) {
    await mapTravelHandlingCombat(page, request, playToken, characterId!, /Vault of Echoes|Krypt echa/i);
  }
  await syncPlayScreen(page);
  if (!descended.quest_flags?.vault_falling_stones_triggered) {
    await submitAdventureAction(page, 'search the vault');
  }
  state = await fetchCharacterState(request, playToken, characterId!);
  if ((state.hp ?? 1) <= 0 || state.in_combat) {
    await recoverAtSafeHubViaUi(page, request, playToken, characterId!);
    playToken = await apiTelegramToken(request, initData);
    await mapTravelHandlingCombat(page, request, playToken, characterId!, /Vault of Echoes|Krypt echa/i);
    state = await fetchCharacterState(request, playToken, characterId!);
  }
  expect(state.quest_flags?.vault_falling_stones_triggered, 'Searching the vault should drop the stones').toBeTruthy();
  expect(state.quest_flags?.mc_freed_prisoner).not.toBe(true);
  await syncPlayScreen(page);

  const freeChip = page.locator('[data-interaction-id="vault.free_prisoner"]');
  await expect(freeChip, 'Falling stones should surface the captive choice').toBeVisible({ timeout: 20_000 });
  await dismissTurnMomentIfPresent(page);
  const stream = playStreamResponse(page);
  await freeChip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
  await waitForQuestFlag(request, playToken, characterId!, 'mc_freed_prisoner');
  state = await fetchCharacterState(request, playToken, characterId!);
  expect(state.quest_flags?.mc_abandoned_prisoner).not.toBe(true);
  expect(state.quest_flags?.chapter_one_complete).not.toBe(true);

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  playToken = await apiTelegramToken(request, initData);
  const freed = await fetchCharacterState(request, playToken, characterId!);
  expect(freed.character_class).toBe('wizard');
  expect(freed.level).toBeGreaterThanOrEqual(3);
  expect(freed.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(freed.quest_flags?.mc_abandoned_prisoner).not.toBe(true);
  expect(freed.quest_flags?.vault_first_descent_story_awarded).toBe(true);
  expect(freed.quest_flags?.chapter_one_complete).not.toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await recoverAtSafeHubViaUi(page, request, playToken, characterId!);
  playToken = await defeatBellWardenViaUiOnly(page, request, playToken, characterId!, initData);
  state = await fetchCharacterState(request, playToken, characterId!);
  expect(state.quest_flags?.chapter_one_complete).toBe(true);
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(state.in_combat).toBeFalsy();
  expect(state.character_class).toBe('wizard');

  await reloadAndAssertChapterComplete(page, request, initData, characterId!);
  const finished = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(finished.character_class).toBe('wizard');
  expect(finished.quest_flags?.chapter_one_complete).toBe(true);
  expect(finished.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  const reportToken = await apiTelegramToken(request, initData);
  await mapTravelHandlingCombat(page, request, reportToken, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  const beforeReport = await fetchCharacterState(request, reportToken, characterId!);
  if (!beforeReport.quest_flags?.caldus_warden_victory_reported) {
    const reportChip = page.locator('[data-interaction-id="shrine.report_warden_victory"]');
    if (await reportChip.isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await reportChip.click();
      await stream;
      await waitForAdventureComposerIdle(page);
    } else {
      await submitAdventureAction(page, 'talk to Caldus about the Bell Warden');
    }
  }
  await waitForQuestFlag(request, reportToken, characterId!, 'caldus_warden_victory_reported');
  state = await fetchCharacterState(request, reportToken, characterId!);
  expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(state.quest_flags?.chapter_one_complete).toBe(true);
  const journal = page.getByRole('log', { name: /adventure journal|dobrodru/i });
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|deeper rhythm|osvobo|hlubš/i,
    { timeout: 20_000 },
  );

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const told = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(told.character_class).toBe('wizard');
  expect(told.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(told.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(told.quest_flags?.chapter_one_complete).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
  await shot(page, 'wizard-caldus-told');

  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: /^Overview$|^Přehled$|^Home$/i }).click();
  await expect(page.getByTestId('overview-fantasy-screen')).toBeVisible({ timeout: 20_000 });
  await expect(journal).toHaveCount(0);

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  const returned = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(returned.character_class).toBe('wizard');
  expect(returned.location).toBe(told.location);
  expect(returned.quest_flags?.chapter_one_complete).toBe(true);
  expect(returned.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(returned.quest_flags?.mc_abandoned_prisoner).not.toBe(true);
  expect(returned.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|deeper rhythm|osvobo|hlubš/i,
    { timeout: 20_000 },
  );
});

function inventoryHasShrineBell(state: CharacterSnapshot): boolean {
  return (state.inventory ?? []).some(item => {
    const label = typeof item === 'string'
      ? item
      : String((item as { name?: unknown }).name ?? '');
    return /shrine bell|chrámový zvon|chramovy zvon/i.test(label);
  });
}
