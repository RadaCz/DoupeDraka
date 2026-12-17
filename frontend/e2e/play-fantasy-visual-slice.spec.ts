/**
 * Fantasy Play visual slice — AdventureScreen hierarchy vs design reference.
 * Uses the static scene-context preview (real React + ScenePackage data).
 * CI visual keep: cellar scene-first screenshot + distinct painted plates on every Chapter One fixture.
 * Screenshots: docs/pr-screenshots/play-fantasy-visual/ when E2E_WRITE_PR_SCREENSHOTS=1.
 * Playwright Chromium ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'play-fantasy-visual');
const WIDTHS = [320, 375, 430] as const;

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

test.describe('Fantasy Play visual slice', () => {
  test('cellar Play hierarchy reads at 320/375/430', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/scene-context-preview.html?fixture=cellar-open-intent');

    await expect(page.getByTestId('fantasy-play-preview')).toBeVisible();
    await expect(page.getByTestId('play-hero-name')).toHaveText('Chulimanga');
    await expect(page.getByTestId('play-hero-hp')).toHaveText(/18\s*\/\s*22/);
    await expect(page.getByTestId('play-scene-illustration')).toBeVisible();
    const cellarPhoto = page.getByTestId('play-scene-photo');
    await expect(cellarPhoto).toHaveAttribute('src', '/locations/whispering-cellar.webp');
    await expect
      .poll(() => cellarPhoto.evaluate((image: HTMLImageElement) => image.complete && image.naturalWidth > 0))
      .toBe(true);
    await expect(page.getByTestId('play-world-location')).toBeVisible();
    const scene = page.getByTestId('adventure-scene-context');
    await expect(scene).toBeVisible();
    await expect(scene).toHaveClass(/play-situation/);
    await expect(scene).not.toHaveClass(/adventure-scene-parchment/);
    await expect(page.getByRole('textbox', { name: /your action|tvoje akce/i })).toBeVisible();
    await expect(page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i })).toBeVisible();

    await shot(page, 'play-cellar-fantasy');
  });

  const scenicCases = [
    {
      fixture: 'corridor-scenic',
      kind: 'river',
      plateSrc: '/locations/sunken-corridor.webp',
      czechChip: /Prozkoumat mokré stopy/i,
      czechFocus: /Mokré stopy/i,
    },
    {
      fixture: 'shrine-caldus',
      kind: 'shrine',
      plateSrc: '/locations/shrine-forgotten.webp',
      czechChip: /Promluvit s Caldusem o zvonu/i,
    },
    {
      fixture: 'market-nib',
      kind: 'market',
      plateSrc: '/locations/goblin-market.webp',
      // Preview fixture uses Ask-label interaction; live market uses Persuade Nib (chapter-one-quest E2E).
      czechChip: /Zeptat se Niba na chrámový zvon/i,
    },
    {
      fixture: 'bandit-scenic',
      kind: 'bandit',
      plateSrc: '/locations/bandit-camp.webp',
      czechChip: /Prozkoumat tábor/i,
      czechFocus: /Ohniště/i,
    },
    {
      fixture: 'vault-scenic',
      kind: 'crypt',
      plateSrc: '/locations/vault-of-echoes.webp',
      czechChip: /Prostudovat visící zvony/i,
      czechFocus: /Visící zvony/i,
    },
    {
      fixture: 'crypt-scenic',
      kind: 'crypt',
      plateSrc: '/locations/forgotten-crypt.webp',
      czechChip: /Prozkoumat zřícené márnice/i,
      czechFocus: /Zřícená márnice/i,
    },
    {
      fixture: 'river-scenic',
      kind: 'river',
      plateSrc: '/locations/underground-river.webp',
      czechChip: /Prozkoumat proud/i,
      czechFocus: /Mechovitý brod/i,
    },
    {
      fixture: 'pit-scenic',
      kind: 'crypt',
      plateSrc: '/locations/bell-warden-pit.webp',
      czechChip: /Prozkoumat okraj jámy/i,
      czechFocus: /Okraj jámy/i,
    },
  ] as const;

  for (const row of scenicCases) {
    test(`${row.fixture} loads its distinct painted location plate`, async ({ page }) => {
      await page.setViewportSize({ width: 375, height: 812 });
      await page.goto(`/scene-context-preview.html?fixture=${row.fixture}`);

      await expect(page.getByTestId('fantasy-play-preview')).toBeVisible();
      const plate = page.getByTestId('play-scene-illustration');
      await expect(plate).toBeVisible();
      await expect(plate).toHaveAttribute('data-scene-kind', row.kind);
      await expect(plate).toHaveAttribute('data-has-photo', 'true');
      const photo = page.getByTestId('play-scene-photo');
      await expect(photo).toHaveAttribute('src', row.plateSrc);
      await expect
        .poll(() => photo.evaluate((image: HTMLImageElement) => image.complete && image.naturalWidth > 0))
        .toBe(true);
      await expect(page.getByTestId('adventure-scene-context')).toBeVisible();
      await expect(page.locator('[data-play-composition="scene-dominant"]')).toHaveCount(1);
      await expect(page.getByRole('button', { name: row.czechChip })).toBeVisible();
      if ('czechFocus' in row && row.czechFocus) {
        await expect(page.getByTestId('adventure-scene-context')).toContainText(row.czechFocus);
      }
    });
  }
});
