import { expect, test, type TestInfo } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startCellarCombat, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { csMetres } from './combat-metres-locale.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';
import { prScreenshotPath } from './lib/pr-screenshots.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const OUT = resolve(REPO_ROOT, 'docs/pr-screenshots/combat-tiles-320');
const WIDTHS = [320, 360, 375, 390, 430] as const;
const ADVANCE_BTN = /^Advance\b|^Přiblížit|^Priblizit/i;

test.describe.configure({ mode: 'serial' });

/** Attach from docs output only after UI actions finish (avoids Playwright copy racing Vite on Windows). */
function attachPng(testInfo: TestInfo, name: string, absolutePath: string) {
  testInfo.attach(name, {
    body: readFileSync(absolutePath),
    contentType: 'image/png',
  });
}

function patchE2ECombatDistance(characterId: string, distanceFt: number) {
  const dbDir = process.env.E2E_DATABASE_DIRECTORY;
  const e2ePython = process.env.E2E_PYTHON;
  if (!dbDir || !e2ePython) {
    throw new Error('E2E_DATABASE_DIRECTORY and E2E_PYTHON must be set');
  }
  const dbPath = resolve(dbDir, 'e2e.db');
  const grantScript = resolve(REPO_ROOT, 'frontend/e2e/support/grant-character-spells.py');
  execFileSync(e2ePython, [grantScript, dbPath, characterId, '--distance-ft', String(distanceFt)], {
    cwd: REPO_ROOT,
    stdio: 'pipe',
  });
}

for (const width of WIDTHS) {
  test(`combat tiles screenshots kobold 18m ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(180_000);
    const telegramId = E2E_TELEGRAM_ID.classIdentity + 63_000 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 820 });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
    const token = await apiTelegramToken(request, initData);
    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Tiles kobold ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
      },
    });
    const fighter = await response.json() as { id: string };
    await startCellarCombat(request, token, fighter.id, 'goblin scout');
    patchE2ECombatDistance(fighter.id, 60);

    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await clickOverviewResume(page);
    await waitForGameScreenIdle(page);
    await syncPlayScreen(page);

    const combat = page.locator('.combat-screen.combat-v2');
    await expect(combat).toBeVisible({ timeout: 30_000 });
    const targetContext = combat.getByTestId('combat-action-target-context');
    await expect(targetContext).toContainText(csMetres('18'));
    await expect(combat.locator('.combat-tactical-hint-deck')).toContainText(/Sprintem|dosah|Přibliž/i);
    const outfile = prScreenshotPath(OUT, `kobold-18m-${width}px.png`);
    if (outfile) {
      await combat.screenshot({ path: outfile });
    }

    const advance = page.getByRole('button', { name: ADVANCE_BTN });
    const stream = playStreamResponse(page);
    await advance.click();
    await stream;
    await waitForGameScreenIdle(page);
    await expect(targetContext).toContainText(csMetres('13,5'), { timeout: 20_000 });
    const advanced = prScreenshotPath(OUT, `kobold-after-advance-${width}px.png`);
    if (advanced) {
      await combat.screenshot({ path: advanced });
    }
    if (outfile) {
      attachPng(testInfo, `kobold-18m-${width}px`, outfile);
    }
    if (advanced) {
      attachPng(testInfo, `kobold-advance-${width}px`, advanced);
    }
  });
}

for (const width of WIDTHS) {
  test(`combat tiles screenshots attack denied ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(120_000);
    const telegramId = E2E_TELEGRAM_ID.classIdentity + 64_000 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 820 });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
    const token = await apiTelegramToken(request, initData);
    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Tiles denied ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
      },
    });
    const fighter = await response.json() as { id: string };
    await startCellarCombat(request, token, fighter.id, 'goblin scout');
    patchE2ECombatDistance(fighter.id, 60);

    await page.goto('/');
    await clickOverviewResume(page);
    await waitForGameScreenIdle(page);
    await syncPlayScreen(page);

    const combat = page.locator('.combat-screen.combat-v2');
    await expect(combat).toBeVisible({ timeout: 30_000 });
    await expect(combat.locator('.combat-tactical-hint-deck')).toBeVisible();
    const outfile = prScreenshotPath(OUT, `attack-denied-${width}px.png`);
    if (outfile) {
      await combat.screenshot({ path: outfile });
      attachPng(testInfo, `attack-denied-${width}px`, outfile);
    }
  });
}

for (const width of WIDTHS) {
  test(`combat tiles screenshots paralyzed ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(120_000);
    const telegramId = E2E_TELEGRAM_ID.classIdentity + 65_000 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 740 });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
    const token = await apiTelegramToken(request, initData);
    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Tiles paralyzed ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
      },
    });
    const fighter = await response.json() as { id: string };
    await startCellarCombat(request, token, fighter.id, 'goblin scout');
    patchE2ECombatDistance(fighter.id, 60);
    await page.route(new RegExp(`/characters/${fighter.id}(\\?|$)`), async route => {
      if (route.request().method() !== 'GET') {
        await route.continue();
        return;
      }
      const upstream = await route.fetch();
      const body = await upstream.json() as Record<string, unknown>;
      body.conditions = [{ condition_id: 'paralyzed', source_id: 'ghoul' }];
      body.combat_turn = 'player';
      await route.fulfill({
        status: upstream.status(),
        headers: upstream.headers(),
        contentType: 'application/json',
        body: JSON.stringify(body),
      });
    });

    await page.goto('/');
    await clickOverviewResume(page);
    await waitForGameScreenIdle(page);
    await syncPlayScreen(page);

    const combat = page.locator('.combat-screen.combat-v2');
    await expect(combat).toBeVisible({ timeout: 30_000 });
    const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
    await expect(deck.getByText(/Tento tah nemůžeš jednat|cannot act/i)).toBeVisible();
    const outfile = prScreenshotPath(OUT, `paralyzed-${width}px.png`);
    if (outfile) {
      await combat.screenshot({ path: outfile });
      attachPng(testInfo, `paralyzed-${width}px`, outfile);
    }
  });
}
