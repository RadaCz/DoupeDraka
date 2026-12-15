/**
 * Human cleric gets hit in a cellar fight, then casts default Cure Wounds.
 * The turn outcome names the healing. Reload keeps the spent slot.
 * Auth and character reads only. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import {
  clickOverviewResume,
  dismissTurnMomentIfPresent,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardCleric,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { characterDefenseValue } from './lib/labels.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const CLERIC_NAME = 'Bryn';

function slotCount(slots: Record<string, number> | undefined): number {
  return Number(slots?.['1'] ?? 0);
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Cleric Cure Wounds names the healing, and reload keeps the spent slot', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.clericCureWounds);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardCleric(page, CLERIC_NAME);
  await waitForAdventureComposerReady(page);

  // Keep the injury precondition deterministic without writing character state
  // through the API: this cleric removes their armor and shield in the UI.
  const navigation = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await navigation.getByRole('button', { name: /^Character$/i }).click();
  await expect(page.getByRole('heading', { name: CLERIC_NAME })).toBeVisible({ timeout: 10_000 });
  const inventoryShortcut = page.getByTestId('character-inventory-shortcut');
  await expect(inventoryShortcut).toBeVisible();
  await inventoryShortcut.click();
  const inventory = page.getByRole('region', { name: /Inventory/i });
  await expect(inventory.getByRole('heading', { name: /Inventory/i })).toBeVisible();
  const armorClass = characterDefenseValue(page);
  await expect(armorClass).toHaveText('18');

  await inventory.getByRole('button', { name: /scale mail/i }).click();
  await page.getByRole('dialog').getByRole('button', { name: /^Unequip armor$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(armorClass).toHaveText('14', { timeout: 20_000 });

  await inventory.getByRole('button', { name: /shield/i }).click();
  await page.getByRole('dialog').getByRole('button', { name: /^Unequip shield$/i }).click();
  await waitForCharacterInventoryIdle(page);
  await expect(armorClass).toHaveText('12', { timeout: 20_000 });

  await navigation.getByRole('button', { name: /^Adventure$/i }).click();
  await expect(page.getByRole('heading', { name: /Whispering Cellar|Šeptající sklep/i })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('cleric');
  expect(state.prepared_spells ?? []).toContain('Cure Wounds');
  const slotsBefore = slotCount(state.spell_slots);

  for (let attempt = 0; attempt < 30 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Cure Wounds can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  const advance = page.getByRole('button', { name: /^Advance\b|^Přiblížit\b|^Priblizit\b/i });
  const sprint = page.getByRole('button', { name: /^Sprint\b/i });
  const endTurn = page.getByRole('button', { name: /^End turn\b|^Konec tahu\b/i });
  const hub = page.getByRole('button', { name: /^Cast spell\b|^Seslat\b/i });
  let healed = false;
  for (let step = 0; step < 14 && !healed; step += 1) {
    state = await fetchCharacterState(request, token, characterId!);
    if (!state.in_combat) break;
    const wounded = (state.hp ?? 0) < (state.max_hp ?? 0);
    const playerTurn = state.combat_turn === 'player';
    const actionFree = !state.combat_flags?.action_used;
    const distanceFt = state.combat_tactics?.distance_ft ?? state.combat_distance_ft ?? 0;
    const movementLeftFt = state.combat_tactics?.movement_remaining_ft
      ?? state.combat_movement_remaining_ft
      ?? 0;
    if (wounded && playerTurn && actionFree) {
      await expect(hub).toBeVisible({ timeout: 10_000 });
      if ((await hub.getAttribute('aria-expanded')) !== 'true') {
        await hub.click();
      }
      const cure = page.getByRole('button', { name: /^Cure Wounds\b|^Léčení ran\b/i });
      if (await cure.isEnabled({ timeout: 1_000 }).catch(() => false)) {
        await clickStream(page, cure);
        healed = true;
        break;
      }
    }
    if (playerTurn && distanceFt > 5 && movementLeftFt > 0
      && await advance.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      await clickStream(page, advance);
    } else if (playerTurn && actionFree && await sprint.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      // Move toward the foe and spend a non-Dodge action; Dodge would give the incoming attack disadvantage.
      await clickStream(page, sprint);
    } else if (await endTurn.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      await clickStream(page, endTurn);
      await dismissTurnMomentIfPresent(page);
    }
    await syncPlayScreen(page);
  }
  expect(healed, 'Expected a wound and a Cure Wounds cast').toBeTruthy();
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Cure Wounds: \+\d+ HP|Léčení ran: \+\d+ HP/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(slotCount(cast.spell_slots)).toBe(slotsBefore - 1);
  expect(cast.prepared_spells ?? []).toContain('Cure Wounds');

  await page.reload();
  await clickOverviewResume(page);
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(CLERIC_NAME);
  expect(slotCount(kept.spell_slots)).toBe(slotsBefore - 1);
  expect(kept.prepared_spells ?? []).toContain('Cure Wounds');
});
