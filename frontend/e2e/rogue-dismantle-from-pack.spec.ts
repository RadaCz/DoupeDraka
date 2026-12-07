/**
 * Human rogue opens the pack and dismantles the spare dagger from the item card.
 * The worn shortsword stays. One white shard remains after reload.
 * Auth and character reads only. Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Nell';

type GearRow = { name?: string; equipped_slot?: string | null };

function wornWeapon(state: { item_instances?: GearRow[] }): string | null {
  const row = (state.item_instances ?? []).find(entry => entry.equipped_slot === 'weapon');
  return row?.name ?? null;
}

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

test('Rogue dismantles the spare dagger from the pack, and reload keeps the white shard', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueDismantlePack);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: ROGUE_NAME,
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await pack.getByRole('button', { name: /dagger|dýk/i }).click();
  await page.getByRole('button', { name: /^Dismantle$|^Rozebrat$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(pack.getByRole('button', { name: /white shard|bílý střep/i })).toBeVisible();
  await expect(pack.getByRole('button', { name: /dagger|dýk/i })).toHaveCount(0);

  const state = await fetchCharacterState(request, token, characterId!) as Awaited<ReturnType<typeof fetchCharacterState>> & {
    item_instances?: GearRow[];
  };
  expect(state.name).toBe(ROGUE_NAME);
  expect(wornWeapon(state)?.toLowerCase()).toBe('shortsword');
  expect(countItem(state.inventory, 'dagger')).toBe(0);
  expect(countItem(state.inventory, 'White shard')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await page.reload();
  const continueBtn = page.locator('[data-action="continue-adventure"]');
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByTestId('inventory-fantasy-pack').getByRole('button', { name: /white shard|bílý střep/i })).toBeVisible();
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!) as typeof state;
  expect(kept.name).toBe(ROGUE_NAME);
  expect(wornWeapon(kept)?.toLowerCase()).toBe('shortsword');
  expect(countItem(kept.inventory, 'White shard')).toBe(1);
  expect(countItem(kept.inventory, 'dagger')).toBe(0);
});
