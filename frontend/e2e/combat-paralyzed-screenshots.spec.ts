import { expect, test, type Locator, type Page } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startCellarCombat, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const API = 'http://127.0.0.1:8001';
const WIDTHS = [320, 360, 375, 390, 430] as const;
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SCREENSHOT_DIR = join(REPO_ROOT, 'docs/pr-screenshots/combat-paralyzed');

const CONTINUE_BTN = /^Continue$|^Pokračovat$/i;
const COMBAT_ACTIONS = /combat actions|bojové akce/i;
/** Engine paralyzed-turn status — assert both locales (fixture prefers CS). */
const PARALYZED_STATUS =
  /Tento tah nemůžeš jednat|You are paralyzed this turn and cannot act/i;

/**
 * Persist paralyzed in the E2E SQLite DB.
 * page.route GET patches alone lose to settings PATCH (narration language sync),
 * which replaces character state from the authoritative DB payload — same race
 * class as combat-tiles distance (CI #603) and this tip's visual fail (CI #610).
 */
function patchE2EParalyzedCondition(characterId: string) {
  const dbDir = process.env.E2E_DATABASE_DIRECTORY;
  const e2ePython = process.env.E2E_PYTHON;
  if (!dbDir || !e2ePython) {
    throw new Error('E2E_DATABASE_DIRECTORY and E2E_PYTHON must be set');
  }
  const dbPath = resolve(dbDir, 'e2e.db');
  const grantScript = resolve(REPO_ROOT, 'frontend/e2e/support/grant-character-spells.py');
  execFileSync(
    e2ePython,
    [grantScript, dbPath, characterId, '--condition', 'paralyzed'],
    { cwd: REPO_ROOT, stdio: 'pipe' },
  );
}

test.describe.configure({ mode: 'serial' });

async function assertControlFullyInViewportWithoutScroll(page: Page, control: Locator) {
  await expect(control).toBeVisible();
  const scrollState = await page.evaluate(() => ({
    scrollY: window.scrollY,
    pageScrollable: document.documentElement.scrollHeight > window.innerHeight + 1,
  }));
  expect(scrollState.scrollY).toBe(0);
  expect(scrollState.pageScrollable).toBe(false);

  const box = await control.boundingBox();
  expect(box).not.toBeNull();
  const safeBottom = await page.evaluate(() => {
    const raw = getComputedStyle(document.documentElement).getPropertyValue('--app-safe-bottom').trim();
    if (!raw) return 0;
    return Number.parseFloat(raw) || 0;
  });
  const viewport = page.viewportSize();
  expect(viewport).not.toBeNull();
  const maxBottom = viewport!.height - safeBottom;
  expect(box!.y).toBeGreaterThanOrEqual(0);
  expect(box!.y + box!.height).toBeLessThanOrEqual(maxBottom + 0.5);
}

for (const width of WIDTHS) {
  test(`paralyzed combat UI ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(120_000);
    mkdirSync(SCREENSHOT_DIR, { recursive: true });
    const telegramId = E2E_TELEGRAM_ID.classIdentity + 4100 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
    await page.setViewportSize({ width, height: 740 });
    await mockTelegramWebApp(page, initData, { locale: 'cs' });
    const token = await apiTelegramToken(request, initData);

    const response = await request.post(`${API}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Paralyzed UI ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
      },
    });
    expect(response.ok()).toBeTruthy();
    const fighter = await response.json() as { id: string };

    await startCellarCombat(request, token, fighter.id, 'goblin scout');
    patchE2EParalyzedCondition(fighter.id);

    // Belt-and-suspenders: keep GET patch, but DB persist is the durable authority
    // after narration-language settings PATCH (CI #610 evidence).
    await page.route(`**/characters/${fighter.id}`, async route => {
      if (route.request().method() !== 'GET') {
        await route.continue();
        return;
      }
      const upstream = await route.fetch();
      const body = await upstream.json() as Record<string, unknown>;
      body.conditions = [{
        condition_id: 'paralyzed',
        source_id: 'ghoul',
        repeat_save_ability: 'constitution',
        repeat_save_dc: 10,
      }];
      body.combat_turn = 'player';
      body.in_combat = true;
      await route.fulfill({
        status: upstream.status(),
        headers: upstream.headers(),
        contentType: 'application/json',
        body: JSON.stringify(body),
      });
    });

    await page.goto('/');
    await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
    await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
    await waitForGameScreenIdle(page);
    await syncPlayScreen(page);

    await expect(page.locator('html')).toHaveAttribute('lang', 'cs');
    const deck = page.getByRole('group', { name: COMBAT_ACTIONS });
    await expect(deck).toBeVisible({ timeout: 30_000 });
    // Prefer Czech (fixture locale); EN accepted only if copy path drifts mid-render.
    await expect(deck.getByText(PARALYZED_STATUS)).toBeVisible({ timeout: 15_000 });
    await expect(deck.getByText(/Tento tah nemůžeš jednat/i)).toBeVisible();
    const continueBtn = deck.getByRole('button', { name: CONTINUE_BTN });
    await expect(continueBtn).toBeVisible();
    await expect(deck.getByRole('button', { name: /^Útok\b|^Attack\b/i })).toHaveCount(0);
    if (width === 320) {
      await assertControlFullyInViewportWithoutScroll(page, continueBtn);
    }

    const outfile = join(SCREENSHOT_DIR, `combat-paralyzed-${width}px.png`);
    await page.locator('.combat-screen.combat-v2').screenshot({ path: outfile });
    await testInfo.attach(`combat-paralyzed-${width}px`, { path: outfile, contentType: 'image/png' });
  });
}

test('paralyzed Continue sends end turn', async ({ page, request }) => {
  test.setTimeout(120_000);
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 4199;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData, { locale: 'cs' });
  const token = await apiTelegramToken(request, initData);

  const response = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Paralyzed end turn',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
    },
  });
  const fighter = await response.json() as { id: string };
  await startCellarCombat(request, token, fighter.id, 'goblin scout');
  patchE2EParalyzedCondition(fighter.id);

  let lastAction = '';
  await page.route(`**/characters/${fighter.id}/actions/stream`, async route => {
    const payload = route.request().postDataJSON() as { action?: string };
    lastAction = payload.action ?? '';
    await route.continue();
  });

  await page.route(`**/characters/${fighter.id}`, async route => {
    if (route.request().method() !== 'GET') {
      await route.continue();
      return;
    }
    const upstream = await route.fetch();
    const body = await upstream.json() as Record<string, unknown>;
    body.conditions = [{
      condition_id: 'paralyzed',
      source_id: 'ghoul',
      repeat_save_ability: 'constitution',
      repeat_save_dc: 10,
    }];
    body.combat_turn = 'player';
    body.in_combat = true;
    await route.fulfill({
      status: upstream.status(),
      headers: upstream.headers(),
      contentType: 'application/json',
      body: JSON.stringify(body),
    });
  });

  await page.goto('/');
  await page.getByRole('button', { name: /pokračovat v dobrodružství|continue adventure/i }).click();
  await waitForGameScreenIdle(page);
  await syncPlayScreen(page);

  const deck = page.getByRole('group', { name: COMBAT_ACTIONS });
  await expect(deck.getByText(PARALYZED_STATUS)).toBeVisible({ timeout: 15_000 });
  await deck.getByRole('button', { name: CONTINUE_BTN }).click();
  await waitForGameScreenIdle(page);
  expect(lastAction.trim().toLowerCase()).toBe('end turn');
});