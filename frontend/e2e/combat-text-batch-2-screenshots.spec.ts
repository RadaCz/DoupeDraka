import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  fetchCharacterState,
  isCombatReactionPending,
  resolvePendingReactionForE2E,
  startCellarCombat,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { csMetres } from './combat-metres-locale.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const API = 'http://127.0.0.1:8001';
const REPO_ROOT = path.resolve(fileURLToPath(new URL('../..', import.meta.url)));
const REPO_SHOTS = path.join(REPO_ROOT, 'docs/pr-screenshots/combat-text-batch-2');
const WIDTHS = [320, 360, 375, 390, 430] as const;
const TARGET_DISTANCE_FT = 120;

function patchE2ECharacter(characterId: string, ...extraArgs: string[]) {
  const dbDir = process.env.E2E_DATABASE_DIRECTORY;
  const e2ePython = process.env.E2E_PYTHON;
  if (!dbDir || !e2ePython) {
    throw new Error('E2E_DATABASE_DIRECTORY and E2E_PYTHON must be set');
  }
  const dbPath = path.join(dbDir, 'e2e.db');
  const grantScript = path.join(REPO_ROOT, 'frontend/e2e/support/grant-character-spells.py');
  execFileSync(e2ePython, [grantScript, dbPath, characterId, ...extraArgs], { cwd: REPO_ROOT, stdio: 'pipe' });
}

async function stabilizePlayerTurn(
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  await resolvePendingReactionForE2E(request, token, characterId);
  await expect.poll(async () => {
    const probe = await fetchCharacterState(request, token, characterId);
    return probe.combat_turn === 'player' && !isCombatReactionPending(probe);
  }, { timeout: 90_000 }).toBe(true);
}

test.describe.configure({ mode: 'serial' });

for (const width of WIDTHS) {
  test(`combat text batch 2 spell range denial ${width}px @ 120 ft`, async ({ page, request }, testInfo) => {
    test.setTimeout(300_000);
    mkdirSync(REPO_SHOTS, { recursive: true });
    const telegramId = E2E_TELEGRAM_ID.spellGameplay + 70_000 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 920 });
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
        name: `CTB2 cleric ${width}`,
        race: 'human',
        character_class: 'cleric',
        divine_domain: 'life',
        cantrips: ['Guidance', 'Sacred Flame', 'Spare the Dying'],
        level_one_spells: ['Bless', 'Cure Wounds', 'Healing Word', 'Shield of Faith'],
        abilities: { strength: 10, dexterity: 12, constitution: 12, intelligence: 10, wisdom: 16, charisma: 10 },
      },
    });
    expect(response.ok()).toBeTruthy();
    const cleric = (await response.json()) as { id: string };

    patchE2ECharacter(cleric.id, 'Fire Bolt');
    await startCellarCombat(request, token, cleric.id, 'goblin scout');
    patchE2ECharacter(cleric.id, '--distance-ft', String(TARGET_DISTANCE_FT));

    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
    await waitForGameScreenIdle(page);

    await stabilizePlayerTurn(request, token, cleric.id);
    await page.reload();
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
    await waitForGameScreenIdle(page);

    const combat = page.locator('.combat-screen.combat-v2');
    await expect(combat).toBeVisible({ timeout: 30_000 });

    await expect(page.getByText(/Zbývá pohybu/i)).toBeVisible();
    await page.locator('[data-combat-action-id="abilities"]').click();
    const sacredFlame = page.locator('[data-combat-action-id="spell-Sacred Flame"]');
    await expect(sacredFlame).toBeDisabled();
    await expect(sacredFlame.locator('.combat-action-reason')).toHaveText(
      `Posvátný plamen má dosah ${csMetres('18')}. Nepřítel je ${csMetres('36')} daleko.`,
    );

    const outfile = path.join(REPO_SHOTS, `combat-text-batch-2-${width}px.png`);
    await combat.screenshot({ path: outfile });
    await testInfo.attach(`combat-text-batch-2-${width}px`, { path: outfile, contentType: 'image/png' });
  });
}