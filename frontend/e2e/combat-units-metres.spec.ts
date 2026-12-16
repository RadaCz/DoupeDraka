import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  fetchCharacterState,
  startCellarCombat,
  syncPlayScreen,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { CS_METRE, csMetres } from './combat-metres-locale.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = path.resolve(fileURLToPath(new URL('../..', import.meta.url)));
const ADVANCE_BTN = /^Advance\b|^Přiblížit|^Priblizit/i;

function patchE2ECombatDistance(characterId: string, distanceFt: number) {
  const dbDir = process.env.E2E_DATABASE_DIRECTORY;
  const e2ePython = process.env.E2E_PYTHON;
  if (!dbDir || !e2ePython) {
    throw new Error('E2E_DATABASE_DIRECTORY and E2E_PYTHON must be set');
  }
  const dbPath = path.join(dbDir, 'e2e.db');
  const grantScript = path.join(REPO_ROOT, 'frontend/e2e/support/grant-character-spells.py');
  execFileSync(e2ePython, [grantScript, dbPath, characterId, '--distance-ft', String(distanceFt)], {
    cwd: REPO_ROOT,
    stdio: 'pipe',
  });
}

test.describe.configure({ mode: 'serial' });

test('cs combat UI shows kobold at 18 m and updates after Advance', async ({ page, request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 40_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => {
    try {
      localStorage.setItem('app_locale', 'cs');
    } catch {
      /* ignore */
    }
  });
  const token = await apiTelegramToken(request, initData);
  const created = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Metres kobold',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
    },
  });
  const fighter = await created.json() as { id: string };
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
  await expect(combat.locator('.combat-battlefield-caption')).toContainText(csMetres('18'));

  const advance = page.getByRole('button', { name: ADVANCE_BTN });
  await expect(advance).toBeEnabled();
  const stream = playStreamResponse(page);
  await advance.click();
  await stream;
  await waitForGameScreenIdle(page);

  const state = await fetchCharacterState(request, token, fighter.id);
  const distFt = state.combat_tactics?.distance_ft ?? state.combat_distance_ft ?? 0;
  expect(distFt).toBeLessThan(50);
  expect(distFt).toBeGreaterThan(5);
  await expect(targetContext).toContainText(new RegExp(`13,5${CS_METRE}|12${CS_METRE}|10,5${CS_METRE}`));
});
