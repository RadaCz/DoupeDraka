/**
 * One human rogue, still in the Whispering Cellar.
 * She types "dismantle the dagger". The spare dagger becomes one white shard.
 * The worn shortsword stays. One white shard is not enough to fuse.
 * Reload keeps the shard. No Echo shard is in this pack.
 * Not a five-green fuse, and not a claim that a fresh chapter can fill one.
 * Auth and character reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import { fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import { submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Vesper';
const JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

test('Rogue: dismantle the spare dagger, one white shard cannot fuse, reload', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueDismantleDagger);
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

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('rogue');
  expect(state.name).toBe(ROGUE_NAME);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();
  expect(state.in_combat).toBeFalsy();
  expect(countItem(state.inventory, 'dagger')).toBe(1);
  expect(countItem(state.inventory, 'shortsword')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await submitAdventureAction(page, 'dismantle the dagger');
  const journal = page.getByRole('log', { name: JOURNAL });
  await expect(journal).toContainText(/dismantle the dagger into a white shard/i);

  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'dagger')).toBe(0);
  expect(countItem(state.inventory, 'White shard')).toBe(1);
  expect(countItem(state.inventory, 'shortsword')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(state.in_combat).toBeFalsy();

  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await expect(pack.getByRole('button', { name: /White shard/i })).toBeVisible();
  await expect(pack.getByRole('button', { name: /shortsword/i })).toBeVisible();
  await expect(pack.getByRole('button', { name: /dagger/i })).toHaveCount(0);

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  await submitAdventureAction(page, 'fuse the white shards');
  await expect(journal).toContainText(/need five white shards/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'White shard')).toBe(1);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await submitAdventureAction(page, 'dismantle the shortsword');
  await expect(journal).toContainText(/still wearing that/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'shortsword')).toBe(1);
  expect(countItem(state.inventory, 'White shard')).toBe(1);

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
  expect(kept.name).toBe(ROGUE_NAME);
  expect(countItem(kept.inventory, 'dagger')).toBe(0);
  expect(countItem(kept.inventory, 'White shard')).toBe(1);
  expect(countItem(kept.inventory, 'shortsword')).toBe(1);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByTestId('inventory-fantasy-pack').getByRole('button', { name: /White shard/i })).toBeVisible();
});
