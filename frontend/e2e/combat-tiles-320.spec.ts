import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startCellarCombat, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { clickOverviewResume } from './chapter-one-complete-ui-helpers.ts';
import { csMetres } from './combat-metres-locale.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');

/**
 * Persist out-of-reach combat distance in the E2E SQLite DB.
 * page.route GET patches alone lose to settings PATCH (narration language sync),
 * which replaces character state from the authoritative DB payload — that race
 * failed CI #603 e2e(extended) on the same tree as green tip #602.
 */
function patchE2ECombatDistance(characterId: string, distanceFt: number, movementFt: number) {
  const dbDir = process.env.E2E_DATABASE_DIRECTORY;
  const e2ePython = process.env.E2E_PYTHON;
  if (!dbDir || !e2ePython) {
    throw new Error('E2E_DATABASE_DIRECTORY and E2E_PYTHON must be set');
  }
  const dbPath = resolve(dbDir, 'e2e.db');
  const grantScript = resolve(REPO_ROOT, 'frontend/e2e/support/grant-character-spells.py');
  execFileSync(
    e2ePython,
    [
      grantScript,
      dbPath,
      characterId,
      '--distance-ft',
      String(distanceFt),
      '--movement-ft',
      String(movementFt),
    ],
    { cwd: REPO_ROOT, stdio: 'pipe' },
  );
}

function boxesOverlap(
  a: { x: number; y: number; width: number; height: number },
  b: { x: number; y: number; width: number; height: number },
): boolean {
  return !(
    a.x + a.width <= b.x
    || b.x + b.width <= a.x
    || a.y + a.height <= b.y
    || b.y + b.height <= a.y
  );
}

test.describe.configure({ mode: 'serial' });

test('combat tiles 320px layout — hubs, movement nowrap, attack height, deck denial', async ({ page, request }) => {
  test.setTimeout(180_000);
  const width = 320;
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 62_320;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await page.setViewportSize({ width, height: 820 });
  // One init script owns locale — follow-up addInitScript('cs') races mockTelegram default EN.
  await mockTelegramWebApp(page, initData, { locale: 'cs' });
  const token = await apiTelegramToken(request, initData);
  const response = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Tiles 320',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
    },
  });
  const fighter = await response.json() as { id: string };
  await startCellarCombat(request, token, fighter.id, 'goblin scout');
  patchE2ECombatDistance(fighter.id, 45, 15);

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  // API-started combat → Overview offers Return to the fight, not Continue adventure.
  await clickOverviewResume(page);
  await waitForGameScreenIdle(page);
  await syncPlayScreen(page);

  const combat = page.locator('.combat-screen.combat-v2');
  await expect(combat).toBeVisible({ timeout: 30_000 });
  const tactics = combat.locator('.combat-tactics-strip');
  const targetContext = combat.getByTestId('combat-action-target-context');
  await expect(targetContext).toContainText(csMetres('13,5'));
  await expect(tactics).toContainText(csMetres('4,5'));

  const movementLine = tactics.locator('.combat-tactics-line').filter({ hasText: /Zbývá pohybu/i });
  await expect(movementLine).toBeVisible();
  const movementStrong = movementLine.locator('strong');
  await expect(movementStrong).toHaveText(csMetres('4,5'));
  expect(await movementStrong.evaluate(el => el.getClientRects().length)).toBe(1);

  const abilities = page.locator('[data-combat-action-id="abilities"]');
  const items = page.locator('[data-combat-action-id="items"]');
  await expect(abilities).toBeVisible();
  await expect(items).toBeVisible();
  const abilitiesBox = await abilities.boundingBox();
  const itemsBox = await items.boundingBox();
  expect(abilitiesBox).not.toBeNull();
  expect(itemsBox).not.toBeNull();
  expect(boxesOverlap(abilitiesBox!, itemsBox!)).toBe(false);

  const attack = page.locator('[data-combat-action-id="attack"]');
  const defend = page.locator('[data-combat-action-id="defend"]');
  const attackBox = await attack.boundingBox();
  const defendBox = await defend.boundingBox();
  expect(attackBox).not.toBeNull();
  expect(defendBox).not.toBeNull();
  expect(Math.abs(attackBox!.height - defendBox!.height)).toBeLessThan(0.75);
  await expect(attack.locator('.combat-action-reason')).toHaveCount(0);

  const hint = combat.locator('.combat-tactical-hint-deck');
  await expect(hint).toBeVisible({ timeout: 15_000 });
  await expect(hint).toContainText(/Sprintem|dosah|Přibliž|Advance|Sprint|melee/i);
  const grid = page.locator('.combat-action-grid-main');
  const hintBox = await hint.boundingBox();
  const gridBox = await grid.boundingBox();
  expect(hintBox).not.toBeNull();
  expect(gridBox).not.toBeNull();
  expect(hintBox!.y).toBeLessThanOrEqual(gridBox!.y + 1);
});
