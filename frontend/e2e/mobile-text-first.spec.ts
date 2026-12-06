import { expect, test } from '@playwright/test';
import {
  assertComposerAboveBottomNav,
  assertJournalScrolledToLatest,
  assertLocatorInPageViewport,
  simulateMobileKeyboard,
} from './mobile-helpers.ts';
import {
  ACTION_TEXTBOX,
  SEND_ACTION_BTN,
  completeWizardFighter,
  ensureTelegramHome,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });

test.describe('text-first mobile layout', () => {
  test('keeps the composer visible when the action field is focused (keyboard proxy)', async ({ page }, testInfo) => {
    const telegramId = 740_000_000 + testInfo.workerIndex;
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await ensureTelegramHome(page);
    await completeWizardFighter(page, 'Mobile Layout E2E');

    const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
    const send = page.getByRole('button', { name: SEND_ACTION_BTN });

    await assertComposerAboveBottomNav(page);
    await input.focus();
    await simulateMobileKeyboard(page);

    await assertLocatorInPageViewport(input);
    await assertLocatorInPageViewport(send);
    await assertComposerAboveBottomNav(page);

    await expect(page.locator('.game-screen.text-first')).toBeVisible();
  });

  test('scrolls the journal to the newest beat while the composer stays fixed', async ({ page }, testInfo) => {
    const telegramId = 741_000_000 + testInfo.workerIndex;
    const actionStatuses: number[] = [];
    page.on('response', response => {
      if (response.url().includes('/actions/stream') && response.request().method() === 'POST') {
        actionStatuses.push(response.status());
      }
    });
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await expect(page.getByRole('heading', { name: /adventure awaits/i })).toBeVisible({ timeout: 20_000 });
    await completeWizardFighter(page, 'Mobile Scroll E2E');

    const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
    const journal = page.getByRole('log', { name: /Adventure journal|Dobrodružný deník/i });
    const composer = page.locator('.action-composer-text-first');

    const actions = [
      'listen for movement',
      'inspect the stonework',
      'inspect the old door',
    ];

    for (const action of actions) {
      await expect(input).toBeEnabled({ timeout: 90_000 });
      await input.fill(action);
      await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
      await waitForAdventureComposerIdle(page);
      await expect.poll(
        () => journal.locator('.journal-action').filter({ hasText: action }).count(),
        { timeout: 90_000 },
      ).toBe(1);
      await assertJournalScrolledToLatest(page);
      await assertComposerAboveBottomNav(page);
      const composerBox = await composer.boundingBox();
      expect(composerBox).toBeTruthy();
    }

    await expect.poll(() => actionStatuses.filter(status => status === 200).length, { timeout: 5_000 })
      .toBeGreaterThanOrEqual(actions.length);
    await expect(journal.locator('.journal-beat')).toHaveCount(actions.length);
    await assertJournalScrolledToLatest(page);
  });

  test('uses dynamic viewport height for the narrative column', async ({ page }, testInfo) => {
    const telegramId = 742_000_000 + testInfo.workerIndex;
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await ensureTelegramHome(page);
    await completeWizardFighter(page, 'Mobile Dvh E2E');

    const layout = await page.evaluate(() => {
      const screen = document.querySelector('.game-screen.text-first');
      const illustration = document.querySelector('[data-testid="play-scene-illustration"]');
      const story = document.querySelector('.game-play-story');
      const journal = document.querySelector('.game-screen.text-first .journal-scene');
      const composer = document.querySelector('.action-composer-text-first');
      const storyStyle = story ? window.getComputedStyle(story) : null;
      const journalStyle = journal ? window.getComputedStyle(journal) : null;
      if (!screen || !story || !composer) return null;
      const screenRect = screen.getBoundingClientRect();
      const artRect = illustration?.getBoundingClientRect();
      const storyRect = story.getBoundingClientRect();
      const journalRect = journal?.getBoundingClientRect();
      const composerRect = composer.getBoundingClientRect();
      // Scene-dominant composition: world plate + journal peek own the middle;
      // measuring .game-play-story alone under-counts after illustration grew.
      const worldTop = artRect ? artRect.top : storyRect.top;
      const worldBottom = storyRect.bottom;
      const worldHeight = Math.max(0, worldBottom - worldTop);
      return {
        artHeight: artRect?.height ?? 0,
        storyHeight: storyRect.height,
        worldHeight,
        screenHeight: screenRect.height,
        worldShare: worldHeight / screenRect.height,
        journalHeight: journalRect?.height ?? 0,
        composerTop: composerRect.top,
        worldBottom,
        storyMinHeight: storyStyle?.minHeight ?? '',
        journalMinHeight: journalStyle?.minHeight ?? '',
        sceneDominant: document.querySelector('[data-play-composition="scene-dominant"]') != null,
      };
    });
    expect(layout).toBeTruthy();
    expect(layout!.sceneDominant).toBe(true);
    expect(layout!.artHeight).toBeGreaterThanOrEqual(100);
    expect(
      layout!.storyMinHeight === '0px' || parseFloat(layout!.storyMinHeight) >= 52,
    ).toBeTruthy();
    expect(layout!.journalMinHeight).toBe('0px');
    expect(layout!.worldShare).toBeGreaterThan(0.25);
    expect(layout!.worldHeight).toBeGreaterThan(180);
    expect(layout!.composerTop).toBeGreaterThanOrEqual(layout!.worldBottom - 4);
  });
});
