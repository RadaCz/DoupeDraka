import { expect, test } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  tryClickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';
import {
  assertBottomNavVisible,
  assertComposerAboveBottomNav,
  assertNoHorizontalOverflow,
  assertPlayStoryFillsMiddle,
  simulateMobileKeyboard,
} from './mobile-helpers.ts';
import {
  completeWizardFighter,
  completeWizardCleric,
  HOME_HEADING,
  MAIN_NAV,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';
import {
  assertComposerGroundTruth,
  collectComposerGroundTruthSource,
} from './play-layout-composer-truth.ts';

const VIEWPORTS = [
  { width: 320, height: 568 },
  { width: 360, height: 640 },
  { width: 360, height: 800 },
  { width: 375, height: 667 },
  { width: 375, height: 812 },
  { width: 390, height: 844 },
  { width: 430, height: 932 },
] as const;

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const RC_SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'rc-responsive');
const COMPOSITION_SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'play-composition');

for (const [index, viewport] of VIEWPORTS.entries()) {
  test(`play layout at ${viewport.width}x${viewport.height}`, async ({ page }, testInfo) => {
    const telegramId = 762_200_000 + index;
    await page.setViewportSize(viewport);
    // Wizard stays EN; after create force CS (mockTelegram resets locale on every navigation).
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.addInitScript(() => {
      const forced = localStorage.getItem('play_layout_force_locale');
      if (forced === 'cs' || forced === 'en') {
        localStorage.setItem('app_locale', forced);
      }
    });
    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await completeWizardFighter(page, `Layout ${viewport.width}`);
    await page.evaluate(() => {
      localStorage.setItem('play_layout_force_locale', 'cs');
      localStorage.setItem('app_locale', 'cs');
    });
    await page.reload();
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    if (!(await tryClickOverviewResume(page, 5_000))) {
      await page.getByRole('navigation', { name: MAIN_NAV }).getByRole('button', { name: /^Hra$|^Adventure$/i }).click();
    }
    await waitForAdventureComposerReady(page);

    // Single location title in world stage — not a HUD badge + parchment repeat.
    const worldLocation = page.getByTestId('play-world-location');
    await expect(worldLocation).toBeVisible();
    await expect(worldLocation).toHaveText(/Šeptající sklep|Whispering Cellar/i);
    await expect(page.locator('.play-location-badge')).toHaveCount(0);
    await expect(page.getByTestId('journal-opening-beat')).toHaveCount(0);
    await expect(page.getByText(/Your moves will be written here|Tvoje tahy se tady zapíšou/i)).toHaveCount(0);

    const scene = page.getByTestId('adventure-scene-context');
    await expect(scene).toBeVisible({ timeout: 20_000 });
    await expect(scene).toHaveClass(/play-situation/);
    if (viewport.width <= 430) {
      await expect(page.getByTestId('play-scene-atmosphere')).toBeHidden();
      const sceneBg = await scene.evaluate(el => getComputedStyle(el).backgroundColor);
      expect(sceneBg, 'situation card must not be transparent over the plate caption').not.toBe('rgba(0, 0, 0, 0)');
    }
    const sceneBox = await scene.boundingBox();
    expect(sceneBox).toBeTruthy();
    expect(sceneBox!.x).toBeGreaterThanOrEqual(-1);
    expect(sceneBox!.x + sceneBox!.width).toBeLessThanOrEqual(viewport.width + 4);
    const opening = page.getByTestId('play-opening-narration');
    if (await opening.isVisible().catch(() => false)) {
      const openingBox = await opening.boundingBox();
      if (openingBox && sceneBox) {
        const overlap = Math.min(sceneBox.y + sceneBox.height, openingBox.y + openingBox.height)
          - Math.max(sceneBox.y, openingBox.y);
        expect(overlap, 'opening narration must stack under the situation card').toBeLessThanOrEqual(2);
      }
    }

    await expect(page.locator('[data-play-composition="scene-dominant"]')).toBeVisible();
    const illustration = page.getByTestId('play-scene-illustration');
    await expect(illustration).toBeVisible();
    await expect(illustration).toHaveAttribute('data-has-photo', 'true');
    await expect(page.getByTestId('play-scene-photo')).toHaveAttribute(
      'src',
      /\/locations\/whispering-cellar\.webp$/,
    );
    const main = page.locator('.play-chapter-main');
    const rail = page.getByTestId('play-character-rail');
    await expect(rail).toBeVisible();
    await expect(page.getByTestId('play-hero-hp')).toBeVisible();
    const composition = await page.evaluate(() => {
      const body = document.querySelector('.play-chapter-body')!;
      const scene = document.querySelector('.play-chapter-main')!;
      const hero = document.querySelector('.play-character-rail')!;
      return {
        bodyWidth: body.getBoundingClientRect().width,
        sceneWidth: scene.getBoundingClientRect().width,
        heroBottom: hero.getBoundingClientRect().bottom,
        sceneTop: scene.getBoundingClientRect().top,
      };
    });
    expect(composition.sceneWidth).toBeGreaterThanOrEqual(composition.bodyWidth - 2);
    expect(composition.heroBottom).toBeLessThanOrEqual(composition.sceneTop + 1);
    await expect(main).toBeVisible();

    const artBox = await illustration.boundingBox();
    expect(artBox, 'scene plate must be world-dominant, not a ~48px stub').toBeTruthy();
    expect(artBox!.height).toBeGreaterThanOrEqual(100);
    if (viewport.height >= 800) {
      expect(artBox!.height).toBeGreaterThanOrEqual(140);
    } else if (viewport.height >= 700) {
      expect(artBox!.height).toBeGreaterThanOrEqual(120);
    }

    // Czech nav labels on the product path.
    const nav = page.getByRole('navigation', { name: MAIN_NAV });
    await expect(nav.getByRole('button', { name: /^Přehled$/i })).toBeVisible();
    await expect(nav.getByRole('button', { name: /^Hra$/i })).toBeVisible();
    await expect(nav.getByRole('button', { name: /^Postava$/i })).toBeVisible();
    await expect(nav.getByRole('button', { name: /^Více$/i })).toBeVisible();

    await assertPlayStoryFillsMiddle(page);
    await assertComposerAboveBottomNav(page);
    await assertBottomNavVisible(page);
    await assertNoHorizontalOverflow(page);

    const composerTruth = await page.evaluate(collectComposerGroundTruthSource);
    const chipMetrics = await page.evaluate(() => {
      const scroller = document.querySelector('.suggested-actions-scroll') as HTMLElement | null;
      const fadeMask = scroller
        ? getComputedStyle(scroller).webkitMaskImage || getComputedStyle(scroller).maskImage
        : '';
      return {
        pageOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 2,
        scrollerOverflowsPage: scroller
          ? scroller.getBoundingClientRect().right > window.innerWidth + 2
          : false,
        hasFadeMask: Boolean(fadeMask && fadeMask !== 'none'),
      };
    });
    expect(chipMetrics.pageOverflow).toBe(false);
    expect(chipMetrics.scrollerOverflowsPage).toBe(false);
    expect(chipMetrics.hasFadeMask).toBe(false);
    assertComposerGroundTruth(composerTruth, viewport.width);

    await expect(page.locator('#adventure-action-input')).toBeEnabled();
    await expect(page.locator('#adventure-action-input')).toHaveAttribute(
      'placeholder',
      /Co uděláš\?|What will you do\?/,
    );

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

test('Character inventory remains reachable after reload on mobile widths', async ({ page }) => {
  test.setTimeout(180_000);
  const width = 375;
  await page.setViewportSize({ width, height: 667 });
  await mockTelegramWebApp(page, signedTelegramInitData(762_210_001));
  await page.goto('/');
  await completeWizardCleric(page, 'Scroll Cleric');

  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: /^Postava$|^Character$/i }).click();
  const main = page.locator('.main-content');
  const inventory = page.locator('#char-inventory-section');
  const inventoryHeading = inventory.getByRole('heading', { name: /Inventář|Inventory/i });
  const readInventoryLabels = async () => inventory.locator('.inventory-item-label').allTextContents();

  await expect(inventory).toBeVisible();
  const carriedBeforeReload = await readInventoryLabels();
  expect(carriedBeforeReload.length).toBeGreaterThan(0);

  for (const mobileWidth of [320, 375, 430]) {
    await page.setViewportSize({ width: mobileWidth, height: 568 });
    const scrollLayout = await main.evaluate(element => ({
      clientHeight: element.clientHeight,
      overflowY: getComputedStyle(element).overflowY,
      scrollHeight: element.scrollHeight,
    }));
    expect(scrollLayout.overflowY).toBe('auto');
    expect(scrollLayout.scrollHeight).toBeGreaterThan(scrollLayout.clientHeight);
    // The section is taller than the viewport, so scrolling its full box can
    // leave the heading off-screen. Scroll the actual destination players need.
    await inventoryHeading.scrollIntoViewIfNeeded();
    await expect.poll(() => main.evaluate(element => element.scrollTop)).toBeGreaterThan(0);
    await expect(inventoryHeading).toBeInViewport();
    await expect(nav.getByRole('button', { name: /^Postava$|^Character$/i })).toBeVisible();
    const inventoryBox = await inventoryHeading.boundingBox();
    const navBox = await nav.boundingBox();
    expect(inventoryBox).toBeTruthy();
    expect(navBox).toBeTruthy();
    expect(inventoryBox!.y + inventoryBox!.height).toBeLessThan(navBox!.y);
  }

  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await page.getByRole('navigation', { name: MAIN_NAV })
    .getByRole('button', { name: /^Postava$|^Character$/i })
    .click();
  const reloadedInventory = page.locator('#char-inventory-section');
  const reloadedHeading = reloadedInventory.getByRole('heading', { name: /Inventář|Inventory/i });
  await expect(reloadedInventory).toBeVisible();
  await reloadedHeading.scrollIntoViewIfNeeded();
  await expect(reloadedHeading).toBeInViewport();
  const reloadedNav = page.getByRole('navigation', { name: MAIN_NAV });
  const reloadedHeadingBox = await reloadedHeading.boundingBox();
  const reloadedNavBox = await reloadedNav.boundingBox();
  expect(reloadedHeadingBox).toBeTruthy();
  expect(reloadedNavBox).toBeTruthy();
  expect(reloadedHeadingBox!.y + reloadedHeadingBox!.height).toBeLessThan(reloadedNavBox!.y);
  expect(await reloadedInventory.locator('.inventory-item-label').allTextContents()).toEqual(carriedBeforeReload);
});
