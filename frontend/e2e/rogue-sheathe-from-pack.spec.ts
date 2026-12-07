/**
 * Human rogue opens the pack and sheathes the worn shortsword from the item card.
 * Reload keeps her hands empty. Auth and character reads only.
 * Playwright ≠ Telegram WebView.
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

const ROGUE_NAME = 'Wren';

type GearRow = { name?: string; equipped_slot?: string | null };

function wornWeapon(state: { item_instances?: GearRow[] }): string | null {
  const row = (state.item_instances ?? []).find(entry => entry.equipped_slot === 'weapon');
  return row?.name ?? null;
}

test('Rogue sheathes the shortsword from the pack, and reload keeps empty hands', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueSheathePack);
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
  const shortsword = pack.getByRole('button', { name: /shortsword|krátký meč/i });
  await expect(shortsword).toContainText(/Equipped|Vybaveno/i);
  await shortsword.click();
  await page.getByRole('button', { name: /^Sheathe weapon$|^Zasunout zbraň$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(shortsword).not.toContainText(/Equipped|Vybaveno/i);

  const sheathed = await fetchCharacterState(request, token, characterId!) as Awaited<ReturnType<typeof fetchCharacterState>> & {
    item_instances?: GearRow[];
  };
  expect(sheathed.name).toBe(ROGUE_NAME);
  expect(wornWeapon(sheathed)).toBeNull();
  expect(sheathed.inventory ?? []).toContain('shortsword');
  expect(sheathed.quest_flags?.weapon_sheathed).toBe(true);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(page.getByTestId('inventory-fantasy-pack').getByRole('button', { name: /shortsword|krátký meč/i })).not.toContainText(/Equipped|Vybaveno/i);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!) as typeof sheathed;
  expect(kept.name).toBe(ROGUE_NAME);
  expect(wornWeapon(kept)).toBeNull();
  expect(kept.quest_flags?.weapon_sheathed).toBe(true);
});
