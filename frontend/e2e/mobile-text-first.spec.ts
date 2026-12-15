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

    await page.setViewportSize({ width: 320, height: 760 });
    const mainNavigation = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    await mainNavigation.getByRole('button', { name: /^More$|^Více$/i }).click();
    await expect(page.getByRole('heading', { name: /^More$|^Více$/i })).toBeVisible();
    await page.getByRole('button', { name: /Journal.*Story and action history|Deník.*Příběh a historie/i }).click();
    await expect(page.getByTestId('journal-fantasy-screen')).toBeVisible();
    const jumpToLatest = page.getByRole('link', { name: /jump to latest entry/i });
    await expect(jumpToLatest).toBeVisible();
    await jumpToLatest.click();
    const latestEntry = page.locator('#journal-latest-entry');
    await expect(latestEntry).toBeVisible();
    const latestEntryBox = await latestEntry.boundingBox();
    expect(latestEntryBox).toBeTruthy();
    expect(latestEntryBox!.y).toBeGreaterThanOrEqual(0);
    expect(latestEntryBox!.y).toBeLessThan((page.viewportSize()?.height ?? 760) - 80);
  });

  test('uses dynamic viewport height for the narrative column', async ({ page }, testInfo) => {
    const telegramId = 742_000_000 + testInfo.workerIndex;
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await ensureTelegramHome(page);
    await completeWizardFighter(page, 'Mobile Dvh E2E');

    const layout = await page.evaluate(() => {
      const screen = document.querySelector('.game-screen.text-first');
      const world = document.querySelector('[data-testid="play-world-stage"]');
      const illustration = document.querySelector('[data-testid="play-scene-illustration"]');
      const story = document.querySelector('.game-play-story');
      const composer = document.querySelector('.action-composer-text-first');
      if (!screen || !world || !composer) return null;
      const screenRect = screen.getBoundingClientRect();
      const worldRect = world.getBoundingClientRect();
      const artRect = illustration?.getBoundingClientRect();
      const storyRect = story?.getBoundingClientRect();
      const composerRect = composer.getBoundingClientRect();
      // Scene-first: world stage owns the middle; journal peek stays modest until real events.
      const contentBottom = storyRect ? Math.max(worldRect.bottom, storyRect.bottom) : worldRect.bottom;
      const scrollOwner = world.closest('.play-chapter-main') as HTMLElement | null;
      const scrollStyle = scrollOwner ? getComputedStyle(scrollOwner) : null;
      const scrollRect = scrollOwner?.getBoundingClientRect();
      const clipped = scrollStyle?.overflowY === 'auto' && !!scrollRect;
      // The scene is now scrollable. Measure the actual painted viewport,
      // not offscreen content that is intentionally clipped by its owner.
      const worldBottom = clipped ? Math.min(contentBottom, scrollRect!.bottom) : contentBottom;
      const worldHeight = Math.max(0, contentBottom - worldRect.top);
      const contentReachable = !clipped || contentBottom <= scrollRect!.bottom
        + (scrollOwner!.scrollHeight - scrollOwner!.clientHeight - scrollOwner!.scrollTop) + 2;
      const peekHeight = storyRect?.height ?? 0;
      return {
        artHeight: artRect?.height ?? 0,
        worldHeight,
        screenHeight: screenRect.height,
        worldShare: worldHeight / screenRect.height,
        composerTop: composerRect.top,
        worldBottom,
        contentReachable,
        visibleWorldHeight: Math.max(0, worldBottom - Math.max(worldRect.top, clipped ? scrollRect!.top : worldRect.top)),
        sceneDominant: document.querySelector('[data-play-composition="scene-dominant"]') != null,
        peekHeight,
        journalLog: !!document.querySelector('[role="log"][aria-label*="journal"], [role="log"][aria-label*="deník"]'),
        hasSceneContext: !!document.querySelector('[data-testid="adventure-scene-context"]'),
      };
    });
    expect(layout).toBeTruthy();
    expect(layout!.sceneDominant).toBe(true);
    expect(layout!.peekHeight).toBeGreaterThan(0);
    expect(layout!.peekHeight).toBeLessThanOrEqual(120);
    // Empty first visit: situation card owns story; chronicle log appears after events.
    expect(layout!.journalLog || layout!.hasSceneContext).toBe(true);
    expect(layout!.artHeight).toBeGreaterThanOrEqual(100);
    expect(layout!.worldShare).toBeGreaterThan(0.25);
    expect(layout!.worldHeight).toBeGreaterThan(180);
    expect(layout!.composerTop).toBeGreaterThanOrEqual(layout!.worldBottom - 4);
    expect(layout!.contentReachable, 'all scene content must fit within the scroll range').toBe(true);
    expect(layout!.visibleWorldHeight, 'scroll viewport must expose a meaningful scene').toBeGreaterThanOrEqual(100);
  });
});
