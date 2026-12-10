/**
 * Human cleric replaces the default Healing Word with Inflict Wounds at creation.
 * A cellar fight then offers that spell, the cast names a hit or a miss, and
 * reload keeps the prepared list. Auth/state reads only. No API story fixtures.
 * Playwright ≠ Telegram WebView.
 */
import { expect, test, type APIRequestContext, type Page } from '@playwright/test';
import {
  advanceIntoMeleeIfNeeded,
  fetchCharacterState,
  postGameAction,
  resolvePendingReactionForE2E,
  syncPlayScreen,
  waitForPlayerCombatTurn,
} from './chapter-one-e2e-helpers.ts';
import {
  clickOverviewResume,
  dismissTurnMomentIfPresent,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  CELLAR_HEADING,
  ENTER_ADVENTURE_BTN,
  MEET_ADVENTURER_HEADING,
  STEP_BY_STEP_WIZARD_BTN,
  WIZARD_CONTINUE_BTN,
  apiTelegramToken,
  mockTelegramWebApp,
  openCharacterCreation,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const CLERIC_NAME = 'Nessa';

function slotCount(slots: Record<string, number> | undefined): number {
  return Number(slots?.['1'] ?? 0);
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

async function inflictWoundsButton(page: Page) {
  const hub = page.getByRole('button', { name: /^Cast spell\b|^Seslat\b/i });
  await expect(hub).toBeVisible({ timeout: 15_000 });
  if ((await hub.getAttribute('aria-expanded')) !== 'true') {
    await hub.click();
  }
  return page.getByRole('button', { name: /^Inflict Wounds\b/i });
}

function inflictWoundsCastable(
  state: Awaited<ReturnType<typeof fetchCharacterState>>,
): boolean {
  return (
    state.combat_tactics?.spells?.some(
      (row) => row.name === 'Inflict Wounds' && row.can_cast === true,
    ) ?? false
  );
}

function readyToCastInflictWounds(
  state: Awaited<ReturnType<typeof fetchCharacterState>>,
): boolean {
  if (!state.in_combat || state.combat_turn !== 'player') return false;
  if (state.combat_flags?.action_used) return false;
  return inflictWoundsCastable(state);
}

/** Touch range: close with movement; Sprint spends the action, so end turn and reopen on the next player turn. */
async function waitUntilInflictWoundsUiReady(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await expect.poll(async () => {
    await resolvePendingReactionForE2E(request, token, characterId);
    let state = await fetchCharacterState(request, token, characterId);
    if (readyToCastInflictWounds(state)) return true;
    if (!state.in_combat) return false;
    if (state.combat_turn !== 'player') {
      await postGameAction(request, token, characterId, 'end turn');
      return false;
    }
    await advanceIntoMeleeIfNeeded(request, token, characterId);
    state = await fetchCharacterState(request, token, characterId);
    if (readyToCastInflictWounds(state)) return true;
    const flags = state.combat_flags ?? {};
    if (!flags.action_used && !inflictWoundsCastable(state)) {
      await postGameAction(request, token, characterId, 'sprint');
      await postGameAction(request, token, characterId, 'end turn');
      return false;
    }
    if (flags.action_used) {
      await postGameAction(request, token, characterId, 'end turn');
    }
    return false;
  }, { timeout: 90_000, intervals: [250, 500, 1000] }).toBe(true);
  await waitForPlayerCombatTurn(request, token, characterId, 60_000);
}

test('Cleric creation keeps Inflict Wounds and combat casts it', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.clericInflictWounds);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await openCharacterCreation(page);
  await page.getByRole('button', { name: STEP_BY_STEP_WIZARD_BTN }).click();
  await page.getByRole('button', { name: /^Human\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Cleric\b|^Klerik\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Acolyte\b|^Akolita\b/i }).click();
  for (let index = 0; index < 4; index += 1) {
    await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  }

  const spellStep = page.getByRole('heading', { name: /Cantrips and level-1|Kouzla a magie/i });
  await expect(spellStep).toBeVisible({ timeout: 20_000 });
  const healingWord = page.getByRole('button', { name: /^Healing Word\b|^Léčivé slovo\b/i });
  const inflict = page.getByRole('button', { name: /^Inflict Wounds\b/i });
  await expect(healingWord).toHaveClass(/selected/);
  await healingWord.click();
  await inflict.click();
  await expect(healingWord).not.toHaveClass(/selected/);
  await expect(inflict).toHaveClass(/selected/);

  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByLabel(/character name|jméno postavy/i).fill(CLERIC_NAME);
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await expect(page.getByRole('heading', { name: MEET_ADVENTURER_HEADING })).toBeVisible();
  await page.getByRole('button', { name: ENTER_ADVENTURE_BTN }).click();
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('cleric');
  expect(state.name).toBe(CLERIC_NAME);
  expect(state.prepared_spells ?? []).toContain('Inflict Wounds');
  expect(state.prepared_spells ?? []).not.toContain('Healing Word');
  const slotsBefore = slotCount(state.spell_slots);

  for (let attempt = 0; attempt < 12 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Inflict Wounds can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  await waitUntilInflictWoundsUiReady(request, token, characterId!);
  await syncPlayScreen(page);
  const spellButton = await inflictWoundsButton(page);
  await expect(spellButton).toBeEnabled({ timeout: 15_000 });
  await expect(page.getByRole('button', { name: /^Healing Word\b|^Léčivé slovo\b/i })).toHaveCount(0);
  await clickStream(page, spellButton);
  await syncPlayScreen(page);
  await expect(page.getByText(/Inflict Wounds: roll \d+ vs AC \d+/i)).toBeVisible({ timeout: 15_000 });

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.prepared_spells ?? []).toContain('Inflict Wounds');
  expect(cast.prepared_spells ?? []).not.toContain('Healing Word');
  expect(slotCount(cast.spell_slots)).toBe(slotsBefore - 1);

  await page.reload();
  // Still in cellar combat → Overview CTA is Return to the fight.
  await clickOverviewResume(page);
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(CLERIC_NAME);
  expect(kept.character_class).toBe('cleric');
  expect(kept.prepared_spells ?? []).toContain('Inflict Wounds');
  expect(kept.prepared_spells ?? []).not.toContain('Healing Word');
  expect(slotCount(kept.spell_slots)).toBe(slotsBefore - 1);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
