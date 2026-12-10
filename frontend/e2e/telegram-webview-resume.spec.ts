/**
 * Mini App close/reopen resume — best-effort automation only.
 * Playwright + mocked Telegram WebApp + real API; same browser context keeps
 * localStorage/sessionStorage across reload / about:blank → return.
 * **Not** a substitute for physical Telegram WebView (see docs/TELEGRAM_PHONE_QA.md N3–N6).
 */
import { expect, test } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import { ACTION_TEXTBOX, CELLAR_HEADING, SEND_ACTION_BTN } from './lib/labels.ts';
import { assertContinueMapQuestsNav, resumeAdventureAfterReload } from './lib/navigation.ts';
import { PENDING_TURN_RETRY_NAME, playStreamResponse } from './lib/pending-turn.ts';
import { assertRetryControlReceivesPointerOnMobileWidths } from './lib/mobile-layout.ts';
import {
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './lib/waits.ts';
import {
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebAppReturning,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

/** Playwright may normalize header names to lowercase; app sends Idempotency-Key. */
function idempotencyKeyFromRouteHeaders(headers: { [key: string]: string }): string | undefined {
  for (const [name, value] of Object.entries(headers)) {
    if (name.toLowerCase() === 'idempotency-key' && value) return value;
  }
  return undefined;
}

test.describe.configure({ mode: 'serial' });
test.setTimeout(240_000);

test('kill simulation: about:blank return keeps hero, location, and journal state', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.alphaChapterUi + 9_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);

  await mockTelegramWebAppReturning(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'WebView Resume Kill');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await waitForAdventureComposerReady(page);
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await input.fill('Prohlédnu si škrábance kolem desky.');
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  await pending;
  await waitForAdventureComposerIdle(page);

  const before = await fetchCharacterState(request, token, characterId!);
  expect(/Whispering Cellar|Šeptající/i.test(before.location ?? '')).toBeTruthy();
  const clueBefore =
    before.quest_flags?.cellar_panel_marked || before.quest_flags?.disc_clue_whispering_cellar;

  await page.goto('about:blank');
  await page.goto('/', { waitUntil: 'domcontentloaded' });

  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 45_000 });
  await assertContinueMapQuestsNav(page);
  await waitForAdventureComposerReady(page);

  const storedId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(storedId).toBe(characterId);

  const after = await fetchCharacterState(request, token, characterId!);
  expect(after.location).toBe(before.location);
  expect(after.hp).toBe(before.hp);
  expect(after.gold).toBe(before.gold);
  expect(
    after.quest_flags?.cellar_panel_marked || after.quest_flags?.disc_clue_whispering_cellar,
  ).toBe(clueBefore);
});

test('kill simulation: pending turn survives reload and retry reuses idempotency key', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.idempotencyRetry + 9_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  const seenKeys: string[] = [];
  let streamPosts = 0;

  await mockTelegramWebAppReturning(page, initData);
  await page.route('**/actions/stream', async route => {
    if (route.request().method() !== 'POST') {
      await route.continue();
      return;
    }
    streamPosts += 1;
    const key = idempotencyKeyFromRouteHeaders(route.request().headers());
    if (key) seenKeys.push(key);
    if (streamPosts === 1) {
      await route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ detail: 'Simulated mid-stream drop' }),
      });
      return;
    }
    await route.continue();
  });

  await page.goto('/');
  await completeWizardFighter(page, 'WebView Pending Resume');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  await waitForAdventureComposerReady(page);

  const composer = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  const actionText = 'prozkoumat sklep';
  await composer.fill(actionText);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();

  await expect(
    page.getByText(/Poslední akce se možná nedokončila|Last action may not have finished/i),
  ).toBeVisible({ timeout: 25_000 });

  const pendingBeforeReload = await page.evaluate(() => sessionStorage.getItem('pending_action_v1'));
  expect(pendingBeforeReload).toContain(characterId);
  expect(pendingBeforeReload).toContain(actionText);

  await page.reload({ waitUntil: 'domcontentloaded' });
  await resumeAdventureAfterReload(page);
  await expect(page.locator('.pending-turn-recovery')).toBeVisible({ timeout: 45_000 });

  const pendingAfterReload = await page.evaluate(() => sessionStorage.getItem('pending_action_v1'));
  expect(pendingAfterReload).toBe(pendingBeforeReload);

  const retryBtn = page
    .locator('.pending-turn-recovery')
    .getByRole('button', { name: PENDING_TURN_RETRY_NAME });
  await expect(retryBtn).toBeEnabled();
  await assertRetryControlReceivesPointerOnMobileWidths(page, retryBtn);
  await page.setViewportSize({ width: 390, height: 664 });
  // Real click only — no force: true; product CSS keeps illustration from intercepting hits.
  const retryStream = page.waitForResponse(
    response => response.url().includes('/actions/stream')
      && response.request().method() === 'POST',
    { timeout: 90_000 },
  );
  await retryBtn.click();
  await retryStream;
  await waitForAdventureComposerIdle(page);

  expect(seenKeys.length).toBeGreaterThanOrEqual(2);
  expect(seenKeys[0]).toBeTruthy();
  expect(seenKeys[0]).toBe(seenKeys[1]);
});

test('fresh context: same Telegram user reloads first hero without prior localStorage', async ({
  browser,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.alphaChapterUi + 19_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  const token = await apiTelegramToken(request, initData);

  const setup = await browser.newContext();
  const setupPage = await setup.newPage();
  await mockTelegramWebAppReturning(setupPage, initData);
  await setupPage.goto('/');
  await completeWizardFighter(setupPage, 'Cold Start Proof');
  const characterId = await setupPage.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  await setup.close();

  const cold = await browser.newContext();
  const coldPage = await cold.newPage();
  await mockTelegramWebAppReturning(coldPage, initData);
  await coldPage.goto('/');
  await coldPage.evaluate(() => {
    localStorage.removeItem('active_character_id');
  });
  await coldPage.reload({ waitUntil: 'domcontentloaded' });
  await resumeAdventureAfterReload(coldPage);
  await waitForAdventureComposerReady(coldPage);
  await expect(coldPage.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({
    timeout: 45_000,
  });

  const restoredId = await coldPage.evaluate(() => localStorage.getItem('active_character_id'));
  expect(restoredId).toBe(characterId);

  const state = await fetchCharacterState(request, token, characterId!);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();
  await cold.close();
});