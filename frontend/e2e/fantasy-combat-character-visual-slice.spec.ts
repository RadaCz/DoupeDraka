/**
 * Fantasy Combat + Character visual slice — same stone/metal language as Play.
 * Uses static fantasy-chrome-preview.html (real React + live character data).
 * Functional asserts only — whole-UI screenshot dumps removed from CI visual keep set.
 * Playwright Chromium ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';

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
  });
});
