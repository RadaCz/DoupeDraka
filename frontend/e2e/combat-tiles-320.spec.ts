import { expect, test, type Page } from '@playwright/test';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startCellarCombat, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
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
function patchKoboldOutOfReach(
  characterId: string,
  page: Page,
  distanceFt: number,
  movementRemainingFt: number,
) {
  return page.route(new RegExp(`/characters/${characterId}(\\?|$)`), async route => {
    if (route.request().method() !== 'GET') {
      await route.continue();
      return;
    }
    const upstream = await route.fetch();
    const body = await upstream.json() as Record<string, unknown>;
    const tactics = (body.combat_tactics as Record<string, unknown> | undefined) ?? {};
    body.combat_distance_ft = distanceFt;
    body.combat_tactics = {
      ...tactics,
      distance_ft: distanceFt,
      movement_remaining_ft: movementRemainingFt,
      speed_ft: tactics.speed_ft ?? 30,
      weapon_range: {
        ...(tactics.weapon_range as Record<string, unknown> | undefined),
        can_attack: false,
        normal_ft: 5,
        long_ft: 0,
        weapon_key: 'longsword',
        denial: 'Out of weapon reach.',
      },
    };
    body.combatant = {
      ...(body.combatant as Record<string, unknown> | undefined),
      name: 'Kobold skirmisher',
      hp: 5,
      max_hp: 5,
      armor_class: 12,
    };
    body.in_combat = true;
    body.combat_turn = 'player';
    await route.fulfill({
      status: upstream.status(),
      headers: upstream.headers(),
      contentType: 'application/json',
      body: JSON.stringify(body),
    });
  });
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
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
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
  await patchKoboldOutOfReach(fighter.id, page, 45, 15);

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
  await waitForGameScreenIdle(page);
  await syncPlayScreen(page);

  const combat = page.locator('.combat-screen.combat-v2');
  await expect(combat).toBeVisible({ timeout: 30_000 });
  const tactics = combat.locator('.combat-tactics-strip');
  await expect(tactics).toContainText(csMetres('13,5'));
  await expect(tactics).toContainText(csMetres('4,5'));

  const movementLine = tactics.locator('.combat-tactics-nowrap');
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

  const denial = page.locator('.combat-deck-denial');
  await expect(denial).toBeVisible();
  const grid = page.locator('.combat-action-grid-main');
  const denialBox = await denial.boundingBox();
  const gridBox = await grid.boundingBox();
  expect(denialBox).not.toBeNull();
  expect(gridBox).not.toBeNull();
  expect(denialBox!.y).toBeGreaterThanOrEqual(gridBox!.y + gridBox!.height - 1);
});