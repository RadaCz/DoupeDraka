import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startCellarCombat, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { csMetres } from './combat-metres-locale.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';
import { prScreenshotPath } from './lib/pr-screenshots.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const PR_SHOT_DIR = resolve(REPO_ROOT, 'docs/pr-screenshots/combat-units-metres');
const WIDTHS = [320, 360, 375, 390, 430] as const;
const ADVANCE_BTN = /^Advance\b|^Přiblížit|^Priblizit/i;

// Viewport cases are independent (unique Telegram IDs + characters). Keep them
// parallel-safe within one worker so one failure still diagnoses the rest.
test.describe.configure({ mode: 'default' });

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
  test(`combat units metres kobold ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(180_000);
    const telegramId = E2E_TELEGRAM_ID.classIdentity + 50_000 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 820 });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => {
      try {
        localStorage.setItem('app_locale', 'cs');
      } catch {
        /* ignore */
      }
    });
    const token = await apiTelegramToken(request, initData);
    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Metres ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
      },
    });
    const fighter = await response.json() as { id: string };
    await startCellarCombat(request, token, fighter.id, 'goblin scout');
    patchE2ECombatDistance(fighter.id, 60);

    // Authoritative GET after DB patch — must already expose combat_tactics.
    const afterPatch = await request.get(`${API}/characters/${fighter.id}`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    await expect(afterPatch).toBeOK();
    const patchBody = await afterPatch.json() as {
      in_combat?: boolean;
      combat_distance_ft?: number;
      combat_tactics?: { distance_ft?: number } | null;
    };
    expect(patchBody.in_combat, `width=${width} after patch`).toBe(true);
    expect(patchBody.combat_distance_ft ?? patchBody.combat_tactics?.distance_ft).toBe(60);
    expect(patchBody.combat_tactics?.distance_ft, `width=${width} tactics missing after patch`).toBe(60);

    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await clickOverviewResume(page);
    await waitForGameScreenIdle(page);
    await syncPlayScreen(page);

    const combat = page.locator('.combat-screen.combat-v2');
    await expect(combat).toBeVisible({ timeout: 30_000 });
    // Locale sync PATCHes settings; target distance must survive hydration (not only first paint).
    const tactics = combat.locator('.combat-tactics-strip');
    await expect(tactics).toBeVisible({ timeout: 30_000 });
    const targetContext = combat.getByTestId('combat-action-target-context');
    await expect(targetContext).toContainText(csMetres('18'));

    const beforeAdvance = prScreenshotPath(PR_SHOT_DIR, `kobold-18m-${width}px.png`);
    if (beforeAdvance) {
      await combat.screenshot({ path: beforeAdvance });
    }

    const advance = page.getByRole('button', { name: ADVANCE_BTN });
    const stream = playStreamResponse(page);
    await advance.click();
    await stream;
    await waitForGameScreenIdle(page);
    await expect(targetContext).toContainText(csMetres('13,5'), { timeout: 20_000 });
    const afterAdvance = prScreenshotPath(PR_SHOT_DIR, `kobold-after-advance-${width}px.png`);
    if (afterAdvance) {
      await combat.screenshot({ path: afterAdvance });
      await testInfo.attach(`kobold-metres-${width}px`, {
        path: afterAdvance,
        contentType: 'image/png',
      });
    }
  });
}

test('combat units metres paralyzed 375px (no movement row)', async ({ page, request }, testInfo) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.classIdentity + 51_375, { language_code: 'cs' });
  await page.setViewportSize({ width: 375, height: 820 });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
  const token = await apiTelegramToken(request, initData);
  const response = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Metres paralyzed',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 14, dexterity: 14, constitution: 12, intelligence: 10, wisdom: 10, charisma: 10 },
    },
  });
  const fighter = await response.json() as { id: string };
  await startCellarCombat(request, token, fighter.id);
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
  const tactics = combat.locator('.combat-tactics-strip');
  const decisionContext = combat.getByTestId('combat-decision-context');
  await expect(decisionContext).toBeVisible({ timeout: 30_000 });
  await expect(combat.getByTestId('combat-action-target-context')).toContainText(csMetres('18'));
  await expect(decisionContext).not.toContainText(/Zbyva pohybu|Zbývá pohybu|Movement left/i);
  await expect(tactics).toHaveCount(0);
  const outfile = prScreenshotPath(PR_SHOT_DIR, 'paralyzed-no-movement-375px.png');
  if (outfile) {
    await combat.screenshot({ path: outfile });
    await testInfo.attach('paralyzed-metres', { path: outfile, contentType: 'image/png' });
  }
});
