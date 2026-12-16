/**
 * Alpha 1.0 — Stage B (real Mini App UI, not preview HTML / API teleports).
 * Wizard → Mara (corridor) → Caldus + altar respect → Market Nib bell + pilgrim favor
 * → return bell → vault_unlocked → reload persistence. Screenshots 320/375/430.
 * Playwright ≠ Telegram WebView.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page, type Response } from '@playwright/test';
import {
  expandAdventureSceneContext,
  fetchCharacterEvents,
  fetchCharacterState,
  syncPlayScreen,
  waitForQuestFlag,
} from './chapter-one-e2e-helpers.ts';
import {
  mapTravelHandlingCombat,
  resumeAdventureAfterReload,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(360_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'alpha-chapter-ui');
const WIDTHS = [320, 375, 430] as const;
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

async function shot(page: Page, name: string) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 812 });
    await page.waitForTimeout(160);
    await page.screenshot({
      path: join(SHOT_DIR, `${name}-${width}px.png`),
      fullPage: true,
    });
  }
}

async function sendComposer(page: Page, text: string): Promise<Response> {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  const response = await pending;
  await waitForAdventureComposerIdle(page);
  return response;
}

async function expandSceneContext(page: Page) {
  await expandAdventureSceneContext(page);
}

async function clickInteraction(page: Page, interactionId: string) {
  const chip = page.locator('button[data-interaction-id="' + interactionId + '"]');
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

function inventoryHasBell(state: { inventory?: unknown[] }): boolean {
  return (state.inventory ?? []).some(item => {
    if (typeof item === 'string') return /shrine bell|chrámový zvon|chramovy zvon/i.test(item);
    if (item && typeof item === 'object' && 'name' in item) {
      return /shrine bell|chrámový zvon|chramovy zvon/i.test(String((item as { name?: unknown }).name ?? ''));
    }
    return false;
  });
}

test('Alpha stage B: Market NPCs + altar moral → vault unlock (real state)', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.alphaChapterUiStageB + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Alpha Stage Market');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 30_000 });
  await waitForAdventureComposerReady(page);

  // Stage A continuity beat: free-text cellar inspect before leaving.
  await sendComposer(page, 'Prohlédnu si škrábance kolem desky.');
  let state = await fetchCharacterState(request, token, characterId!);
  expect(
    state.quest_flags?.cellar_panel_marked || state.quest_flags?.disc_clue_whispering_cellar,
  ).toBeTruthy();

  // Corridor → Mara warning (CS free-text) — NPC continuity into later river/vault prep.
  await mapTravelHandlingCombat(page, request, token, characterId!, /Sunken Corridor|Potopen/i);
  await syncPlayScreen(page);
  await clickInteraction(page, 'corridor.inspect_brass_token');
  await waitForQuestFlag(request, token, characterId!, 'disc_clue_sunken_corridor');
  await expandSceneContext(page);
  await expect(page.getByTestId('adventure-scene-context')).toContainText(/Mara/i, { timeout: 10_000 });
  await sendComposer(page, 'Zeptám se Mary na nebezpečí ve vodě');
  await waitForQuestFlag(request, token, characterId!, 'mara_warned');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mara_warned || state.quest_flags?.heard_waterway_danger).toBeTruthy();

  // Shrine → Caldus accept (EN free-text) + altar respect moral decision.
  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  await submitAdventureAction(page, 'talk to Caldus');
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_accepted');
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(/Caldus|zvon|bell|Goblin Market|quest|úkol/i, { timeout: 45_000 });

  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="shrine.altar_respect"]')).toBeVisible({
    timeout: 20_000,
  });
  await clickInteraction(page, 'shrine.altar_respect');
  await waitForQuestFlag(request, token, characterId!, 'mc_respected_altar');
  await shot(page, 'alpha-shrine-after-respect');

  // Goblin Market → Scene Context guides Nib bell ask; CS free-text acquires bell;
  // pilgrim favor pays off the altar moral choice.
  await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
  await syncPlayScreen(page);
  await expandSceneContext(page);
  const marketScene = page.getByTestId('adventure-scene-context');
  await expect(marketScene).toBeVisible();
  const marketText = await marketScene.innerText();
  expect(marketText).toMatch(/Nib|bell|zvon|brass|mosaz|pilgrim|charity|favor|oltář|altar/i);
  await expect(page.locator('button[data-interaction-id="market.ask_nib_bell"]')).toBeVisible({
    timeout: 20_000,
  });
  await expect(page.locator('button[data-interaction-id="market.claim_pilgrim_favor"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'alpha-market-nib-and-favor');

  await sendComposer(page, 'Zeptám se Niba na ukradený zvon.');
  state = await fetchCharacterState(request, token, characterId!);
  const firstApproachFailed = Boolean(state.quest_flags?.nib_bell_persuasion_failed);
  expect(state.quest_flags?.bell_acquired || firstApproachFailed).toBe(true);
  const checkEvent = (await fetchCharacterEvents(request, token, characterId!, 20))
    .slice().reverse().find(row => /Persuasion check:/i.test(row.result));
  expect(checkEvent?.result).toMatch(/Persuasion check:.*vs DC 12 — (success|failure)/i);
  if (firstApproachFailed) {
    expect(state.quest_flags?.bell_acquired).toBeFalsy();
    await expandSceneContext(page);
    await clickInteraction(page, 'market.press_brass_moon_token');
    await waitForQuestFlag(request, token, characterId!, 'corridor_brass_moon_pressed_on_nib');
    await sendComposer(page, 'Znovu požádám Niba o chrámový zvon.');
    await expect.poll(async () => {
      const current = await fetchCharacterState(request, token, characterId!);
      return Boolean(current.quest_flags?.bell_acquired);
    }, { timeout: 30_000 }).toBe(true);
    state = await fetchCharacterState(request, token, characterId!);
  }
  expect(inventoryHasBell(state), 'Shrine bell should be in inventory after asking Nib').toBe(true);

  const beforeFavorGold = state.gold ?? 0;
  await clickInteraction(page, 'market.claim_pilgrim_favor');
  await waitForQuestFlag(request, token, characterId!, 'mc_altar_favor_claimed');
  state = await fetchCharacterState(request, token, characterId!);
  expect((state.gold ?? 0) - beforeFavorGold).toBeGreaterThanOrEqual(8);
  await expandSceneContext(page);
  await shot(page, 'alpha-market-after-favor');

  // Return bell → unlock Vault (Bell Warden prep gate).
  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  await clickInteraction(page, 'shrine.return_bell');
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_complete');
  state = await fetchCharacterState(request, token, characterId!);
  expect(inventoryHasBell(state), 'Bell must leave inventory after return').toBe(false);

  await clickInteraction(page, 'shrine.talk_caldus_vault');
  await waitForQuestFlag(request, token, characterId!, 'vault_unlocked');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);
  await expandSceneContext(page);
  const shrineText = await page.getByTestId('adventure-scene-context').innerText();
  expect(shrineText).toMatch(/Vault|Komnat|Warden|Strážce|Corridor|chodb/i);
  await shot(page, 'alpha-shrine-vault-unlocked');

  // Reload honesty — decisions + vault prep survive.
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  const reloaded = await fetchCharacterState(request, token, characterId!);
  expect(reloaded.quest_flags?.mara_warned || reloaded.quest_flags?.heard_waterway_danger).toBeTruthy();
  expect(reloaded.quest_flags?.bell_quest_accepted).toBe(true);
  expect(reloaded.quest_flags?.bell_quest_complete).toBe(true);
  expect(reloaded.quest_flags?.vault_unlocked).toBe(true);
  expect(reloaded.quest_flags?.mc_respected_altar).toBe(true);
  expect(reloaded.quest_flags?.mc_altar_favor_claimed).toBe(true);
  expect(inventoryHasBell(reloaded)).toBe(false);
  const activeAfterReload = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(activeAfterReload).toBe(characterId);

  await expandSceneContext(page);
  await expect(page.getByTestId('adventure-scene-context')).toBeVisible();
  await shot(page, 'alpha-vault-prep-after-reload');
});
