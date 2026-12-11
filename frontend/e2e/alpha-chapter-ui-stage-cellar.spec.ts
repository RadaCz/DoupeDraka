/**
 * Alpha 1.0 — Stage A (real Mini App UI, not preview HTML).
 * Wizard → Whispering Cellar → free-text panel inspect → Scene Context + composer
 * readable at 320/375/430 with live engine state. Playwright ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page, type Response } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  journalHasResolutionBeat,
  BELL_CHORUS_BEAT_MATCH,
} from './chapter-one-e2e-helpers.ts';
import {
  assertCaldusWardenReportJournalEcho,
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  freeVaultCaptiveViaUi,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reportWardenVictoryToCaldusViaUi,
  resumeAdventureAfterReload,
} from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  SEND_ACTION_BTN,
  MAIN_NAV,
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
test.setTimeout(600_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'alpha-chapter-ui');
const WIDTHS = [320, 375, 430] as const;
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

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

async function assertPersistedEventsAfterReload(
  request: Parameters<typeof fetchCharacterEvents>[0],
  token: string,
  characterId: string,
  beforeIds: number[],
) {
  const after = await fetchCharacterEvents(request, token, characterId, 80);
  expect(after.map((row) => row.id)).toEqual(beforeIds);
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
 * Wizard spine with Alpha reload honesty — shared UI journey helpers, beats on persisted events.
 * Keeps overview ↔ adventure hub navigation + Caldus report screenshots; not a full class matrix.
 */
test('Wizard: defeats the Bell Warden, tells Caldus, leaves, and comes back', async ({
  page,
  request,
}) => {
  test.setTimeout(420_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.chapterOneWizardOpening);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Lyra Opening');
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  let token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('wizard');
  expect(state.known_spells ?? []).toContain('Fire Bolt');
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();

  await sendComposer(page, 'Prohlédnu si škrábance kolem desky.');
  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.quest_flags?.cellar_panel_marked || state.quest_flags?.disc_clue_whispering_cellar,
  ).toBeTruthy();

  await completeBellQuestViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);

  const idsAfterBell = (await fetchCharacterEvents(request, token, characterId!, 80)).map((row) => row.id);
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  token = await apiTelegramToken(request, initData);
  await assertPersistedEventsAfterReload(request, token, characterId!, idsAfterBell);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
  await presentLedgerToCaldusViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
  expect(state.quest_flags?.mc_refused_bandit).toBe(true);

  await recoverAtSafeHubViaUi(page, request, token, characterId!);
  await completeVaultDescentViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.chapter_one_complete).not.toBe(true);

  await freeVaultCaptiveViaUi(page, request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  token = await apiTelegramToken(request, initData);
  const freed = await fetchCharacterState(request, token, characterId!);
  expect(freed.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(freed.quest_flags?.chapter_one_complete).not.toBe(true);

  token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.chapter_one_complete).toBe(true);

  const eventsAfterBoss = await fetchCharacterEvents(request, token, characterId!, 200);
  expect(journalHasResolutionBeat(eventsAfterBoss, BELL_CHORUS_BEAT_MATCH)).toBe(true);

  await reloadAndAssertChapterComplete(page, request, initData, characterId!, {
    pathFlags: ['mc_refused_bandit', 'mc_freed_prisoner'],
  });

  await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
  await assertCaldusWardenReportJournalEcho(page, request, token, characterId!);

  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  token = await apiTelegramToken(request, initData);
  expect((await fetchCharacterState(request, token, characterId!)).quest_flags?.caldus_warden_victory_reported).toBe(true);
  await shot(page, 'wizard-caldus-told');

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  const caldusReturnEvents = await fetchCharacterEvents(request, token, characterId!, 200);
  expect(
    journalHasResolutionBeat(caldusReturnEvents, BELL_CHORUS_BEAT_MATCH),
    'Bell Chorus must stay on persisted events after Caldus report and reload',
  ).toBe(true);
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|deeper rhythm|osvobo|hlubš/i,
    { timeout: 20_000 },
  );

  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: /^Overview$|^Přehled$|^Home$/i }).click();
  await expect(page.getByTestId('overview-fantasy-screen')).toBeVisible({ timeout: 20_000 });
  await expect(journal).toHaveCount(0);

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  token = await apiTelegramToken(request, initData);
  const returned = await fetchCharacterState(request, token, characterId!);
  expect(returned.quest_flags?.chapter_one_complete).toBe(true);
  expect(returned.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(returned.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|deeper rhythm|osvobo|hlubš/i,
    { timeout: 20_000 },
  );
});