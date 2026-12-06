import { expect, test } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  assertBottomNavVisible,
  assertComposerAboveBottomNav,
  assertNoHorizontalOverflow,
  assertPlayStoryFillsMiddle,
  simulateMobileKeyboard,
} from './mobile-helpers.ts';
import {
  completeWizardFighter,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';

const VIEWPORTS = [
  { width: 320, height: 568 },
  { width: 360, height: 800 },
  { width: 375, height: 812 },
  { width: 390, height: 844 },
  { width: 430, height: 932 },
] as const;

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const RC_SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'rc-responsive');

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

for (const [index, viewport] of VIEWPORTS.entries()) {
  test(`play layout at ${viewport.width}x${viewport.height}`, async ({ page }, testInfo) => {
    const telegramId = 762_200_000 + index;
    await page.setViewportSize(viewport);
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await completeWizardFighter(page, `Layout ${viewport.width}`);
    await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('button', { name: /^Adventure$/i }).click();
    await waitForAdventureComposerReady(page);

    const scene = page.getByTestId('adventure-scene-context');
    await expect(scene).toBeVisible({ timeout: 20_000 });
    const sceneBox = await scene.boundingBox();
    expect(sceneBox).toBeTruthy();
    expect(sceneBox!.x).toBeGreaterThanOrEqual(-1);
    expect(sceneBox!.x + sceneBox!.width).toBeLessThanOrEqual(viewport.width + 2);

    await assertPlayStoryFillsMiddle(page);
    await assertComposerAboveBottomNav(page);
    await assertBottomNavVisible(page);
    await assertNoHorizontalOverflow(page);

    // Chips may sit in a horizontal scroller (row stays one line). The page and
    // scroller frame must stay within the viewport; labels size to their text.
    const chipMetrics = await page.evaluate(() => {
      const scroller = document.querySelector('.suggested-actions-scroll') as HTMLElement | null;
      const buttons = Array.from(document.querySelectorAll('.suggested-actions-row button')) as HTMLButtonElement[];
      const fadeMask = scroller ? getComputedStyle(scroller).webkitMaskImage || getComputedStyle(scroller).maskImage : '';
      return {
        pageOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 2,
        scrollerOverflowsPage: scroller
          ? scroller.getBoundingClientRect().right > window.innerWidth + 2
          : false,
        hasFadeMask: Boolean(fadeMask && fadeMask !== 'none'),
        chipCount: buttons.length,
        chipsFitOwnText: buttons.every(btn => btn.scrollWidth <= btn.clientWidth + 1),
      };
    });
    expect(chipMetrics.pageOverflow).toBe(false);
    expect(chipMetrics.scrollerOverflowsPage).toBe(false);
    expect(chipMetrics.hasFadeMask).toBe(false);
    if (chipMetrics.chipCount > 0) {
      expect(chipMetrics.chipsFitOwnText).toBe(true);
    }

    if (mayWritePrScreenshots() && (viewport.width === 320 || viewport.width === 375 || viewport.width === 430)) {
      mkdirSync(RC_SHOT_DIR, { recursive: true });
      await page.screenshot({
        path: join(RC_SHOT_DIR, `play-rc-${viewport.width}px.png`),
        fullPage: false,
      });
    }

    const input = page.locator('#adventure-action-input');
    await input.click();
    await simulateMobileKeyboard(page);
    await assertComposerAboveBottomNav(page);
    await page.setViewportSize(viewport);
    await assertPlayStoryFillsMiddle(page);
    await assertNoHorizontalOverflow(page);
  });
}
