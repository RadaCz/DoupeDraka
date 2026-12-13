/**
 * Vault captive moral → Bell Warden's Pit consequence (real Mini App UI).
 * Free → Pit Scene Context shows scribe chalk trail (not answering chains).
 * Abandon → Pit shows answering chains / left-behind prisoner (not chalk).
 * Reload preserves flags + distinct Pit scene. Reuses mc_freed_prisoner /
 * mc_abandoned_prisoner only — no second memory store. No hybrid combat.
 * Screenshots: docs/pr-screenshots/vault-captive-pit/ when E2E_WRITE_PR_SCREENSHOTS=1.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  BELL_CHORUS_BEAT_MATCH,
  completeBellQuestViaEngine,
  fetchCharacterState,
  journalHasResolutionBeat,
  fetchCharacterEvents,
  leaveCombatIfNeeded,
  postGameAction,
  prepareBellWardenUiFight,
  settleFreshPlayerTurnAfterEngage,
  syncPlayScreen,
  travelToLocation,
  unlockVaultViaCaldusAfterBell,
  waitForJournalResolutionBeat,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  assertBellWardenPitBossSceneOnCombatUi,
  assertWardenDefeatEchoAfterBellChorusBeat,
  clickOverviewResumeOrEnter,
  expectAdventureJournalProse,
  resolveOpenCombatViaUi,
  resumeAdventureAfterReload,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  ACTION_TEXTBOX,
  SEND_ACTION_BTN,
  apiTelegramToken,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';

const ADVENTURE_JOURNAL = /Adventure journal|Deník dobrodružství/i;

test.describe.configure({ mode: 'serial' });
test.setTimeout(360_000);

/** Mini App reload re-auths and may prune older API keys — remint before request-fixture calls. */
async function reloadResumeRemint(
  page: Page,
  request: Parameters<typeof fetchCharacterState>[0],
  initData: string,
): Promise<string> {
  await page.reload();
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  return apiTelegramToken(request, initData);
}

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'vault-captive-pit');
const WIDTHS = [320, 375, 430] as const;

type SceneState = CharacterSnapshot & {
  scene_package?: {
    description_facts?: string[];
    objects?: Array<{ object_id?: string; label?: string }>;
    ui_suggestions?: Array<{ interaction_id?: string; label?: string }>;
  } | null;
};

async function shot(page: Page, name: string) {
  if (!mayWritePrScreenshots()) return;
  mkdirSync(SHOT_DIR, { recursive: true });
  for (const width of WIDTHS) {
    await page.setViewportSize({ width, height: 812 });
    await page.waitForTimeout(150);
    await page.screenshot({
      path: join(SHOT_DIR, `${name}-${width}px.png`),
      fullPage: true,
    });
  }
}

async function openPlayWithCharacter(page: Page, initData: string, characterId: string) {
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await page.evaluate(id => {
    localStorage.setItem('active_character_id', id);
    localStorage.setItem('app_locale', 'en');
  }, characterId);
  await page.reload();
  await clickOverviewResumeOrEnter(page);
  await waitForAdventureComposerReady(page);
  await syncPlayScreen(page);
}

async function expandSceneContext(page: Page) {
  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible({ timeout: 15_000 });
  const show = scene.getByRole('button', { name: /Show scene|Zobrazit scénu/i });
  if (await show.isVisible().catch(() => false)) {
    await show.click();
  }
}

const COMBAT_DECK = /combat actions|bojové akce/i;

async function clickInteraction(page: Page, interactionId: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  // Pit engage switches to combat — adventure composer is intentionally hidden.
  if (await page.getByRole('group', { name: COMBAT_DECK }).isVisible().catch(() => false)) {
    // The combat screen can mount before the stream clears its busy state and enables actions.
    await waitForGameScreenIdle(page);
    return;
  }
  await waitForAdventureComposerIdle(page);
}

async function sendComposer(page: Page, text: string) {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  await pending;
  await waitForAdventureComposerIdle(page);
}

async function createHero(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  name: string,
) {
  const response = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name,
      race: 'human',
      character_class: 'fighter',
      abilities: {
        strength: 15,
        dexterity: 12,
        constitution: 14,
        intelligence: 12,
        wisdom: 12,
        charisma: 10,
      },
    },
  });
  expect(response.ok()).toBeTruthy();
  const body = await response.json() as { id: string };
  return body.id;
}

/** Reach Vault with falling-stones hazard so captive chips surface (API prep; decision is UI). */
async function prepVaultCaptiveReady(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await completeBellQuestViaEngine(request, token, characterId);
  await unlockVaultViaCaldusAfterBell(request, token, characterId);
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Vault of Echoes');
  await leaveCombatIfNeeded(request, token, characterId, 50);

  let state = await fetchCharacterState(request, token, characterId);
  expect(/Vault of Echoes|Krypt echa/i.test(state.location ?? '')).toBeTruthy();

  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await postGameAction(request, token, characterId, 'look around the vault');
    state = await fetchCharacterState(request, token, characterId);
  }
  if (!state.quest_flags?.vault_falling_stones_triggered) {
    await leaveCombatIfNeeded(request, token, characterId, 40);
    await postGameAction(request, token, characterId, 'search The Vault of Echoes');
    state = await fetchCharacterState(request, token, characterId);
  }
  await leaveCombatIfNeeded(request, token, characterId, 40);
  state = await fetchCharacterState(request, token, characterId);
  expect(
    state.quest_flags?.vault_falling_stones_triggered,
    'Vault hazard must fire before captive mercy/abandon chips',
  ).toBeTruthy();
  expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
  return state;
}

async function travelToPitViaUi(page: Page, request: Parameters<typeof fetchCharacterState>[0], token: string, characterId: string) {
  await sendComposer(page, "travel to The Bell Warden's Pit");
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return /Bell Warden|Pit|Jáma/i.test(snap.location ?? '');
  }, { timeout: 60_000 }).toBe(true);
  let atPit = await fetchCharacterState(request, token, characterId);
  if (atPit.in_combat) {
    // Pit boss engage is chip-gated; clear incidental combat so Scene Context stays readable.
    await leaveCombatIfNeeded(request, token, characterId, 40);
    await syncPlayScreen(page);
    atPit = await fetchCharacterState(request, token, characterId);
  }
  expect(atPit.in_combat).toBeFalsy();
  expect(/Bell Warden|Pit|Jáma/i.test(atPit.location ?? '')).toBeTruthy();
}

function pitObjectIds(state: SceneState): string[] {
  return (state.scene_package?.objects || [])
    .map(obj => String(obj.object_id || ''))
    .filter(Boolean);
}

function pitFactsBlob(state: SceneState): string {
  return (state.scene_package?.description_facts || []).join(' ');
}

test('Free captive: Pit shows scribe chalk consequence + reload keeps it', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.vaultCaptivePitUi + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Captive Free Pit UI');

  await prepVaultCaptiveReady(request, token, characterId);
  await openPlayWithCharacter(page, initData, characterId);
  token = await apiTelegramToken(request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="vault.free_prisoner"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'vault-free-decision');
  await clickInteraction(page, 'vault.free_prisoner');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_freed_prisoner);
  }, { timeout: 30_000 }).toBe(true);

  await expandSceneContext(page);
  const vaultScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(vaultScene).toMatch(/chalk|scribe|freed|chain/i);
  await shot(page, 'vault-after-free');

  // Cross-location whole: freed scribe flees into the corridor — Mara + chalk chip appear.
  await postGameAction(request, token, characterId, 'travel to The Sunken Corridor');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return /Sunken Corridor|Potopen|Corridor|Chodb/i.test(snap.location ?? '');
  }, { timeout: 45_000 }).toBe(true);
  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);
  const corridorScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(corridorScene).toMatch(/scribe|chalk|Mara/i);
  await expect(page.locator('[data-interaction-id="corridor.follow_scribe_chalk"]')).toBeVisible({
    timeout: 20_000,
  });
  await submitAdventureAction(page, 'talk to Mara');
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(
    /scribe|chalk/i,
    { timeout: 45_000 },
  );
  await shot(page, 'corridor-after-free');
  await clickInteraction(page, 'corridor.follow_scribe_chalk');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return /Vault of Echoes|Krypt echa|Vault/i.test(snap.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  await travelToPitViaUi(page, request, token, characterId);
  await syncPlayScreen(page);
  await expandSceneContext(page);
  await shot(page, 'pit-after-free');

  const pitScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(pitScene).toMatch(/chalk|scribe/i);
  expect(pitScene).not.toMatch(/prisoner you left|left behind/i);

  const pitState = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(pitState.quest_flags?.mc_freed_prisoner).toBeTruthy();
  expect(pitFactsBlob(pitState)).toMatch(/chalk|scribe/i);
  const objects = pitObjectIds(pitState);
  expect(objects).toContain('pit_scribe_chalk_rim');
  expect(objects).not.toContain('pit_answering_chains');

  token = await reloadResumeRemint(page, request, initData);
  await syncPlayScreen(page);
  await expandSceneContext(page);

  const reloaded = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(reloaded.quest_flags?.mc_freed_prisoner).toBeTruthy();
  expect(/Bell Warden|Pit|Jáma/i.test(reloaded.location ?? '')).toBeTruthy();
  expect(pitFactsBlob(reloaded)).toMatch(/chalk|scribe/i);
  expect(pitObjectIds(reloaded)).toContain('pit_scribe_chalk_rim');
  expect(pitObjectIds(reloaded)).not.toContain('pit_answering_chains');

  const reloadScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(reloadScene).toMatch(/chalk|scribe/i);
  await shot(page, 'pit-free-after-reload');
});

test('Abandon captive: Pit shows answering-chain consequence + reload keeps it', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.vaultCaptivePitUi + 40 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Captive Abandon Pit UI');

  await prepVaultCaptiveReady(request, token, characterId);
  await openPlayWithCharacter(page, initData, characterId);
  token = await apiTelegramToken(request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="vault.abandon_prisoner"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'vault-abandon-decision');
  await clickInteraction(page, 'vault.abandon_prisoner');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_abandoned_prisoner);
  }, { timeout: 30_000 }).toBe(true);

  await expandSceneContext(page);
  const vaultScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(vaultScene).toMatch(/prisoner|chain|warden|flinch/i);
  await shot(page, 'vault-after-abandon');

  await travelToPitViaUi(page, request, token, characterId);
  await syncPlayScreen(page);
  await expandSceneContext(page);
  await shot(page, 'pit-after-abandon');

  const pitScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(pitScene).toMatch(/prisoner|chain|left|answer/i);
  expect(pitScene).not.toMatch(/chalk scrapes|freed vault scribe/i);

  const pitState = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(pitState.quest_flags?.mc_abandoned_prisoner).toBeTruthy();
  expect(pitFactsBlob(pitState)).toMatch(/prisoner|chain|left/i);
  expect(pitFactsBlob(pitState)).not.toMatch(/chalk scrapes mark a frantic/i);
  const objects = pitObjectIds(pitState);
  expect(objects).toContain('pit_answering_chains');
  expect(objects).not.toContain('pit_scribe_chalk_rim');

  token = await reloadResumeRemint(page, request, initData);
  await syncPlayScreen(page);
  await expandSceneContext(page);

  const reloaded = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(reloaded.quest_flags?.mc_abandoned_prisoner).toBeTruthy();
  expect(/Bell Warden|Pit|Jáma/i.test(reloaded.location ?? '')).toBeTruthy();
  expect(pitObjectIds(reloaded)).toContain('pit_answering_chains');
  expect(pitObjectIds(reloaded)).not.toContain('pit_scribe_chalk_rim');
  expect(pitFactsBlob(reloaded)).toMatch(/prisoner|chain|left/i);

  const reloadScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(reloadScene).toMatch(/prisoner|chain|left|answer/i);
  await shot(page, 'pit-abandon-after-reload');
});

test('Freed captive: Bell Warden combat keeps Pit scene through engine phases', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.vaultCaptivePitUi + 80 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Captive Boss Scene UI');

  await prepVaultCaptiveReady(request, token, characterId);
  await openPlayWithCharacter(page, initData, characterId);
  token = await apiTelegramToken(request, initData);
  await clickInteraction(page, 'vault.free_prisoner');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_freed_prisoner);
  }, { timeout: 30_000 }).toBe(true);

  await travelToPitViaUi(page, request, token, characterId);
  await prepareBellWardenUiFight(request, token, characterId);
  token = await reloadResumeRemint(page, request, initData);
  await syncPlayScreen(page);
  await expandSceneContext(page);
  await shot(page, 'pit-pre-engage-boss-scene');

  await clickInteraction(page, 'pit.attack_warden');
  await expect.poll(async () => {
    const probe = await fetchCharacterState(request, token, characterId);
    return Boolean(probe.in_combat);
  }, { timeout: 30_000 }).toBe(true);
  await syncPlayScreen(page);
  await settleFreshPlayerTurnAfterEngage(page, request, token, characterId);
  await assertBellWardenPitBossSceneOnCombatUi(page);
  await shot(page, 'pit-boss-phase-one-combat');

  const combatResult = await resolveOpenCombatViaUi(page, request, token, characterId, 56);
  token = combatResult.token;
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(final.quest_flags?.mc_freed_prisoner).toBeTruthy();

  await waitForJournalResolutionBeat(request, token, characterId, BELL_CHORUS_BEAT_MATCH, 120_000);
  await expectAdventureJournalProse(
    page,
    /Bell Chorus|Sbor zvonů|Wisdom save|moudrosti|WIS/i,
    30_000,
  );

  await assertWardenDefeatEchoAfterBellChorusBeat(page, request, token, characterId);
  await shot(page, 'pit-boss-victory');

  token = await reloadResumeRemint(page, request, initData);
  await syncPlayScreen(page);
  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(reloaded.quest_flags?.mc_freed_prisoner).toBeTruthy();
  const events = await fetchCharacterEvents(request, token, characterId, 200);
  expect(journalHasResolutionBeat(events, BELL_CHORUS_BEAT_MATCH)).toBe(true);
  await assertWardenDefeatEchoAfterBellChorusBeat(page, request, token, characterId);
});
