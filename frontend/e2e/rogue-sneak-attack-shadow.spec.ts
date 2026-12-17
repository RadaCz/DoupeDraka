/**
 * Nyx hides, then strikes the crypt shadow.
 * The seeded dice fail the Investigation check, Hide succeeds, and the
 * shortsword hits with advantage so Sneak Attack applies. Reload keeps
 * that wound. Not the whole chapter.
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
  let token = await apiTelegramToken(request, initData);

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

  const attack = page.locator('[data-combat-action-id="attack"]');
  const hideBtn = page.locator('[data-combat-action-id="hide"]');
  const endTurn = page.locator('[data-combat-action-id="end_turn"]');
  const distanceFt = () =>
    state.combat_tactics?.distance_ft
    ?? state.combat_distance_ft
    ?? 0;

  const journalText = async () => {
    const events = await fetchCharacterEvents(request, token, characterId!, 80);
    return events.map((row) => String(row.result ?? '')).join('\n');
  };

  let sneakLanded = false;
  for (let step = 0; step < 12 && !sneakLanded; step += 1) {
    await waitForPlayerCombatTurn(request, token, characterId!);
    state = await fetchCharacterState(request, token, characterId!);
    if (!state.in_combat) break;

    let hasAdvantage = flag(state, 'hidden') || flag(state, 'attack_advantage');
    if (!hasAdvantage) {
      if (await hideBtn.isEnabled().catch(() => false)) {
        const stream = playStreamResponse(page);
        await hideBtn.click();
        await stream;
        await dismissTurnMomentIfPresent(page);
        state = await fetchCharacterState(request, token, characterId!);
        hasAdvantage = flag(state, 'hidden') || flag(state, 'attack_advantage');
        if (hasAdvantage) {
          expect(flag(state, 'attack_advantage')).toBe(true);
          await expect(sneak).toHaveText('Sneak Attack ready');
          // Hide is bonus — fall through to Attack on the same turn.
        } else {
          // Stealth miss: bonus spent — end the turn and Hide again next round.
          continue;
        }
      } else if (await endTurn.isEnabled().catch(() => false)) {
        const stream = playStreamResponse(page);
        await endTurn.click();
        await stream;
        await dismissTurnMomentIfPresent(page);
        continue;
      } else {
        throw new Error('Rogue needs Hide for Sneak Attack but Hide and End turn are unavailable.');
      }
    }
    if (!hasAdvantage) continue;

    // Never Advance at melee (0 ft) — owner diagnosis: wasted movement / wrong decision.
    if (!(await attack.isEnabled().catch(() => false))) {
      if (await endTurn.isEnabled().catch(() => false)) {
        const stream = playStreamResponse(page);
        await endTurn.click();
        await stream;
        await dismissTurnMomentIfPresent(page);
        continue;
      }
      throw new Error(`Attack disabled with advantage at ${distanceFt()} ft; cannot Advance for Sneak.`);
    }

    const foeHpBefore = state.combatant?.hp ?? 16;
    const stream = playStreamResponse(page);
    await attack.click();
    await stream;
    await dismissTurnMomentIfPresent(page);
    state = await fetchCharacterState(request, token, characterId!);
    const journal = await journalText();
    // Engine copy: "Sneak Attack +3 (1d6). …" — no colon after Attack.
    if (/Sneak Attack\s*\+/i.test(journal)) {
      sneakLanded = true;
      break;
    }
    if ((state.combatant?.hp ?? 16) < foeHpBefore) {
      throw new Error(
        'Advantage strike wounded the shadow without Sneak Attack journal text — check engine copy vs assert.',
      );
    }
    // Advantage attack missed — Hidden is spent; next loop iteration must Hide again.
    expect(flag(state, 'hidden'), 'Missed Hide strike must drop Hidden before the next attempt').toBe(false);
  }

  const strikeJournal = await journalText();
  expect(strikeJournal, 'Sneak Attack must land on a hit after Hide').toMatch(/Sneak Attack\s*\+/i);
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
  token = await apiTelegramToken(request, initData, { forceRefresh: true });
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const told = await fetchCharacterState(request, token, characterId!);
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
  const woundedHp = told.combatant?.hp ?? 0;
  expect(woundedHp).toBeGreaterThan(0);
  expect(woundedHp).toBeLessThan(16);
  await expect(page.getByText(new RegExp(`HP ${woundedHp}/16`))).toBeVisible();

  const advance = page.locator('[data-combat-action-id="advance"]');
  await expect(advance).toBeEnabled();
  const streamAfterAttack = playStreamResponse(page);
  await advance.click();
  await streamAfterAttack;
  await dismissTurnMomentIfPresent(page);
  const afterAdvance = await fetchCharacterState(request, token, characterId!);
  const movementAfter = afterAdvance.combat_tactics?.movement_remaining_ft
    ?? afterAdvance.combat_movement_remaining_ft
    ?? 0;
  expect(movementAfter).toBeLessThan(movementBefore);

  await waitForPlayerCombatTurn(request, token, characterId!);
  if (await endTurn.isEnabled().catch(() => false)) {
    const streamEnd = playStreamResponse(page);
    await endTurn.click();
    await streamEnd;
    await dismissTurnMomentIfPresent(page);
  }
  await waitForPlayerCombatTurn(request, token, characterId!);
  await expect(sneak).toHaveText('Sneak Attack');

  await mockTelegramWebAppReturning(page, initData);
  await page.reload();
  token = await apiTelegramToken(request, initData, { forceRefresh: true });
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const restored = await fetchCharacterState(request, token, characterId!);
  expect(restored.in_combat).toBe(true);
  expect((restored.combatant?.hp ?? 16)).toBeLessThan(16);
  expect(flag(restored, 'sneak_attack_used')).toBe(false);
});
