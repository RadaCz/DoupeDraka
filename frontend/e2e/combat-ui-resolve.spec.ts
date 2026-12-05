import { expect, test } from '@playwright/test';
import {
  resolveOpenCombatViaUi,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  fetchCharacterState,
  syncPlayScreen,
} from './chapter-one-e2e-helpers.ts';
import { completeWizardFighter, mockTelegramWebApp, signedTelegramInitData } from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Focused combat-deck driver check — real UI explore → fight → terminate.
 * No __e2e seeds, no postCombatAttack, no forced rolls, no flag mutation.
 */
test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

test('UI combat driver: explore encounter, close distance, finish via deck', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.combatUiResolve + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Combat UI Resolve');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBeFalsy();

  let openedCombat = false;
  let openingDistance = 0;
  for (let attempt = 0; attempt < 24 && !openedCombat; attempt += 1) {
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) {
      openedCombat = true;
      openingDistance = state.combat_tactics?.distance_ft
        ?? state.combat_distance_ft
        ?? 0;
      break;
    }
    const look = page.locator('.suggested-actions-row button').filter({
      hasText: /Look around|Rozhléd|explore|Prozkoum/i,
    });
    if (await look.first().isVisible().catch(() => false)) {
      const streamDone = page.waitForResponse(
        response => response.url().includes('/actions/stream')
          && response.request().method() === 'POST'
          && response.ok(),
        { timeout: 45_000 },
      );
      await look.first().click();
      await streamDone;
    } else {
      await submitAdventureAction(page, 'look around');
    }
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.in_combat,
    'Expected a genuine explore encounter within 24 looks (no e2e combat seed).',
  ).toBeTruthy();
  openingDistance = state.combat_tactics?.distance_ft ?? state.combat_distance_ft ?? openingDistance;

  await syncPlayScreen(page);
  const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  await expect(deck).toBeVisible({ timeout: 15_000 });

  if (openingDistance > 5) {
    const sprint = deck.locator('[data-combat-action-id="sprint"]');
    await expect(sprint, 'Long-range openers must expose Sprint on the combat deck').toBeVisible();
  }

  const result = await resolveOpenCombatViaUi(page, request, token, characterId!);
  expect(result.completedChapter).toBeFalsy();

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat, 'Combat must end through the UI deck driver').toBeFalsy();
  expect(state.location, 'Post-combat location must remain set').toBeTruthy();

  await syncPlayScreen(page);
  const postCombat = page.locator('section.game-screen, section.combat-screen').first();
  await expect(postCombat).toBeVisible({ timeout: 15_000 });
  await expect(deck).toBeHidden({ timeout: 15_000 });
});
