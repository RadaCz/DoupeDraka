/**
 * One human cleric beat on the existing Chapter One path.
 * She opens the cellar, walks corridor → river → crypt, and studies the relic.
 * The seeded dice fail that Investigation check, so the shadow rises.
 * Sacred Flame is radiant; the shadow is vulnerable. Reload keeps the fight.
 * Not a claim that every crypt visit spawns a shadow, and not the whole chapter.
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
  completeWizardCleric,
  mockTelegramWebApp,
  playStreamResponse,
  reloadAndSyncTelegramToken,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });

const CLERIC_NAME = 'Cinder';

function knowsSacredFlame(state: CharacterSnapshot): boolean {
  const spells = [...(state.known_spells ?? []), ...(state.prepared_spells ?? [])];
  return spells.some(name => name.toLowerCase() === 'sacred flame');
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

test('Cleric: Sacred Flame exploits the crypt shadow, reload', async ({ page, request }) => {
  test.setTimeout(150_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.clericSacredFlameShadow);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardCleric(page, CLERIC_NAME);
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('cleric');
  expect(state.name).toBe(CLERIC_NAME);
  expect(knowsSacredFlame(state)).toBe(true);
  expect(/Whispering Cellar|Šeptající/i.test(state.location ?? '')).toBeTruthy();

  await submitAdventureAction(page, 'inspect the scratches around the stone panel');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.cellar_panel_marked).toBe(true);
  expect(state.in_combat).toBeFalsy();

  state = await completeCellarPanelViaUi(page, request, token, characterId!, 'cellar.panel_guidance');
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

  await waitForPlayerCombatTurn(request, token, characterId!);
  const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  const castSpell = deck.locator('[data-combat-action-id="abilities"]');
  if ((await castSpell.getAttribute('aria-expanded')) !== 'true') {
    await castSpell.click();
  }
  const sacred = deck.locator('[data-combat-action-id="spell-Sacred Flame"]');
  await expect(sacred).toBeEnabled({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await sacred.click();
  await stream;
  await dismissTurnMomentIfPresent(page);

  const turnOutcome = page.locator('article').filter({
    has: page.getByRole('heading', { name: /Turn outcome/i }),
  });
  await expect.poll(async () => {
    const outcomeText = (await turnOutcome.textContent().catch(() => '')) ?? '';
    const snap = await fetchCharacterState(request, token, characterId!);
    const vulnerableHit = (snap.combatant?.hp ?? 16) < 16;
    return vulnerableHit || /Sacred Flame: save (success|fail)/i.test(outcomeText);
  }, { timeout: 25_000, message: 'Sacred Flame resolution must land in journal or shadow HP' }).toBe(true);

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.hp ?? 0).toBeGreaterThan(0);
  expect(state.in_combat).toBe(true);
  const events = await fetchCharacterEvents(request, token, characterId!, 80);
  const journalText = [
    (await turnOutcome.textContent().catch(() => '')) ?? '',
    ...events.map((row) => String(row.result ?? '')),
  ].join('\n');
  const vulnerableHit = (state.combatant?.hp ?? 16) < 16;
  const saveSucceeded = /Sacred Flame: save success/i.test(journalText);
  expect(
    vulnerableHit || saveSucceeded,
    'Sacred Flame must either exploit vulnerability or show a successful save',
  ).toBe(true);
  if (vulnerableHit && (state.combatant?.hp ?? 0) === 8) {
    await expect(page.getByText(/Sacred Flame: save fail, vulnerable \(4 → 8\)/i)).toBeVisible({
      timeout: 20_000,
    });
  }

  const synced = await reloadAndSyncTelegramToken(page, initData);
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  const told = await fetchCharacterState(
    request,
    synced,
    characterId!,
  );
  expect(told.character_class).toBe('cleric');
  expect(told.name).toBe(CLERIC_NAME);
  expect(told.quest_flags?.crypt_echo_shadow_spawned).toBe(true);
  expect(told.quest_flags?.crypt_relic_claimed).toBeFalsy();
  expect(told.in_combat).toBe(true);
  if (vulnerableHit) {
    expect(told.combatant?.hp).toBe(8);
  }
  expect((told.hp ?? 0)).toBeGreaterThan(0);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
