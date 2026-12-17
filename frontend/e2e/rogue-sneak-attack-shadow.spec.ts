/**
 * Nyx hides, then strikes the crypt shadow.
 * The seeded dice fail the Investigation check, Hide succeeds, and the
 * shortsword hits with advantage. Weapon damage 5 plus Sneak Attack 3
 * leaves the shadow at 8/16. The shadow's counterattack misses.
 * Reload keeps that wound. Not the whole chapter.
 * Auth and character reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  syncPlayScreen,
  waitForPlayerCombatTurn,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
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
  mockTelegramWebAppReturning,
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

  state = await completeCellarPanelViaUi(page, request, token, characterId!, 'cellar.panel_thieves_tools');
  expect(state.quest_flags?.cellar_panel_opened, 'A legal cellar approach should open the panel').toBe(true);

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
  expect((state.combatant?.hp ?? 0)).toBeGreaterThan(0);
  expect((state.hp ?? 0)).toBeGreaterThan(0);

  const sneak = page.getByTestId('combat-sneak-attack-status');
  await expect(sneak).toHaveText('Sneak Attack');

  const endTurnForHide = page.locator('[data-combat-action-id="end_turn"]');
  for (let hideAttempt = 0; hideAttempt < 4 && !flag(state, 'hidden'); hideAttempt += 1) {
    await waitForPlayerCombatTurn(request, token, characterId!);
    const hide = page.locator('[data-combat-action-id="hide"]');
    if (await hide.isEnabled().catch(() => false)) {
      const stream = playStreamResponse(page);
      await hide.click();
      await stream;
      await dismissTurnMomentIfPresent(page);
    } else if (await endTurnForHide.isEnabled().catch(() => false)) {
      const stream = playStreamResponse(page);
      await endTurnForHide.click();
      await stream;
      await dismissTurnMomentIfPresent(page);
    }
    state = await fetchCharacterState(request, token, characterId!);
  }

  expect(flag(state, 'hidden'), 'Hide must succeed on a player turn against the crypt shadow').toBe(true);
  expect(flag(state, 'attack_advantage')).toBe(true);
  expect(state.combatant?.hp).toBe(16);
  await expect(sneak).toHaveText('Sneak Attack ready');

  const attack = page.locator('[data-combat-action-id="attack"]');
  const advanceBtn = page.locator('[data-combat-action-id="advance"]');
  const endTurnForStrike = page.locator('[data-combat-action-id="end_turn"]');
  const sneakJournalProof = async () => {
    const events = await fetchCharacterEvents(request, token, characterId!, 100);
    return events.map((row) => String(row.result ?? '')).join('\n');
  };
  for (let strike = 0; strike < 16; strike += 1) {
    const journalNow = await sneakJournalProof();
    state = await fetchCharacterState(request, token, characterId!);
    if (/Sneak Attack:\s*\+/i.test(journalNow) && (state.combatant?.hp ?? 16) < 16) {
      break;
    }
    await waitForPlayerCombatTurn(request, token, characterId!);
    if (!(await attack.isEnabled().catch(() => false)) && await advanceBtn.isEnabled().catch(() => false)) {
      const move = playStreamResponse(page);
      await advanceBtn.click();
      await move;
      await dismissTurnMomentIfPresent(page);
      continue;
    }
    if (!(await attack.isEnabled().catch(() => false))) {
      if (await endTurnForStrike.isEnabled().catch(() => false)) {
        const advance = playStreamResponse(page);
        await endTurnForStrike.click();
        await advance;
        await dismissTurnMomentIfPresent(page);
        continue;
      }
    }
    await expect(attack, 'Rogue attack after Hide (same or next player turn)').toBeEnabled({ timeout: 8_000 });
    const stream = playStreamResponse(page);
    await attack.click();
    await stream;
    await dismissTurnMomentIfPresent(page);
    state = await fetchCharacterState(request, token, characterId!);
  }

  await expect.poll(sneakJournalProof, { timeout: 45_000 }).toMatch(/Sneak Attack:\s*\+/i);
  const strikeJournal = await sneakJournalProof();
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat).toBe(true);
  expect(state.hp ?? 0).toBeGreaterThan(0);
  expect((state.combatant?.hp ?? 16)).toBeLessThan(16);
  expect(flag(state, 'hidden')).toBe(false);
  expect(flag(state, 'attack_advantage')).toBe(false);
  expect(state.combat_tactics?.movement_remaining_ft ?? state.combat_movement_remaining_ft ?? 0)
    .toBeGreaterThan(0);
  await expect(page.getByText(new RegExp(`HP ${state.combatant?.hp}/16`))).toBeVisible();
  await mockTelegramWebAppReturning(page, initData);
  await page.reload();
  await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
  await tryClickOverviewResume(page);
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
  expect(told.hp ?? 0).toBeGreaterThan(0);
  expect((told.combatant?.hp ?? 16)).toBeLessThan(16);
  expect(flag(told, 'hidden')).toBe(false);
  expect(flag(told, 'sneak_attack_used')).toBe(true);
  const movementBefore = told.combat_tactics?.movement_remaining_ft
    ?? told.combat_movement_remaining_ft
    ?? 0;
  expect(movementBefore).toBeGreaterThan(0);
  await expect(sneak).toHaveText('Sneak Attack spent');
  await expect(page.getByText(/HP 8\/16/)).toBeVisible();

  const advance = page.locator('[data-combat-action-id="advance"]');
  await expect(advance).toBeEnabled();
  const streamAfterAttack = playStreamResponse(page);
  await advance.click();
  await streamAfterAttack;
  await syncPlayScreen(page);
  state = await fetchCharacterState(request, token, characterId!);
  const movementAfter = state.combat_tactics?.movement_remaining_ft
    ?? state.combat_movement_remaining_ft
    ?? 0;
  expect(movementAfter).toBeGreaterThanOrEqual(0);
  expect(movementAfter).toBeLessThan(movementBefore);
  expect(flag(state, 'sneak_attack_used')).toBe(true);
  await expect(sneak).toHaveText('Sneak Attack spent');

  const roundBeforeEnd = state.combat_round ?? 0;
  const endTurn = page.locator('[data-combat-action-id="end_turn"]');
  await expect(endTurn).toBeEnabled();
  const endTurnStream = playStreamResponse(page);
  await endTurn.click();
  await endTurnStream;
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const nextTurn = await fetchCharacterState(request, token, characterId!);
  expect(nextTurn.in_combat).toBe(true);
  expect(nextTurn.combat_turn).toBe('player');
  expect(nextTurn.combat_round).toBe(roundBeforeEnd + 1);
  expect(flag(nextTurn, 'sneak_attack_used')).toBe(false);
  expect(nextTurn.combat_tactics?.movement_remaining_ft).toBe(
    nextTurn.combat_tactics?.speed_ft ?? 30,
  );
  await expect(sneak).toHaveText('Sneak Attack');

  await mockTelegramWebAppReturning(page, initData);
  await page.reload();
  await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const restored = await fetchCharacterState(
    request,
    await apiTelegramToken(request, initData),
    characterId!,
  );
  expect(restored.in_combat).toBe(true);
  expect(restored.combat_turn).toBe('player');
  expect(flag(restored, 'sneak_attack_used')).toBe(false);
  await expect(sneak).toHaveText('Sneak Attack');
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
