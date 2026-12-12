import { expect, test } from '@playwright/test';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';
import {
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  apiTelegramToken,
} from './telegram.ts';
import { prScreenshotPath } from './lib/pr-screenshots.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const PR_SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'ac15-continue-resume');
const WIDTHS = [320, 430] as const;

test.describe.configure({ mode: 'serial' });

for (const width of WIDTHS) {
  test(`AC15 first-session UI ${width}px`, async ({ page, request }) => {
    test.setTimeout(180_000);
    const telegramId = 765_000_000 + width;
    const initData = signedTelegramInitData(telegramId);
    await page.setViewportSize({ width, height: 800 });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => {
      try {
        localStorage.setItem('app_locale', 'cs');
      } catch { /* ignore */ }
    });

    const token = await apiTelegramToken(request, initData);
    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `AC15 ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
        language: 'cs',
      },
    });
    expect(response.ok()).toBeTruthy();
    const fighter = await response.json() as { id: string };

    await page.goto('/');
    await page.evaluate(id => {
      localStorage.setItem('active_character_id', id);
    }, fighter.id);
    await page.reload();
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await clickOverviewResume(page);

    // Product contract: one world-stage location title + situation (not parchment place repeat).
    const worldLocation = page.getByTestId('play-world-location');
    await expect(worldLocation).toBeVisible({ timeout: 20_000 });
    const placeMetrics = await worldLocation.evaluate(el => {
      const style = getComputedStyle(el);
      return {
        fontSize: parseFloat(style.fontSize),
        text: (el.textContent || '').trim(),
      };
    });
    expect(placeMetrics.fontSize).toBeGreaterThanOrEqual(13);
    expect(placeMetrics.text.length).toBeGreaterThan(0);
    expect(placeMetrics.text).toMatch(/Šeptající|Whispering/i);
    await expect(page.locator('.adventure-scene-place')).toHaveCount(0);
    const scene = page.getByTestId('adventure-scene-context');
    await expect(scene).toBeVisible({ timeout: 20_000 });
    await expect(scene).toHaveClass(/play-situation/);
    // Atmosphere/objective always; objects/risks auto-expand so Details may already be open.
    await expect(
      scene.getByText(/Studený|cold draft|schody|stairs|zvon|bell|Zjisti|Find out/i).first(),
    ).toBeVisible();
    await expect(page.getByTestId('play-top-quest').or(
      scene.getByRole('region', { name: /CURRENT OBJECTIVE|AKTUÁLNÍ CÍL/i }),
    ).first()).toBeVisible();
    const details = scene.getByRole('button', { name: /Details|Podrobnosti|Hide details|Skrýt/i });
    if (await details.isVisible().catch(() => false)) {
      const alreadyOpen = (await details.getAttribute('aria-expanded')) === 'true';
      if (!alreadyOpen) {
        await details.click();
      }
      await expect(details).toHaveAttribute('aria-expanded', 'true');
      await expect(
        scene.getByText(
          /Prozkoumej|Explore the cellar|Co vidíš|What you see|Hrozby|Threats|Zobrazit aktuální|View current quest/i,
        ).first(),
      ).toBeVisible();
    }
    await expect(page.getByTestId('play-scene-illustration')).toBeVisible();
    await waitForAdventureComposerReady(page);
    const playSceneShot = prScreenshotPath(PR_SHOT_DIR, `ac15-play-scene-${width}px.png`);
    if (playSceneShot) {
      await page.screenshot({ path: playSceneShot, fullPage: true });
    }

    const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    const homeTab = nav.getByRole('button', { name: /^Home$|^Overview$|^Přehled$/i });
    await homeTab.scrollIntoViewIfNeeded();
    await homeTab.click();
    await expect(page.getByText(/Pokračuj tam, kde jsi skončil/i)).toBeVisible({ timeout: 15_000 });
    const homeResumeShot = prScreenshotPath(PR_SHOT_DIR, `ac15-home-resume-${width}px.png`);
    if (homeResumeShot) {
      await page.screenshot({ path: homeResumeShot, fullPage: true });
    }
  });
}
