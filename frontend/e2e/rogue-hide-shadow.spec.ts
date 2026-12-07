/**
 * One human rogue beat on the existing Chapter One path.
 * He opens the cellar, walks corridor → river → crypt, and studies the relic.
 * The seeded dice fail that Investigation check, so the shadow rises.
 * Hide is a bonus-action Stealth check. Success marks him hidden and ready for Sneak Attack.
 * Reload keeps the fight and that advantage. He does not attack.
 * Not a claim that every crypt visit spawns a shadow, and not the whole chapter.
 * Auth and character reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen, type CharacterSnapshot } from './chapter-one-e2e-helpers.ts';
import {
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });

const ROGUE_NAME = 'Nyx';

function flag(state: CharacterSnapshot, key: string): boolean {
  return state.combat_flags?.[key] === true;
}

async function clickChipOrSubmit(page: Page, interactionId: string, text: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  if (await chip.isVisible().catch(() => false)) {
    await dismissTurnMomentIfPresent(page);
    const stream = playStreamResponse(page);
    await chip.click();
    await stream;
    await waitForAdventureComposerIdle(page);
    return;
  }
  await submitAdventureAction(page, text);
}

/** Combat replaces the adventure composer, so the relic chip must not wait for Send. */
async function clickChipIntoCombat(page: Page, interactionId: string, text: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await dismissTurnMomentIfPresent(page);
  if (await chip.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await chip.click();
    await stream;
  } else {
    await submitAdventureAction(page, text);
  }
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
}

test('Rogue: Hide against the crypt shadow sets up Sneak Attack, reload', async ({ page, request }) => {
  test.setTimeout(150_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueHideShadow);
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

  await submitAdventureAction(page, 'inspect the scratches around the stone panel');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_marked).toBe(true);
  expect(state.in_combat).toBeFalsy();

  await clickChipOrSubmit(page, 'cellar.panel_dex', 'work the panel mechanism');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_opened, 'Dexterity work should open the cellar panel').toBe(true);

  await clickChipOrSubmit(page, 'cellar.passage_to_corridor', 'travel to The Sunken Corridor');
  await mapTravelHandlingCombat(page, request, token, characterId!, /Underground River|Podzemní/i);
  await mapTravelHandlingCombat(page, request, token, characterId!, /Forgotten Crypt|Zapomenut/i);
  await syncPlayScreen(page);

  state = await fetchCharacterState(request, token, characterId!);
  expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();
  expect(state.in_combat).toBeFalsy();

  await clickChipOrSubmit(page, 'crypt.inspect_sarcophagus', 'inspect the cracked sarcophagus');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.crypt_sarcophagus_inspected).toBe(true);

  await clickChipIntoCombat(page, 'crypt.investigate_relic', 'investigate the relic');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(state.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(state.in_combat).toBe(true);
  expect(state.combatant?.name ?? '').toMatch(/Shadow/i);
  expect(state.combatant?.hp).toBe(16);
  expect(flag(state, 'attack_advantage')).toBe(false);
  expect(flag(state, 'hidden')).toBe(false);

  const sneak = page.getByTestId('combat-sneak-attack-status');
  await expect(sneak).toHaveText('Sneak Attack');

  const hide = page.locator('[data-combat-action-id="hide"]');
  await expect(hide).toBeEnabled({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await hide.click();
  await stream;
  await dismissTurnMomentIfPresent(page);

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.hp ?? 0).toBeGreaterThan(0);
  expect(state.in_combat).toBe(true);
  expect(state.combatant?.hp).toBe(16);
  expect(flag(state, 'hidden')).toBe(true);
  expect(flag(state, 'attack_advantage')).toBe(true);
  await expect(sneak).toBeVisible();
  await expect(sneak).toHaveText('Sneak Attack ready');
  await expect(sneak).toHaveAttribute('title', /1d6 extra on a hit with a finesse weapon/i);
  await expect(page.getByText(/Bonus action — spent|Bonusová akce — použit/i)).toBeVisible();

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 20_000 }).catch(() => false)) {
    await continueBtn.click();
  }
  await syncPlayScreen(page);
  const told = await fetchCharacterState(
    request,
    await apiTelegramToken(request, initData),
    characterId!,
  );
  expect(told.character_class).toBe('rogue');
  expect(told.name).toBe(ROGUE_NAME);
  expect(told.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(told.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(told.in_combat).toBe(true);
  expect(told.combatant?.hp).toBe(16);
  expect((told.hp ?? 0)).toBeGreaterThan(0);
  expect(flag(told, 'hidden')).toBe(true);
  expect(flag(told, 'attack_advantage')).toBe(true);
  await expect(page.getByTestId('combat-sneak-attack-status')).toHaveText('Sneak Attack ready');
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
