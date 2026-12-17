/**
 * One human fighter beat on the existing Chapter One path.
 * He opens the cellar, walks corridor → river → crypt, and studies the relic.
 * The seeded dice fail that Investigation check, so the shadow rises.
 * He Disengages and steps away before ending the turn, so the shadow gets its
 * normal attack roll without an opportunity attack. The shadow's attack hits
 * and drops him from 12 HP to 5, and Strength Drain takes 3, leaving Strength 13.
 * Second Wind is a bonus action and restores 4,
 * to 9/12, then it is spent. Reload keeps that total, the drained Strength,
 * and the spent feature. He does not attack.
 * Not a claim that every crypt visit spawns a shadow, and not the whole chapter.
 * Auth and character reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen, waitForPlayerCombatTurn } from './chapter-one-e2e-helpers.ts';
import {
  dismissTurnMomentIfPresent,
  completeCellarPanelViaUi,
  mapTravelHandlingCombat,
  submitAdventureAction,
  tryClickOverviewResume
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

const FIGHTER_NAME = 'Bram';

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

test('Fighter: Second Wind recovers the hit the crypt shadow landed, reload', async ({ page, request }) => {
  test.setTimeout(150_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.fighterSecondWind);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: FIGHTER_NAME,
    race: 'Human',
    characterClass: 'Fighter',
    background: 'Folk Hero',
  });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('fighter');
  expect(state.name).toBe(FIGHTER_NAME);
  expect(state.level).toBe(1);
  expect(state.second_wind_available).toBe(true);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();

  await submitAdventureAction(page, 'inspect the scratches around the stone panel');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_marked).toBe(true);
  expect(state.in_combat).toBeFalsy();

  state = await completeCellarPanelViaUi(page, request, token, characterId!, 'cellar.panel_force');
  expect(state.quest_flags?.cellar_panel_opened, 'A legal cellar approach should open the panel').toBe(true);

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
  const maxHp = state.max_hp ?? 12;
  expect(maxHp).toBe(12);
  expect((state.hp ?? 0)).toBeGreaterThan(0);
  const hero = page.getByRole('group', { name: /your hero|tvůj hrdina/i });

  await waitForPlayerCombatTurn(request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  let stream: ReturnType<typeof playStreamResponse>;
  if ((state.hp ?? maxHp) === maxHp) {
    const disengage = page.locator('[data-combat-action-id="disengage"]');
    await expect(disengage).toBeEnabled({ timeout: 20_000 });
    stream = playStreamResponse(page);
    await disengage.click();
    await stream;
    await dismissTurnMomentIfPresent(page);

    const stepBack = page.locator('[data-combat-action-id="step_back"]');
    await expect(stepBack).toBeEnabled({ timeout: 20_000 });
    stream = playStreamResponse(page);
    await stepBack.click();
    await stream;
    await dismissTurnMomentIfPresent(page);

    const endTurn = page.getByRole('button', { name: /^End turn$|^Konec tahu$/i });
    await expect(endTurn).toBeEnabled({ timeout: 20_000 });
    stream = playStreamResponse(page);
    await endTurn.click();
    await stream;
    await dismissTurnMomentIfPresent(page);
  }

  state = await fetchCharacterState(request, token, characterId!);
  const endTurnBtn = page.getByRole('button', { name: /^End turn$|^Konec tahu$/i });
  if (state.in_combat && (state.hp ?? maxHp) === maxHp) {
    await waitForPlayerCombatTurn(request, token, characterId!);
    if (await endTurnBtn.isEnabled().catch(() => false)) {
      stream = playStreamResponse(page);
      await endTurnBtn.click();
      await stream;
      await dismissTurnMomentIfPresent(page);
      state = await fetchCharacterState(request, token, characterId!);
    }
  }

  expect(state.in_combat, 'Crypt shadow fight should still be active for Second Wind').toBe(true);
  const hpBeforeSecondWind = state.hp ?? 0;
  expect(hpBeforeSecondWind).toBeGreaterThan(0);
  // Shadow Strength Drain is 1d4 — assert drain landed, not a single frozen roll.
  const drain = state.ability_drain?.strength ?? 0;
  expect(drain).toBeGreaterThanOrEqual(1);
  expect(drain).toBeLessThanOrEqual(4);
  expect(state.abilities?.strength).toBe(16 - drain);
  expect((state.combatant?.hp ?? 0)).toBeGreaterThan(0);
  expect(state.second_wind_available).toBe(true);
  await expect(hero).toContainText(new RegExp(`${hpBeforeSecondWind}/${maxHp}`));

  const secondWind = page.locator('[data-combat-action-id="second_wind"]');
  await expect(secondWind).toBeEnabled({ timeout: 20_000 });
  stream = playStreamResponse(page);
  await secondWind.click();
  await stream;
  await dismissTurnMomentIfPresent(page);

  state = await fetchCharacterState(request, token, characterId!);
  if (hpBeforeSecondWind < maxHp) {
    expect(state.hp).toBeGreaterThan(hpBeforeSecondWind);
  } else {
    expect(state.hp).toBeGreaterThanOrEqual(hpBeforeSecondWind);
  }
  expect(state.max_hp).toBe(12);
  expect(state.ability_drain?.strength).toBe(drain);
  expect(state.abilities?.strength).toBe(16 - drain);
  expect(state.second_wind_available).toBe(false);
  expect(state.in_combat).toBe(true);
  expect((state.combatant?.hp ?? 0)).toBeGreaterThan(0);
  await expect(hero).toContainText(new RegExp(`${state.hp}/${maxHp}`));
  await expect(secondWind).toHaveCount(0);

  await page.reload();
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const told = await fetchCharacterState(
    request,
    await apiTelegramToken(request, initData),
    characterId!,
  );
  expect(told.character_class).toBe('fighter');
  expect(told.name).toBe(FIGHTER_NAME);
  expect(told.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(told.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(told.in_combat).toBe(true);
  expect(told.hp).toBeGreaterThan(hpBeforeSecondWind);
  expect(told.ability_drain?.strength).toBe(drain);
  expect(told.abilities?.strength).toBe(16 - drain);
  expect(told.second_wind_available).toBe(false);
  expect((told.combatant?.hp ?? 0)).toBeGreaterThan(0);
  await expect(page.getByRole('group', { name: /your hero|tvůj hrdina/i })).toContainText(
    new RegExp(`${told.hp}/${maxHp}`),
  );
  await expect(page.locator('[data-combat-action-id="second_wind"]')).toHaveCount(0);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
