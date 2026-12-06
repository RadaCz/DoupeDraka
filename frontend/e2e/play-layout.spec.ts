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
const COMPOSITION_SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'play-composition');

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

    await expect(page.locator('[data-play-composition="scene-dominant"]')).toBeVisible();
    const illustration = page.getByTestId('play-scene-illustration');
    await expect(illustration).toBeVisible();
    // Fresh fighter starts in Whispering Cellar — painted WebP, not SVG-only.
    await expect(illustration).toHaveAttribute('data-has-photo', 'true');
    await expect(page.getByTestId('play-scene-photo')).toHaveAttribute(
      'src',
      /\/locations\/whispering-cellar\.webp$/,
    );
    const artBox = await illustration.boundingBox();
    expect(artBox, 'scene plate must be world-dominant, not a ~48px stub').toBeTruthy();
    expect(artBox!.height).toBeGreaterThanOrEqual(100);
    // Typical phone heights: plate must read as a place (~140px+), not a decorative strip.
    if (viewport.height >= 800) {
      expect(artBox!.height).toBeGreaterThanOrEqual(140);
    } else if (viewport.height >= 700) {
      expect(artBox!.height).toBeGreaterThanOrEqual(120);
    }

    await assertPlayStoryFillsMiddle(page);
    await assertComposerAboveBottomNav(page);
    await assertBottomNavVisible(page);
    await assertNoHorizontalOverflow(page);

    const chipMetrics = await page.evaluate(() => {
      const scroller = document.querySelector('.suggested-actions-scroll') as HTMLElement | null;
      const row = document.querySelector('.suggested-actions-row') as HTMLElement | null;
      const buttons = Array.from(document.querySelectorAll('.suggested-actions-row button')) as HTMLButtonElement[];
      const fadeMask = scroller ? getComputedStyle(scroller).webkitMaskImage || getComputedStyle(scroller).maskImage : '';
      const wrap = row ? getComputedStyle(row).flexWrap : '';
      return {
        pageOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 2,
        scrollerOverflowsPage: scroller
          ? scroller.getBoundingClientRect().right > window.innerWidth + 2
          : false,
        hasFadeMask: Boolean(fadeMask && fadeMask !== 'none'),
        chipCount: buttons.length,
        chipsWrap: wrap === 'wrap' || wrap === 'wrap-reverse',
      };
    });
    expect(chipMetrics.pageOverflow).toBe(false);
    expect(chipMetrics.scrollerOverflowsPage).toBe(false);
    expect(chipMetrics.hasFadeMask).toBe(false);
    // Tall phones wrap chips; short phones keep one row so the scenic plate fits above the composer.
    if (chipMetrics.chipCount > 1 && viewport.height > 640) {
      expect(chipMetrics.chipsWrap).toBe(true);
    }

    // Free-text agency still present beside recommended chips.
    await expect(page.locator('#adventure-action-input')).toBeEnabled();

    if (mayWritePrScreenshots()) {
      mkdirSync(RC_SHOT_DIR, { recursive: true });
      mkdirSync(COMPOSITION_SHOT_DIR, { recursive: true });
      if (viewport.width === 320 || viewport.width === 375 || viewport.width === 430) {
        await page.screenshot({
          path: join(RC_SHOT_DIR, `play-rc-${viewport.width}px.png`),
          fullPage: false,
        });
      }
      await page.screenshot({
        path: join(COMPOSITION_SHOT_DIR, `cellar-scene-dominant-${viewport.width}x${viewport.height}.png`),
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
