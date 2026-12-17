/**
 * One human fighter beat on the existing Chapter One path.
 * He opens the cellar, walks corridor → river → crypt, and studies the relic.
 * The seeded dice fail that Investigation check, so the shadow rises.
 *
 * Root cause of prior CI red: a second End turn after a miss invited a lethal
 * 2d6+2 Strength Drain (12 HP → cellar recovery) before Second Wind. Here the
 * fighter Disengages, steps back, and Ends turn once — one shadow swing only.
 * E2E_RNG_SEED + Bram’s Telegram id must yield a non-lethal Strength Drain on
 * that swing (or an enemy-first wound already on the board). No second invite.
 *
 * On that wounded player turn he uses Second Wind (bonus), then reload keeps
 * the healed total, drained Strength, and spent feature. He does not attack.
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
  reloadAndSyncTelegramToken,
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
  let token = await apiTelegramToken(request, initData);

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
  // Travel combat must not have spent Second Wind before the crypt beat.
  expect(state.second_wind_available).toBe(true);
  expect(state.hp).toBe(state.max_hp);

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

  const endTurnBtn = page.locator('[data-combat-action-id="end_turn"]');
  let stream: ReturnType<typeof playStreamResponse>;

  // Exactly one invite when the shadow has not already wounded us on initiative.
  await waitForPlayerCombatTurn(request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  if (state.in_combat && (state.hp ?? maxHp) >= maxHp) {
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

    await expect(endTurnBtn).toBeEnabled({ timeout: 20_000 });
    stream = playStreamResponse(page);
    await endTurnBtn.click();
    await stream;
    await dismissTurnMomentIfPresent(page);
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.in_combat,
    `Crypt shadow fight must stay active after one invite (lethal 2d6+2 ends combat via cellar recovery). `
      + `hp=${state.hp}/${state.max_hp} loc=${state.location} drain=${state.ability_drain?.strength ?? 0}`,
  ).toBe(true);

  await waitForPlayerCombatTurn(request, token, characterId!);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat, 'Still in crypt shadow combat on the Second Wind turn').toBe(true);
  const hpBeforeSecondWind = state.hp ?? 0;
  expect(hpBeforeSecondWind).toBeGreaterThan(0);
  expect(hpBeforeSecondWind).toBeLessThan(maxHp);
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
  expect(state.hp).toBeGreaterThan(hpBeforeSecondWind);
  expect(state.max_hp).toBe(12);
  expect(state.ability_drain?.strength).toBe(drain);
  expect(state.abilities?.strength).toBe(16 - drain);
  expect(state.second_wind_available).toBe(false);
  expect(state.in_combat).toBe(true);
  expect((state.combatant?.hp ?? 0)).toBeGreaterThan(0);
  await expect(hero).toContainText(new RegExp(`${state.hp}/${maxHp}`));
  await expect(secondWind).toHaveCount(0);

  token = await reloadAndSyncTelegramToken(page, initData);
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const told = await fetchCharacterState(request, token, characterId!);
  expect(told.character_class).toBe('fighter');
  expect(told.name).toBe(FIGHTER_NAME);
  expect(told.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(told.in_combat).toBe(true);
  expect(told.hp).toBe(state.hp);
  expect(told.max_hp).toBe(12);
  expect(told.ability_drain?.strength).toBe(drain);
  expect(told.abilities?.strength).toBe(16 - drain);
  expect(told.second_wind_available).toBe(false);
  expect((told.combatant?.hp ?? 0)).toBeGreaterThan(0);
  await expect(hero).toContainText(new RegExp(`${told.hp}/${maxHp}`));
  await expect(page.locator('[data-combat-action-id="second_wind"]')).toHaveCount(0);
});
