/**
 * Fantasy hub feel — Play scene-first + chips at phone widths (functional chrome asserts).
 * CI visual keep: one play-chips screenshot per width (not Overview/Inventory/Map dumps).
 * Screenshots: docs/pr-screenshots/feel-overhaul/ (CI or E2E_WRITE_PR_SCREENSHOTS=1).
 * Playwright Chromium ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  completeWizardFighter,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'feel-overhaul');
const WIDTHS = [320, 375, 430] as const;

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

async function shot(page: Page, name: string, width: number) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  await page.screenshot({
    path: join(SHOT_DIR, `${name}-${width}px.png`),
    fullPage: false,
  });
}

for (const [index, width] of WIDTHS.entries()) {
  test(`fantasy feel overhaul at ${width}px`, async ({ page }) => {
    const telegramId = 772_410_000 + index;
    await page.setViewportSize({ width, height: 812 });
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await completeWizardFighter(page, `Feel ${width}`);

    // Wizard continues into Adventure — open Overview for the campaign hub shot.
    const nav = page.getByRole('navigation', { name: 'Main navigation' });
    await nav.getByRole('button', { name: /^Overview$/i }).click();
    const overview = page.getByTestId('overview-fantasy-screen');
    await expect(overview).toBeVisible({ timeout: 20_000 });
    await expect(page.getByTestId('overview-location')).toBeVisible();
    await expect(overview.locator('.home-fantasy-resume')).toBeVisible();

    await nav.getByRole('button', { name: /^Character$/i }).click();
    const pack = page.getByTestId('inventory-fantasy-pack');
    await expect(pack).toBeVisible({ timeout: 15_000 });
    await pack.scrollIntoViewIfNeeded();
    await expect(pack.getByText(/YOUR PACK|TVŮJ BATOH/i)).toBeVisible();

    await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
    await waitForAdventureComposerReady(page);
    const illustration = page.getByTestId('play-scene-illustration');
    await expect(illustration).toBeVisible();
    await expect(illustration).toHaveAttribute('data-scene-kind', /cellar|default/);
    await expect(page.getByTestId('play-world-location')).toBeVisible();
    await expect(page.getByTestId('adventure-scene-context')).toBeVisible();
    await expect(page.getByTestId('adventure-scene-context')).toHaveClass(/play-situation/);
    await expect(page.getByRole('region', { name: /CURRENT OBJECTIVE|AKTUÁLNÍ CÍL/i })).toBeVisible();
    // Empty-DM coaching / JournalOpeningBeat removed; genuine peek only after events.
    await expect(page.getByTestId('journal-opening-beat')).toHaveCount(0);
    await expect(page.getByText(/Your moves will be written here|Tvoje tahy se tady zapíšou/i)).toHaveCount(0);
    await expect(page.locator('#adventure-action-input')).toHaveAttribute(
      'placeholder',
      /What will you do\?|Co uděláš\?/,
    );
    await expect(page.locator('.suggested-chip').first()).toBeVisible();
    // Minimal visual keep: scene-first Play + chips (not Overview/Inventory/Map dump).
    await shot(page, 'play-chips', width);

    await nav.getByRole('button', { name: /^Overview$/i }).click();
    await page.getByRole('button', { name: /^Map$/i }).click();
    const map = page.getByTestId('map-fantasy-screen');
    await expect(map).toBeVisible({ timeout: 15_000 });
    await expect(map.locator('.map-fantasy-current')).toBeVisible();
  });
}
