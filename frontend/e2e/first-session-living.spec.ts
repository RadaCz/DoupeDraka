import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  syncCombatOrAdventurePlay,
} from './chapter-one-e2e-helpers.ts';
import { submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  playStreamResponse,
  signedTelegramInitData,
  mockTelegramWebApp,
  completeWizardFighter,
  waitForAdventureComposerReady,
  waitForAdventureComposerIdle,
  CELLAR_HEADING,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(240_000);

async function clickChip(page: import('@playwright/test').Page, pattern: RegExp) {
  const chip = page.locator('.suggested-actions-row button').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.first().click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

async function clickInteraction(page: import('@playwright/test').Page, interactionId: string) {
  const chip = page.locator('button[data-interaction-id="' + interactionId + '"]').first();
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

async function travelTo(page: import('@playwright/test').Page, pattern: RegExp) {
  await clickChip(page, pattern);
}

test('living first session: cellar → Mara → Caldus → Nib → consequence on return', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = 766_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeWizardFighter(page, 'Living Session');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  await travelTo(page, /Sunken Corridor|Potopen/i);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);

  await clickInteraction(page, 'corridor.inspect_brass_token');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.disc_clue_sunken_corridor);
  }, { timeout: 30_000 }).toBe(true);

  await clickChip(page, /Talk to Mara|Promluvit s Marou|Mara/i);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.mara_warned);
  }, { timeout: 30_000 }).toBe(true);

  // Mara's warning opens the river route; the wet footprints are the distinct
  // discoverable route toward the shrine. Inspecting them makes that choice
  // available through the same ScenePackage the player sees.
  await submitAdventureAction(page, 'I inspect the wet footprints.');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.disc_track_sunken_corridor);
  }, { timeout: 30_000 }).toBe(true);
  await submitAdventureAction(page, 'I follow the wet tracks to the shrine.');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Shrine of the Forgotten|Svatyně zapomenutých/i);

  await clickChip(page, /Talk to Caldus|shrine bell|zvon|Caldus/i);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.bell_quest_accepted);
  }, { timeout: 30_000 }).toBe(true);

  await travelTo(page, /Goblin Market|Goblin/i);
  await clickInteraction(page, 'market.press_brass_moon_token');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.corridor_brass_moon_pressed_on_nib);
  }, { timeout: 30_000 }).toBe(true);
  await clickInteraction(page, 'market.ask_nib_bell');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.bell_acquired || state.quest_flags?.bell_found);
  }, { timeout: 45_000 }).toBe(true);

  await travelTo(page, /Shrine|Forgotten|Svatyn/i);
  await clickChip(page, /Return the shrine bell|vrátit|bell to Caldus/i);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.bell_quest_complete);
  }, { timeout: 45_000 }).toBe(true);

  await postGameAction(request, token, characterId!, 'talk to Caldus');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId!);
    return Boolean(snap.quest_flags?.bell_quest_complete);
  }, { timeout: 30_000 }).toBe(true);

  const afterTalk = await fetchCharacterState(request, token, characterId!);
  expect(afterTalk.quest_flags?.bell_quest_complete).toBeTruthy();
  const events = await fetchCharacterEvents(request, token, characterId!, 80);
  expect(events.length).toBeGreaterThan(0);
  expect(afterTalk.quest_flags?.mara_warned).toBeTruthy();
  expect(afterTalk.quest_flags?.bell_quest_accepted).toBeTruthy();
});
