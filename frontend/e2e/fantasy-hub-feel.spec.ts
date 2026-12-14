/**
 * Fantasy hub feel — Play scene-first + chips at phone widths (functional chrome asserts).
 * CI visual keep: one play-chips screenshot per width (not Overview/Inventory/Map dumps).
 * Screenshots: docs/pr-screenshots/feel-overhaul/ when E2E_WRITE_PR_SCREENSHOTS=1.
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
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';
import { assertNoHorizontalOverflow, expectPlayCurrentObjectiveVisible } from './mobile-helpers.ts';

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'feel-overhaul');
const WIDTHS = [320, 375, 430] as const;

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
    await expectPlayCurrentObjectiveVisible(page);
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

    await nav.getByRole('button', { name: /^More$/i }).click();
    await page.getByRole('button', { name: /^Settings\b/i }).click();
    const settings = page.locator('.settings-screen');
    await expect(settings).toBeVisible();
    const campaign = settings.locator('.campaign-style-panel');
    await campaign.scrollIntoViewIfNeeded();
    await expect(campaign.getByText('Enemies have less health, lower defense, and weaker attacks.')).toBeVisible();
    await expect(campaign.getByText('Standard enemy strength.')).toBeVisible();
    await expect(campaign.getByText('Enemies are tougher, hit harder, and reward more XP.')).toBeVisible();
    await expect(campaign.getByText('Hopeful adventures; danger feels survivable.')).toBeVisible();
    await expect(campaign.getByText('No jokes; scenes stay straight.')).toBeVisible();
    await expect(campaign.getByText('easy', { exact: true })).toHaveCount(0);
    await expect(campaign.getByText('hard', { exact: true })).toHaveCount(0);
    await assertNoHorizontalOverflow(page);
    await expect(settings.getByText('Free offline storyteller (Lite)')).toBeVisible();
    await expect(settings.getByText('Paid narration and purchases are disabled in this beta. Narrator credits are unused; spell slots only power spellcasting.')).toBeVisible();
    await expect(settings.locator('.balance-card')).toHaveCount(0);
    await expect(settings.getByText('Top-ups are not available yet')).toHaveCount(0);
    await expect(settings.getByText('HOW IT WORKS')).toHaveCount(0);
    await expect(settings.locator('.tier-cost')).toHaveText('No cost');
    await expect(page.locator('.header-balance')).toHaveCount(0);
    await assertNoHorizontalOverflow(page);

    await settings.getByLabel('Language').selectOption('cs');
    await expect(campaign.getByRole('heading', { name: 'Nálada a tón kampaně' })).toBeVisible();
    await expect(campaign.getByText('STYL DOBRODRUŽSTVÍ')).toBeVisible();
    await expect(campaign.getByText('Nepřátelé mají méně životů, nižší obranu a slabší útoky.')).toBeVisible();
    await expect(campaign.getByText('Základní síla nepřátel.')).toBeVisible();
    await expect(campaign.getByText('Nepřátelé jsou odolnější, víc zraňují a přinesou více ZK.')).toBeVisible();
    await expect(campaign.getByText('Dobrodružný, nadějeplný tón; nebezpečí lze překonat.')).toBeVisible();
    await expect(campaign.getByText('Bez vtipů; scény se berou vážně.')).toBeVisible();
    await expect(settings.getByText('Bezplatný offline vypravěč (Lite)')).toBeVisible();
    await expect(settings.getByText('Placené vyprávění a nákupy jsou v této betě vypnuté. Kredity vypravěče se nepoužívají; kouzelné sloty slouží jen k sesílání kouzel.')).toBeVisible();
    await expect(settings.locator('.balance-card')).toHaveCount(0);
    await expect(settings.getByText('Dobití zatím není dostupné')).toHaveCount(0);
    await expect(settings.locator('.tier-cost')).toHaveText('Zdarma');
    await expect(page.locator('.header-balance')).toHaveCount(0);
    await assertNoHorizontalOverflow(page);
  });
}
