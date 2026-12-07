/**
 * Nyx hides, then strikes the crypt shadow.
 * The seeded dice fail the Investigation check, Hide succeeds, and the
 * shortsword hits with advantage. Weapon damage 5 plus Sneak Attack 3
 * leaves the shadow at 8/16. The shadow's counterattack misses.
 * Reload keeps that wound. Not the whole chapter.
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

test('Rogue: Sneak Attack lands after Hide on the crypt shadow, reload', async ({ page, request }) => {
  test.setTimeout(150_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueSneakAttackShadow);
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

  await clickChipOrSubmit(page, 'cellar.panel_dex', 'work the panel mechanism');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_opened, 'Dexterity work should open the cellar panel').toBe(true);

  await clickChipOrSubmit(page, 'cellar.passage_to_corridor', 'travel to The Sunken Corridor');
  await mapTravelHandlingCombat(page, request, token, characterId!, /Underground River|Podzemní/i);
  await mapTravelHandlingCombat(page, request, token, characterId!, /Forgotten Crypt|Zapomenut/i);
  await syncPlayScreen(page);

  await clickChipOrSubmit(page, 'crypt.inspect_sarcophagus', 'inspect the cracked sarcophagus');
  await clickChipIntoCombat(page, 'crypt.investigate_relic', 'investigate the relic');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(state.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(state.in_combat).toBe(true);
  expect(state.combatant?.hp).toBe(16);
  expect(state.hp).toBe(10);

  const sneak = page.getByTestId('combat-sneak-attack-status');
  await expect(sneak).toHaveText('Sneak Attack');

  const hide = page.locator('[data-combat-action-id="hide"]');
  await expect(hide).toBeEnabled({ timeout: 20_000 });
  let stream = playStreamResponse(page);
  await hide.click();
  await stream;
  await dismissTurnMomentIfPresent(page);

  state = await fetchCharacterState(request, token, characterId!);
  expect(flag(state, 'hidden')).toBe(true);
  expect(flag(state, 'attack_advantage')).toBe(true);
  expect(state.combatant?.hp).toBe(16);
  await expect(sneak).toHaveText('Sneak Attack ready');

  const attack = page.locator('[data-combat-action-id="attack"]');
  await expect(attack).toBeEnabled({ timeout: 20_000 });
  stream = playStreamResponse(page);
  await attack.click();
  await stream;
  await dismissTurnMomentIfPresent(page);

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBe(true);
  expect(state.hp).toBe(10);
  expect(state.combatant?.hp).toBe(8);
  expect(flag(state, 'hidden')).toBe(false);
  expect(flag(state, 'attack_advantage')).toBe(false);
  await expect(page.getByText(/HP 8\/16/)).toBeVisible();
  await expect(sneak).toHaveText('Sneak Attack');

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
  expect(told.in_combat).toBe(true);
  expect(told.hp).toBe(10);
  expect(told.combatant?.hp).toBe(8);
  expect(flag(told, 'hidden')).toBe(false);
  await expect(page.getByText(/HP 8\/16/)).toBeVisible();
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
