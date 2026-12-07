/**
 * Elf wizard casts the default Mage Armor in a cellar fight.
 * The turn outcome names the new AC. Reload keeps the ward.
 * Auth/state reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { dismissTurnMomentIfPresent, submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const WIZARD_NAME = 'Eland';

function slotCount(slots: Record<string, number> | undefined): number {
  return Number(slots?.['1'] ?? 0);
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Wizard Mage Armor shows the new AC, and reload keeps it', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.wizardMageArmor);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardWizardCaster(page, WIZARD_NAME);
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('wizard');
  expect(state.name).toBe(WIZARD_NAME);
  expect(state.known_spells ?? []).toContain('Mage Armor');
  expect(state.mage_armor_active).toBeFalsy();
  const slotsBefore = slotCount(state.spell_slots);
  const acBefore = state.armor_class ?? 0;

  for (let attempt = 0; attempt < 30 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Mage Armor can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  const hub = page.getByRole('button', { name: /^Cast spell\b|^Seslat\b/i });
  await expect(hub).toBeVisible({ timeout: 15_000 });
  if ((await hub.getAttribute('aria-expanded')) !== 'true') {
    await hub.click();
  }
  const mageArmor = page.getByRole('button', { name: /^Mage Armor\b|^Mágova zbroj\b/i });
  await expect(mageArmor).toBeEnabled({ timeout: 15_000 });
  await clickStream(page, mageArmor);
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Mage Armor: AC \d+ \(13 \+ DEX\)|Mage Armor: OČ \d+ \(13 \+ OBR\)/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.mage_armor_active).toBe(true);
  expect(cast.armor_class ?? 0).toBeGreaterThan(acBefore);
  expect(slotCount(cast.spell_slots)).toBe(slotsBefore - 1);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(WIZARD_NAME);
  expect(kept.mage_armor_active).toBe(true);
  expect(kept.armor_class).toBe(cast.armor_class);
  expect(slotCount(kept.spell_slots)).toBe(slotsBefore - 1);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
