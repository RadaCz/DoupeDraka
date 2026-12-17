/**
 * Elf wizard replaces the default Burning Hands with Sleep at creation.
 * The cellar fight then offers that spell, the cast names the slumber, and
 * reload keeps the spellbook. Auth/state reads only. No API story fixtures.
 * Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen, waitForPlayerCombatTurn } from './chapter-one-e2e-helpers.ts';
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
  reloadAndSyncTelegramToken,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const WIZARD_NAME = 'Maren';

function slotCount(slots: Record<string, number> | undefined): number {
  return Number(slots?.['1'] ?? 0);
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Wizard creation keeps Sleep and combat casts it', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.wizardSleep);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await openCharacterCreation(page);
  await page.getByRole('button', { name: STEP_BY_STEP_WIZARD_BTN }).click();
  await page.getByRole('button', { name: /^Elf\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Wizard\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Sage\b/i }).click();
  for (let index = 0; index < 4; index += 1) {
    await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  }

  const spellStep = page.getByRole('heading', { name: /Cantrips and level-1|Kouzla a magie/i });
  await expect(spellStep).toBeVisible({ timeout: 20_000 });
  const burningHands = page.getByRole('button', { name: /^Burning Hands\b|^Hořící ruce\b/i });
  const shield = page.getByRole('button', { name: /^Shield\b|^Štít\b/i });
  const sleep = page.getByRole('button', { name: /^Sleep\b/i });
  const thunderwave = page.getByRole('button', { name: /^Thunderwave\b|^Thunder Wave\b|^Hromová\b/i });
  await expect(burningHands).toHaveClass(/selected/);
  await expect(shield).toHaveClass(/selected/);
  // L1 prepared cap is INT mod + level (often 3). Drop Shield so Sleep is prepared,
  // and refill the spellbook slot with Thunderwave so creation still sends 4 known.
  await burningHands.click();
  await sleep.click();
  await shield.click();
  await thunderwave.click();
  await expect(burningHands).not.toHaveClass(/selected/);
  await expect(shield).not.toHaveClass(/selected/);
  await expect(sleep).toHaveClass(/selected/);
  await expect(thunderwave).toHaveClass(/selected/);

  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByLabel(/character name|jméno postavy/i).fill(WIZARD_NAME);
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await expect(page.getByRole('heading', { name: MEET_ADVENTURER_HEADING })).toBeVisible();
  await page.getByRole('button', { name: ENTER_ADVENTURE_BTN }).click();
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('wizard');
  expect(state.name).toBe(WIZARD_NAME);
  expect(state.known_spells ?? []).toContain('Sleep');
  expect(state.known_spells ?? []).not.toContain('Burning Hands');
  expect(state.known_spells ?? []).not.toContain('Shield');
  expect(
    state.prepared_spells ?? [],
    'Sleep must be prepared — combat deck only lists prepared wizard spells',
  ).toContain('Sleep');
  const slotsBefore = slotCount(state.spell_slots);

  for (let attempt = 0; attempt < 12 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Sleep can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);
  await waitForPlayerCombatTurn(request, token, characterId!);

  const hub = page.locator('[data-combat-action-id="abilities"]');
  await expect(hub).toBeVisible({ timeout: 15_000 });
  if ((await hub.getAttribute('aria-expanded')) !== 'true') {
    await hub.click();
  }
  const sleepButton = page.locator('[data-combat-action-id="spell-Sleep"]');
  await expect(sleepButton).toBeEnabled({ timeout: 15_000 });
  await expect(page.locator('[data-combat-action-id="spell-Burning Hands"]')).toHaveCount(0);
  await clickStream(page, sleepButton);
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Sleep: .+ falls asleep \(\d+ HP pool\)|Sleep: \d+ HP pool is not enough|usíná \(zásoba \d+ HP\)|zásoba \d+ HP nestačí/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.known_spells ?? []).toContain('Sleep');
  expect(cast.known_spells ?? []).not.toContain('Burning Hands');
  expect(slotCount(cast.spell_slots)).toBe(slotsBefore - 1);

  const synced = await reloadAndSyncTelegramToken(page, initData);
  await clickOverviewResume(page);
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, synced, characterId!);
  expect(kept.name).toBe(WIZARD_NAME);
  expect(kept.character_class).toBe('wizard');
  expect(kept.known_spells ?? []).toContain('Sleep');
  expect(kept.known_spells ?? []).not.toContain('Burning Hands');
  expect(slotCount(kept.spell_slots)).toBe(slotsBefore - 1);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
