/**
 * Controlled pack, not a Chapter One find.
 * The test places five white shards. The player fuses them from the pack card.
 * Those five become one green shard. Reload keeps it. No Echo shard is added or spent.
 * Five green shards still do not craft a catalog weapon here.
 * Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const HERO_NAME = 'Cress';

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

test('Five white shards fuse from the pack card, and reload keeps the green shard', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.whiteShardFusePack);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: HERO_NAME,
    race: 'Human',
    characterClass: 'Fighter',
    background: 'Folk Hero',
  });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  const placed = await request.post(`${E2E_API_BASE}/characters/${characterId}/__e2e/white-shards`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(placed.ok()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!);
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await pack.getByRole('button', { name: /White shard|bílý střep/i }).click();
  await page.getByRole('button', { name: /^Fuse white shards$|^Složit bílé střepy$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(pack.getByRole('button', { name: /Green shard|zelený střep/i })).toBeVisible();
  await expect(pack.getByRole('button', { name: /White shard|bílý střep/i })).toHaveCount(0);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.name).toBe(HERO_NAME);
  expect(countItem(state.inventory, 'White shard')).toBe(0);
  expect(countItem(state.inventory, 'Green shard')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await page.reload();
  const continueBtn = page.locator('[data-action="continue-adventure"]');
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByTestId('inventory-fantasy-pack').getByRole('button', { name: /Green shard|zelený střep/i })).toBeVisible();
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(HERO_NAME);
  expect(countItem(kept.inventory, 'Green shard')).toBe(1);
  expect(countItem(kept.inventory, 'White shard')).toBe(0);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
});
