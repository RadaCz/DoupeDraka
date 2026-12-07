/**
 * One human rogue fuses one green shard from gear she can actually reach at level 1.
 * The creation kit leaves a spare dagger and a second weapon beside the one she wears.
 * She takes off the leather armor, searches the market junk for a handaxe, and
 * searches the crypt biers for a spear. Those five dismantle into white shards.
 * She types the fuse. Reload keeps the green shard. The Echo shard is never in the pack.
 * The road bandit's crossbow and scimitar stay a level-2 fight, already proven in the engine.
 * One green is not the five-green catalog fuse, and this does not imbue a weapon.
 * Auth and character reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  mapTravelHandlingCombat,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Quill';
const JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;
const SPARES = ['dagger', 'shortbow', 'shortsword', 'leather armor', 'handaxe', 'spear'] as const;

function countItem(inventory: string[] | undefined, label: string): number {
  const needle = label.toLowerCase();
  return (inventory ?? []).filter(item => item.toLowerCase() === needle).length;
}

test('Rogue: spare kit, market handaxe, and crypt spear fuse into one green, reload', async ({ page, request }) => {
  test.setTimeout(240_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueFiveWhiteFuse);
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
  expect(state.level).toBe(1);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();
  expect(countItem(state.inventory, 'dagger')).toBe(1);
  expect(countItem(state.inventory, 'shortsword')).toBe(1);
  expect(countItem(state.inventory, 'shortbow')).toBe(1);
  expect(countItem(state.inventory, 'leather armor')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
  await submitAdventureAction(page, 'prohledej harampádí');
  const journal = page.getByRole('log', { name: JOURNAL });
  await expect(journal).toContainText(/you find a handaxe/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'handaxe')).toBe(1);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);

  await mapTravelHandlingCombat(page, request, token, characterId!, /Underground River|Podzemní/i);
  await mapTravelHandlingCombat(page, request, token, characterId!, /Forgotten Crypt|Zapomenut/i);
  await submitAdventureAction(page, 'search the collapsed biers');
  await expect(journal).toContainText(/spear lies across a collapsed bier/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'spear')).toBe(1);
  expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();

  await submitAdventureAction(page, 'take off the leather armor');
  await expect(journal).toContainText(/remove your armor/i);

  for (const label of SPARES) {
    state = await fetchCharacterState(request, token, characterId!);
    if (countItem(state.inventory, 'White shard') >= 5) break;
    await submitAdventureAction(page, `dismantle the ${label}`);
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(countItem(state.inventory, 'White shard')).toBe(5);
  expect(countItem(state.inventory, 'Green shard')).toBe(0);
  expect(countItem(state.inventory, 'Echo shard')).toBe(0);
  expect(
    countItem(state.inventory, 'shortsword') + countItem(state.inventory, 'shortbow'),
  ).toBeGreaterThanOrEqual(1);
  expect(state.in_combat).toBeFalsy();

  await syncPlayScreen(page);
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const pack = page.getByTestId('inventory-fantasy-pack');
  await expect(pack.getByRole('button', { name: /White shard/i })).toBeVisible();
  await expect(pack.getByText('×5')).toBeVisible();

  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  await waitForAdventureComposerReady(page);
  await submitAdventureAction(page, 'fuse the white shards');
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
  expect(kept.name).toBe(ROGUE_NAME);
  expect(countItem(kept.inventory, 'White shard')).toBe(0);
  expect(countItem(kept.inventory, 'Green shard')).toBe(1);
  expect(countItem(kept.inventory, 'Echo shard')).toBe(0);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  const keptPack = page.getByTestId('inventory-fantasy-pack');
  await expect(keptPack.getByRole('button', { name: /Green shard/i })).toBeVisible();
  await expect(keptPack.getByRole('button', { name: /White shard/i })).toHaveCount(0);
});
