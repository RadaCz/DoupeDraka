/**
 * Fantasy Combat + Character visual slice — same stone/metal language as Play.
 * Uses static fantasy-chrome-preview.html (real React + live character data).
 * Screenshots: docs/pr-screenshots/fantasy-combat-character/ (CI or E2E_WRITE_PR_SCREENSHOTS=1).
 * Playwright Chromium ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'fantasy-combat-character');
const WIDTHS = [320, 375, 430] as const;

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

async function shot(page: Page, name: string) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 812 });
    await page.waitForTimeout(120);
    await page.screenshot({
      path: join(SHOT_DIR, `${name}-${width}px.png`),
      fullPage: true,
    });
  }
}

test.describe('Fantasy Combat + Character visual slice', () => {
  test('combat hierarchy reads at 320/375/430', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/fantasy-chrome-preview.html?screen=combat');

    await expect(page.getByTestId('fantasy-chrome-preview')).toBeVisible();
    await expect(page.getByTestId('combat-fantasy-screen')).toBeVisible();
    await expect(page.getByTestId('combat-hero-name')).toHaveText('Chulimanga');
    await expect(page.getByTestId('combat-hero-hp')).toHaveText(/18\s*\/\s*22/);
    await expect(page.getByTestId('combat-enemy-name')).toBeVisible();
    await expect(page.getByRole('button', { name: /^Attack$|^Útok$/i })).toBeVisible();
    await expect(page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i })).toBeVisible();

    await shot(page, 'combat-fantasy');
  });

  test('character sheet hierarchy reads at 320/375/430', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/fantasy-chrome-preview.html?screen=character');

    await expect(page.getByTestId('fantasy-chrome-preview')).toBeVisible();
    await expect(page.getByTestId('character-fantasy-screen')).toBeVisible();
    await expect(page.getByTestId('character-hero-name')).toHaveText('Chulimanga');
    await expect(page.getByTestId('character-hero-hp')).toHaveText(/18\s*\/\s*22/);
    await expect(page.getByTestId('character-hero-location')).toBeVisible();
    await expect(page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i })).toBeVisible();

    await shot(page, 'character-fantasy');
  });
});
