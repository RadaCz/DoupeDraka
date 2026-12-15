/**
 * Alpha 1.0 — Stage C finale (real Mini App UI, no API journey faking).
 * Wizard → bell quest → mid-reload → bandit refuse moral → Caldus ledger brief →
 * Vault descent → Bell Warden → chapter_one_complete → reload → report to Caldus.
 * Screenshots 320/375/430. Playwright ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  bossLoopSnapshot,
  expandAdventureSceneContext,
  fetchCharacterState,
  syncPlayScreen,
  waitForQuestFlag,
} from './chapter-one-e2e-helpers.ts';
import {
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reloadMidAdventureAndContinueToMarket,
  resumeAdventureAfterReload,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  CELLAR_HEADING,
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'alpha-chapter-ui');
const WIDTHS = [320, 375, 430] as const;
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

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

async function expandSceneContext(page: Page) {
  await expandAdventureSceneContext(page);
}

async function clickInteraction(page: Page, interactionId: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

test('Alpha stage C: Vault descent → Bell Warden → chapter complete (real state)', async ({
  page,
  request,
}, testInfo) => {
  const marks: Record<string, number> = {};
  const phase = (label: string) => {
    marks[label] = Date.now();
  };
  const telegramId = E2E_TELEGRAM_ID.alphaChapterUiStageC + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Alpha Stage Finale');
  phase('wizard');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  let token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 30_000 });
  await waitForAdventureComposerReady(page);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

  await completeBellQuestViaUi(page, request, token, characterId!);
  phase('vault_unlocked');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);
  await expandSceneContext(page);
  await shot(page, 'alpha-finale-vault-unlocked');

  const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
  token = mid.token;
  phase('mid_reload');

  await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
  phase('bandit_moral');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_refused_bandit).toBe(true);
  await expandSceneContext(page);
  await shot(page, 'alpha-finale-bandit-refuse');

  await presentLedgerToCaldusViaUi(page, request, token, characterId!);
  phase('ledger');
  await waitForQuestFlag(request, token, characterId!, 'vault_briefed_bandits');

  await recoverAtSafeHubViaUi(page, request, token, characterId!);
  await completeVaultDescentViaUi(page, request, token, characterId!);
  phase('vault_descent');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);

  // Optional vault moral if the captive chip is still available after descent.
  if (/Vault of Echoes|Krypt echa/i.test(state.location ?? '') && !state.in_combat) {
    await syncPlayScreen(page);
    const freeChip = page.locator('[data-interaction-id="vault.free_prisoner"]');
    if (await freeChip.isVisible().catch(() => false)) {
      await clickInteraction(page, 'vault.free_prisoner');
      state = await fetchCharacterState(request, token, characterId!);
      expect(state.quest_flags?.mc_freed_prisoner).toBeTruthy();
    }
  }
  await expandSceneContext(page);
  await shot(page, 'alpha-finale-vault-ready');

  await recoverAtSafeHubViaUi(page, request, token, characterId!);
  token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
  phase('boss');
  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.quest_flags?.chapter_one_complete,
    bossLoopSnapshot(state, 0, 'pre_reload'),
  ).toBe(true);

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(/Chapter complete|bells fall silent|Warden|kapitol|Strážce/i, {
    timeout: 60_000,
  });
  await expandSceneContext(page);
  await shot(page, 'alpha-finale-chapter-complete');

  await reloadAndAssertChapterComplete(page, request, initData, characterId!);
  phase('reload');
  await expandSceneContext(page);
  await shot(page, 'alpha-finale-after-reload');

  // Meaningful ending: tell Caldus the Warden fell (existing shrine handler).
  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  await expandSceneContext(page);
  const reportChip = page.locator('[data-interaction-id="shrine.report_warden_victory"]');
  if (await reportChip.isVisible().catch(() => false)) {
    await clickInteraction(page, 'shrine.report_warden_victory');
  } else {
    const topic = page.getByRole('button', { name: /Tell Caldus the Warden fell|Řekni Caldusovi/i });
    if (await topic.first().isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await topic.first().click();
      await stream;
      await waitForAdventureComposerIdle(page);
    } else {
      await submitAdventureAction(page, 'talk to Caldus about the Bell Warden');
    }
  }
  await waitForQuestFlag(request, token, characterId!, 'caldus_warden_victory_reported');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(state.quest_flags?.mc_refused_bandit).toBeTruthy();
  const journalAfterReport = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journalAfterReport).toContainText(
    /hard justice|refused a wounded|debt trail|Nib|odmít|bandit/i,
    { timeout: 30_000 },
  );
  await expandSceneContext(page);
  const endingText = await page.getByTestId('adventure-scene-context').innerText();
  const endingProse = `${endingText}\n${await journalAfterReport.innerText()}`;
  expect(endingProse).toMatch(/Caldus|rhythm|rytmus|deeper|hlubš|chapter|kapitol/i);
  // Stage C refuse path must still shape the ending (scene echo and/or journal).
  expect(endingProse).toMatch(/hard justice|odmít|refused|bandit|merc(y|i)|debt|spravedln/i);

  // The persistent scene toggle must remain physically tappable at supported
  // phone widths after a long, scrolled chapter-complete journey.
  const endingScene = page.getByTestId('adventure-scene-context');
  const sceneToggle = endingScene.getByRole('button', {
    name: /Scene details|Detaily scény|Details|Detaily|Show scene|Zobrazit scénu|Hide details|Skrýt detaily/i,
  });
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 812 });
    await expect(sceneToggle).toBeVisible();
    await expect(sceneToggle).toBeEnabled();
    if (await sceneToggle.getAttribute('aria-expanded') === 'true') {
      await sceneToggle.click();
      await expect(sceneToggle).toHaveAttribute('aria-expanded', 'false');
    }
    await sceneToggle.click();
    await expect(sceneToggle).toHaveAttribute('aria-expanded', 'true');
  }
  await page.setViewportSize({ width: 430, height: 812 });
  await shot(page, 'alpha-finale-caldus-ending');

  // Ending survives another reload.
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const afterEndingReload = await fetchCharacterState(request, token, characterId!);
  expect(afterEndingReload.quest_flags?.chapter_one_complete).toBe(true);
  expect(afterEndingReload.quest_flags?.caldus_warden_victory_reported).toBe(true);

  const order = Object.keys(marks);
  const timings = order.map((key, index) => {
    const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
    return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
  });
  console.info(`[alpha-stage-c] ${timings.join(' ')}`);
});
