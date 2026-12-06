/**
 * Mini App close/reopen resume — best-effort automation only.
 * Playwright + mocked Telegram WebApp + real API; same browser context keeps
 * localStorage/sessionStorage across reload / about:blank → return.
 * **Not** a substitute for physical Telegram WebView (see docs/TELEGRAM_PHONE_QA.md N3–N6).
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import { resumeAdventureAfterReload } from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  MAIN_NAV,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebAppReturning,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';

async function openAdventureAfterBootstrap(page: Page) {
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 25_000 }).catch(() => false)) {
    await continueBtn.click();
    return;
  }
  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
}
import { E2E_TELEGRAM_ID } from './test-config.ts';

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
    const key = route.request().headers()['idempotency-key'];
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
  await openAdventureAfterBootstrap(page);
  await expect(page.locator('.pending-turn-recovery')).toBeVisible({ timeout: 45_000 });

  const pendingAfterReload = await page.evaluate(() => sessionStorage.getItem('pending_action_v1'));
  expect(pendingAfterReload).toBe(pendingBeforeReload);

  await page.getByRole('button', { name: /Zkusit znovu|Try again/i }).first().click();
  await waitForAdventureComposerIdle(page);

  expect(seenKeys.length).toBeGreaterThanOrEqual(2);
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
  await openAdventureAfterBootstrap(coldPage);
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