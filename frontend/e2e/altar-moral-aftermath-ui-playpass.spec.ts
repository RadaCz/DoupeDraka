/**
 * Shrine altar moral branches — Mini App UI playpass.
 * Respect → Market pilgrim charity gold.
 * Take → Market coin-wash clears potion heat.
 * Screenshots: docs/pr-screenshots/altar-moral-aftermath/ (CI or E2E_WRITE_PR_SCREENSHOTS=1).
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  syncPlayScreen,
  travelToLocation,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  clickOverviewResumeOrEnter,
  resumeAdventureAfterReload,
  submitAdventureAction
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const ADVENTURE_JOURNAL = /Adventure journal|Deník dobrodružství/i;

/**
 * Mini App reload re-auths Telegram and may prune older API keys (max 5/user).
 * Remint before any further request-fixture API calls.
 */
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

test.describe.configure({ mode: 'serial' });
test.setTimeout(360_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'altar-moral-aftermath');
const WIDTHS = [320, 375, 430] as const;

type SceneState = CharacterSnapshot & {
  scene_package?: {
    description_facts?: string[];
    ui_suggestions?: Array<{ interaction_id?: string; label?: string }>;
    risks?: Array<{ risk_id?: string }>;
  } | null;
};

function mayWritePrScreenshots(): boolean {
  return process.env.CI === 'true' || process.env.E2E_WRITE_PR_SCREENSHOTS === '1';
}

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

async function clickInteraction(page: Page, interactionId: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await expect(chip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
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

async function prepShrineEngaged(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await postGameAction(request, token, characterId, 'talk to Caldus about the shrine bell');
  const state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.bell_quest_accepted).toBeTruthy();
  expect(/Shrine|Chrám/i.test(state.location ?? '')).toBeTruthy();
  return state;
}

test('Respect branch: shrine → Market pilgrim charity via UI', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.altarMoralAftermathUi + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Altar Respect UI');

  await prepShrineEngaged(request, token, characterId);
  await openPlayWithCharacter(page, initData, characterId);
  // openPlayWithCharacter reloads once — remint before API polls.
  token = await apiTelegramToken(request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="shrine.altar_respect"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'shrine-respect-decision');
  await clickInteraction(page, 'shrine.altar_respect');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_respected_altar);
  }, { timeout: 30_000 }).toBe(true);

  // Altar respect must change shrine options: labeled Market travel replaces generic exit.
  await expect(page.locator('[data-interaction-id="shrine.collect_pilgrim_favor"]')).toBeVisible({
    timeout: 20_000,
  });
  await expect(page.locator('[data-interaction-id="travel.to_goblin_market"]')).toHaveCount(0);

  await postGameAction(request, token, characterId, 'travel to The Goblin Market');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return /Goblin Market|Gobliní/i.test(state.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="market.claim_pilgrim_favor"]')).toBeVisible({
    timeout: 20_000,
  });
  const sceneText = await page.getByTestId('adventure-scene-context').innerText();
  expect(sceneText).toMatch(/pilgrim|charity|altar|favor|offering/i);
  await shot(page, 'market-after-respect');

  const before = await fetchCharacterState(request, token, characterId);
  const beforeGold = before.gold ?? 0;
  await clickInteraction(page, 'market.claim_pilgrim_favor');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_altar_favor_claimed);
  }, { timeout: 30_000 }).toBe(true);
  const after = await fetchCharacterState(request, token, characterId);
  expect((after.gold ?? 0) - beforeGold).toBeGreaterThanOrEqual(8);

  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="market.claim_pilgrim_favor"]')).toHaveCount(0);
  await shot(page, 'market-favor-reload');

  // Cross-location whole: Market charity must change Caldus talk at the shrine.
  await postGameAction(request, token, characterId, 'travel to The Shrine of the Forgotten');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return /Shrine|Chrám|Forgotten|Svatyn/i.test(state.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);
  const shrineFacts = await page.getByTestId('adventure-scene-context').innerText();
  expect(shrineFacts).toMatch(/Nib|charity|pilgrim|favor|milodar/i);

  await submitAdventureAction(page, 'talk to Caldus');
  await expect.poll(async () => {
    const events = await fetchCharacterEvents(request, token, characterId, 40);
    return events.some((row) => /talk to caldus|caldus/i.test(`${row.action ?? ''}`.toLowerCase()));
  }, { timeout: 45_000 }).toBe(true);
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(/Nib/i, { timeout: 45_000 });
  await expect(journal).toContainText(/charity|pilgrim|paid|milodar/i, { timeout: 45_000 });
  await shot(page, 'shrine-caldus-after-favor');

  token = await reloadResumeRemint(page, request, initData);
  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.mc_altar_favor_claimed).toBe(true);
  expect(reloaded.quest_flags?.mc_respected_altar).toBe(true);
  await submitAdventureAction(page, 'talk to Caldus');
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(
    /Nib/i,
    { timeout: 45_000 },
  );
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(
    /charity|pilgrim|paid|milodar/i,
    { timeout: 45_000 },
  );
  await shot(page, 'shrine-caldus-favor-reload');
});

test('Take branch: shrine → Market wash clears coin heat via UI', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.altarMoralAftermathUi + 40 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Altar Take UI');

  await prepShrineEngaged(request, token, characterId);
  await openPlayWithCharacter(page, initData, characterId);
  token = await apiTelegramToken(request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="shrine.altar_take"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'shrine-take-decision');
  await clickInteraction(page, 'shrine.altar_take');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_took_altar_gold);
  }, { timeout: 30_000 }).toBe(true);

  // Altar theft must change shrine options: labeled wash-route travel replaces generic exit.
  await expect(page.locator('[data-interaction-id="shrine.wash_pilgrim_heat"]')).toBeVisible({
    timeout: 20_000,
  });
  await expect(page.locator('[data-interaction-id="travel.to_goblin_market"]')).toHaveCount(0);

  await postGameAction(request, token, characterId, 'travel to The Goblin Market');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return /Goblin Market|Gobliní/i.test(state.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="market.wash_pilgrim_coins"]')).toBeVisible({
    timeout: 20_000,
  });
  const sceneText = await page.getByTestId('adventure-scene-context').innerText();
  expect(sceneText).toMatch(/pilgrim|wash|coin|heat|altar/i);
  await shot(page, 'market-after-take');

  await clickInteraction(page, 'market.wash_pilgrim_coins');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId) as SceneState;
    return Boolean(state.quest_flags?.mc_altar_coins_washed);
  }, { timeout: 30_000 }).toBe(true);

  token = await reloadResumeRemint(page, request, initData);
  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="market.wash_pilgrim_coins"]')).toHaveCount(0);
  const reloaded = await fetchCharacterState(request, token, characterId) as SceneState;
  const riskIds = (reloaded.scene_package?.risks || []).map(r => r.risk_id);
  expect(riskIds).not.toContain('market_pilgrim_coin_heat');
  await shot(page, 'market-wash-reload');
});
