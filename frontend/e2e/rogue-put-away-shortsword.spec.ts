/**
 * "Put away the shortsword" used to come back as narrative.
 * It sheathes the worn blade. Hands stay empty through reload.
 * Auth and character reads only. Playwright ≠ Telegram WebView.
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
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Tess';
const JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

type GearRow = { name?: string; equipped_slot?: string | null };

function wornWeapon(state: { item_instances?: GearRow[] }): string | null {
  const row = (state.item_instances ?? []).find(entry => entry.equipped_slot === 'weapon');
  return row?.name ?? null;
}

test('Put away the shortsword sheathes it, and reload keeps empty hands', async ({ page, request }) => {
  test.setTimeout(120_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.roguePutAway);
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
  let state = await fetchCharacterState(request, token, characterId!) as Awaited<ReturnType<typeof fetchCharacterState>> & {
    item_instances?: GearRow[];
  };
  expect(state.character_class).toBe('rogue');
  expect(state.name).toBe(ROGUE_NAME);
  expect(wornWeapon(state)?.toLowerCase()).toBe('shortsword');

  await submitAdventureAction(page, 'put away the shortsword');
  await expect(page.getByRole('log', { name: JOURNAL })).toContainText(/sheathe your shortsword/i);

  state = await fetchCharacterState(request, token, characterId!) as typeof state;
  expect(wornWeapon(state)).toBeNull();
  expect(state.inventory ?? []).toContain('shortsword');
  expect(state.quest_flags?.weapon_sheathed).toBe(true);

  await page.reload();
  const continueBtn = page.locator('[data-action="continue-adventure"]');
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await waitForAdventureComposerReady(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!) as typeof state;
  expect(kept.name).toBe(ROGUE_NAME);
  expect(wornWeapon(kept)).toBeNull();
  expect(kept.quest_flags?.weapon_sheathed).toBe(true);
});
