/**
 * One continuous Chapter One spine (same Mini App session).
 *
 * Proves, in order: Crypt visit with a visible discovery, captive decision
 * (bare leave asks first; free chip commits), Bell Warden fight, Caldus
 * ending that echoes the captive choice.
 *
 * API fixture setup (not the player proof): bell quest, vault unlock, vault
 * descent to level 3, heal, falling-stones hazard so captive chips exist.
 * Player actions through UI: crypt travel + sarcophagus inspect, bare "leave"
 * clarification, free-captive chip, Bell Warden combat deck, report to Caldus.
 *
 * Reuses Stage A/B/C helpers. Playwright ≠ Telegram WebView.
 * Screenshots: docs/pr-screenshots/chapter-one-spine/ (CI or E2E_WRITE_PR_SCREENSHOTS=1).
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  bossLoopSnapshot,
  completeBellQuestViaEngine,
  completeVaultDescentViaEngine,
  fetchCharacterState,
  leaveCombatIfNeeded,
  playLocationHeading,
  postGameAction,
  refreshAdventureUiAfterFixtureMutation,
  syncPlayScreen,
  travelToLocation,
  unlockVaultViaCaldusAfterBell,
} from './chapter-one-e2e-helpers.ts';
import {
  defeatBellWardenViaUiOnly,
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  resumeAdventureAfterReload,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(420_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'chapter-one-spine');
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;
/** Substrings unique to `bell_warden_defeat_echo_lines` (not captive prep / Caldus hints). */
const BELL_WARDEN_DEFEAT_JOURNAL_ECHO =
  /pit falls silent|quiet mercy in the Vault denied|before you broke it at last|before you struck it down|final blow silences the bells|never walked free — guilt|only your steel ended the Warden|Vault bells answered your Echo shard|spent insight edged the strike/i;

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

async function shot(page: Page, name: string) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  await page.screenshot({
    path: join(SHOT_DIR, `${name}.png`),
    fullPage: true,
  });
}

async function expandSceneContext(page: Page) {
  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible({ timeout: 15_000 });
  const details = scene.getByRole('button', { name: /^(Details|Podrobnosti|Hide details|Skrýt podrobnosti)$/i });
  if ((await details.count()) > 0 && (await details.first().getAttribute('aria-expanded')) !== 'true') {
    // Scene art can sit above the toggle on the phone viewport.
    await details.first().click({ force: true, timeout: 5_000 });
  }
}

async function clickInteraction(page: Page, interactionId: string) {
  await dismissTurnMomentIfPresent(page);
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
  await dismissTurnMomentIfPresent(page);
}

test('Chapter One spine: crypt, captive, Bell Warden, Caldus echo', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.chapterOneSpine + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);

  // --- Player: create the fighter in the Mini App wizard. ---
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Ch1 Spine');
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  let token = await apiTelegramToken(request, initData);

  // --- API fixture: reach a healed level-3 vault with the captive in play. ---
  await completeBellQuestViaEngine(request, token, characterId!);
  await unlockVaultViaCaldusAfterBell(request, token, characterId!);
  await travelToLocation(request, token, characterId!, 'The Sunken Corridor');
  await completeVaultDescentViaEngine(request, token, characterId!);
  await leaveCombatIfNeeded(request, token, characterId!, 40);
  await travelToLocation(request, token, characterId!, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId!, 'The Shrine of the Forgotten');
  await postGameAction(request, token, characterId!, 'long rest');
  await travelToLocation(request, token, characterId!, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId!, 'The Vault of Echoes');
  await leaveCombatIfNeeded(request, token, characterId!, 40);

  let state = await fetchCharacterState(request, token, characterId!);
  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await postGameAction(request, token, characterId!, 'look around the vault');
    state = await fetchCharacterState(request, token, characterId!);
  }
  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await leaveCombatIfNeeded(request, token, characterId!, 40);
    await postGameAction(request, token, characterId!, 'search The Vault of Echoes');
    state = await fetchCharacterState(request, token, characterId!);
  }
  await leaveCombatIfNeeded(request, token, characterId!, 40);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level, bossLoopSnapshot(state, 0, 'fixture')).toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.vault_falling_stones_triggered).toBeTruthy();
  expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
  expect(state.quest_flags?.crypt_sarcophagus_inspected).toBeFalsy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId!, {
    expectLocation: /Vault of Echoes|Krypt echa/i,
    expectChip: /Free the prisoner|Osvobo/i,
  });

  // --- Player: optional Crypt, with a visible discovery. ---
  await mapTravelHandlingCombat(page, request, token, characterId!, /Forgotten Crypt|Zapomenut/i);
  await syncPlayScreen(page);
  await expect(playLocationHeading(page, /Forgotten Crypt|Zapomenut/i)).toBeVisible({
    timeout: 20_000,
  });
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();
  await clickInteraction(page, 'crypt.inspect_sarcophagus');
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(
    /sarcophagus|echo shard|sarkofág|úlomek|ulomek/i,
    { timeout: 20_000 },
  );
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.crypt_sarcophagus_inspected).toBeTruthy();
  await expandSceneContext(page);
  await shot(page, 'crypt-inspected');

  // --- Player: back to the vault; bare leave must not abandon the captive. ---
  await mapTravelHandlingCombat(page, request, token, characterId!, /Vault of Echoes|Krypt echa/i);
  await syncPlayScreen(page);
  await expect(page.locator('[data-interaction-id="vault.free_prisoner"]')).toBeVisible({
    timeout: 20_000,
  });
  await submitAdventureAction(page, 'leave');
  const clarify = page.getByTestId('action-outcome-panel');
  await expect(clarify).toBeVisible({ timeout: 15_000 });
  await expect(clarify).toContainText(/chained captive|leave them|nechat vězně/i);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_captive_seen).toBeFalsy();
  await shot(page, 'captive-leave-clarification');
  // Dismiss sits under the scene illustration on this viewport; the free chip is the commit.

  // --- Player: visible free-captive chip commits the decision. ---
  await clickInteraction(page, 'vault.free_prisoner');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId!);
    return Boolean(snap.quest_flags?.mc_freed_prisoner);
  }, { timeout: 20_000 }).toBe(true);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
  await shot(page, 'captive-freed');

  // --- Player: Bell Warden fight on the combat deck. ---
  token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.chapter_one_complete, bossLoopSnapshot(state, 0, 'boss')).toBe(true);
  expect(state.quest_flags?.mc_freed_prisoner).toBeTruthy();
  await shot(page, 'warden-down');

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(BELL_WARDEN_DEFEAT_JOURNAL_ECHO, { timeout: 20_000 });

  // --- Player: tell Caldus; ending text must reflect the same-session captive choice. ---
  await mapTravelHandlingCombat(page, request, token, characterId!, /Shrine of the Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  await waitForAdventureComposerIdle(page);
  // Arrival can already resolve "Speak with Caldus" and drop the report chip.
  let reported = Boolean(
    (await fetchCharacterState(request, token, characterId!)).quest_flags?.caldus_warden_victory_reported,
  );
  if (!reported) {
    const reportChip = page.locator('[data-interaction-id="shrine.report_warden_victory"]');
    const speak = page.getByRole('button', {
      name: /Tell Caldus the Warden fell|Speak with Caldus|Řekni Caldusovi|Promluvit s Caldusem/i,
    });
    if ((await reportChip.count()) > 0) {
      await clickInteraction(page, 'shrine.report_warden_victory');
    } else if ((await speak.count()) > 0) {
      const stream = playStreamResponse(page);
      await speak.first().click();
      await stream;
      await waitForAdventureComposerIdle(page);
    } else {
      await submitAdventureAction(page, 'talk to Caldus about the Bell Warden');
    }
  }
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId!);
    return Boolean(snap.quest_flags?.caldus_warden_victory_reported);
  }, { timeout: 30_000 }).toBe(true);

  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|Warden's first strike|osvobo/i,
    { timeout: 20_000 },
  );
  await shot(page, 'caldus-captive-echo');

  await page.reload({ timeout: 20_000 });
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  await expect(journal).toContainText(
    /chained scribe|freeing the Vault|mercy that blunted|Warden's first strike|osvobo/i,
    { timeout: 20_000 },
  );
  const reloaded = await fetchCharacterState(request, token, characterId!);
  expect(reloaded.quest_flags?.chapter_one_complete).toBe(true);
  expect(reloaded.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(reloaded.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(reloaded.quest_flags?.crypt_sarcophagus_inspected).toBe(true);
});
