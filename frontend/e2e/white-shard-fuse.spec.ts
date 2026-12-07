/**
 * Controlled pack, not a Chapter One find.
 * The test places five white shards. The player then types "fuse the white shards".
 * Those five become one green shard. Reload keeps it. No Echo shard is added or spent.
 * A fresh chapter still cannot gather five whites. Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import { submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const HERO_NAME = 'Sable';
const JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

test('Five white shards fuse into one green shard when the player says so', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.whiteShardFuse);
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

  let state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'White shard')).toBe(5);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!);
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await expect(pack.getByRole('button', { name: /White shard/i })).toBeVisible();
  await expect(pack.getByText('×5')).toBeVisible();

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  await submitAdventureAction(page, 'fuse the white shards');
  const journal = page.getByRole('log', { name: JOURNAL });
  await expect(journal).toContainText(/five white shards fuse into one green shard/i);

  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'White shard')).toBe(0);
  expect(countItem(state.inventory, 'Green shard')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  const kept = await fetchCharacterState(
    request,
    await apiTelegramToken(request, initData),
    characterId!,
  );
  expect(kept.name).toBe(HERO_NAME);
  expect(countItem(kept.inventory, 'White shard')).toBe(0);
  expect(countItem(kept.inventory, 'Green shard')).toBe(1);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);

  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const keptPack = page.getByTestId('inventory-fantasy-pack');
  await expect(keptPack.getByRole('button', { name: /Green shard/i })).toBeVisible();
  await expect(keptPack.getByRole('button', { name: /White shard/i })).toHaveCount(0);
});
