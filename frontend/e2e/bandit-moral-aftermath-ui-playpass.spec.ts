/**
 * Bandit Camp moral branches — real Mini App UI playpass.
 * Help → Market fence cache → press slip (green-hand lore).
 * Refuse → search scrap → Market IOU hush gold.
 * Setup may place the hero at camp with a potion; the decision + aftermath are UI-only.
 * Screenshots: docs/pr-screenshots/bandit-moral-aftermath/ when E2E_WRITE_PR_SCREENSHOTS=1.
 */
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  POTION_HEALING_BEAT_MATCH,
  postGameAction,
  seedBanditLedgerEvidence,
  syncPlayScreen,
  travelChapterOneRouteToGoblinMarket,
  travelToLocation,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  ACTION_TEXTBOX,
  SEND_ACTION_BTN,
  apiTelegramToken,
  mockTelegramWebApp,
  playStreamResponse,
  reloadAndSyncTelegramToken,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';
import { mayWritePrScreenshots } from './lib/pr-screenshots.ts';
import {
  clickOverviewResume,
  clickOverviewResumeOrEnter
} from './chapter-one-complete-ui-helpers.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(360_000);

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SHOT_DIR = join(REPO_ROOT, 'docs', 'pr-screenshots', 'bandit-moral-aftermath');
const WIDTHS = [320, 375, 430] as const;

type SceneState = CharacterSnapshot & {
  scene_package?: {
    description_facts?: string[];
    ui_suggestions?: Array<{ interaction_id?: string; label?: string }>;
    campaign_recall?: Array<{ fact_id?: string }>;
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

async function openPlayWithCharacter(
  page: Page,
  initData: string,
  characterId: string,
): Promise<string> {
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await page.evaluate(id => {
    localStorage.setItem('active_character_id', id);
    localStorage.setItem('app_locale', 'en');
  }, characterId);
  const token = await reloadAndSyncTelegramToken(page, initData);
  await clickOverviewResumeOrEnter(page);
  await waitForAdventureComposerReady(page);
  await syncPlayScreen(page);
  return token;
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

async function sendComposer(page: Page, text: string) {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  await pending;
  await waitForAdventureComposerIdle(page);
}

async function prepCampWithPotion(
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await seedBanditLedgerEvidence(request, token, characterId);
  await travelChapterOneRouteToGoblinMarket(request, token, characterId);
  await postGameAction(request, token, characterId, 'negotiate a 5 gp healing potion discount with Nib');
  await postGameAction(request, token, characterId, 'buy healing potion');
  let state = await fetchCharacterState(request, token, characterId);
  expect(
    (state.inventory || []).some(item => /potion/i.test(item)),
    'Need a healing potion before the wounded-bandit decision',
  ).toBeTruthy();
  await travelToLocation(request, token, characterId, 'The Bandit Camp');
  state = await fetchCharacterState(request, token, characterId);
  expect(/Bandit Camp|Tábor banditů/i.test(state.location ?? '')).toBeTruthy();
  // Ensure moral chips surface (bounty/evidence eligibility).
  if (!state.quest_flags?.bandit_bounty_read && !state.quest_flags?.bandit_shrine_evidence) {
    await postGameAction(request, token, characterId, 'inspect the bounty notice');
  }
  return fetchCharacterState(request, token, characterId) as Promise<SceneState>;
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

test('Help branch: camp decision → Market fence tip → green-hand lore via UI', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.banditMoralAftermathUi + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Mercy Aftermath UI');

  await prepCampWithPotion(request, token, characterId);
  token = await openPlayWithCharacter(page, initData, characterId);
  await expandSceneContext(page);

  await expect(page.locator('[data-interaction-id="bandit.help_wounded"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'camp-help-decision');

  await clickInteraction(page, 'bandit.help_wounded');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_helped_bandit);
  }, { timeout: 30_000 }).toBe(true);
  const mercyEvents = await fetchCharacterEvents(request, token, characterId, 30);
  const mercyBeats = flattenResolutionBeats(mercyEvents);
  if (mercyBeats.some((beat) => beat.kind === 'healing')) {
    expect(journalHasResolutionBeat(mercyEvents, POTION_HEALING_BEAT_MATCH)).toBe(true);
  }

  await sendComposer(page, 'travel to The Goblin Market');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return /Goblin Market|Gobliní/i.test(state.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="market.search_runner_cache"]')).toBeVisible({
    timeout: 20_000,
  });
  const sceneText = await page.getByTestId('adventure-scene-context').innerText();
  expect(sceneText).toMatch(/fence|runner|mercy|Nib|tip/i);
  await shot(page, 'market-after-help');

  await clickInteraction(page, 'market.search_runner_cache');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_bandit_runner_cache_found);
  }, { timeout: 30_000 }).toBe(true);

  await clickInteraction(page, 'market.press_runner_slip');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId) as SceneState;
    return Boolean(state.quest_flags?.mc_bandit_slip_pressed && state.quest_flags?.green_hand_lore);
  }, { timeout: 30_000 }).toBe(true);

  token = await reloadAndSyncTelegramToken(page, initData);
  await clickOverviewResumeOrEnter(page);
  await waitForAdventureComposerReady(page);
  await expandSceneContext(page);
  const reloaded = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(reloaded.quest_flags?.mc_helped_bandit).toBeTruthy();
  expect(reloaded.quest_flags?.green_hand_lore).toBeTruthy();
  expect(reloaded.quest_flags?.mc_bandit_slip_pressed).toBeTruthy();
  const reloadFacts = (reloaded.scene_package?.description_facts || []).join(' ');
  expect(reloadFacts).toMatch(/mercy|green hand|packing|Nib/i);
});

test('give potion reaches the wounded bandit, and reload keeps the mercy', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.banditMoralAftermathUi + 80 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Potion Phrase UI');

  await prepCampWithPotion(request, token, characterId);
  token = await openPlayWithCharacter(page, initData, characterId);
  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="bandit.help_wounded"]')).toBeVisible({
    timeout: 20_000,
  });

  await sendComposer(page, 'give potion');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.mc_helped_bandit);
  }, { timeout: 20_000 }).toBe(true);
  await expect(page.getByRole('log')).toContainText(/hand over a healing potion|won't forget this/i, {
    timeout: 15_000,
  });
  const helped = await fetchCharacterState(request, token, characterId);
  expect(helped.quest_flags?.mc_helped_bandit).toBeTruthy();
  expect((helped.inventory || []).some(item => /potion/i.test(item))).toBeFalsy();

  token = await reloadAndSyncTelegramToken(page, initData);
  await clickOverviewResume(page);
  await waitForAdventureComposerReady(page);
  const kept = await fetchCharacterState(request, token, characterId);
  expect(kept.quest_flags?.mc_helped_bandit).toBeTruthy();
  expect((kept.inventory || []).some(item => /potion/i.test(item))).toBeFalsy();
});

test('Refuse branch: camp scrap → Market IOU hush via UI', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.banditMoralAftermathUi + 40 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  let token = await apiTelegramToken(request, initData);
  const characterId = await createHero(request, token, 'Refuse Aftermath UI');

  // Refuse does not need a potion — still place at camp with moral eligibility.
  await seedBanditLedgerEvidence(request, token, characterId);
  await travelChapterOneRouteToGoblinMarket(request, token, characterId);
  await travelToLocation(request, token, characterId, 'The Bandit Camp');
  let state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.bandit_bounty_read && !state.quest_flags?.bandit_shrine_evidence) {
    await postGameAction(request, token, characterId, 'inspect the bounty notice');
  }

  token = await openPlayWithCharacter(page, initData, characterId);
  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="bandit.refuse_wounded"]')).toBeVisible({
    timeout: 20_000,
  });
  await shot(page, 'camp-refuse-decision');

  await clickInteraction(page, 'bandit.refuse_wounded');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_refused_bandit && snap.quest_flags?.bandit_camp_alerted);
  }, { timeout: 30_000 }).toBe(true);

  await expandSceneContext(page);
  await expect(page.locator('[data-interaction-id="bandit.search_refuse_scrap"]')).toBeVisible({
    timeout: 20_000,
  });
  await clickInteraction(page, 'bandit.search_refuse_scrap');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_bandit_refuse_scrap_taken);
  }, { timeout: 30_000 }).toBe(true);

  await sendComposer(page, 'travel to The Goblin Market');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return /Goblin Market|Gobliní/i.test(snap.location ?? '');
  }, { timeout: 45_000 }).toBe(true);

  const goldBefore = (await fetchCharacterState(request, token, characterId)).gold ?? 0;
  await expandSceneContext(page);
  const heatScene = await fetchCharacterState(request, token, characterId) as SceneState;
  const recallIds = new Set(
    (heatScene.scene_package?.campaign_recall || []).map(row => row.fact_id),
  );
  expect(recallIds.has('moral:bandit_camp:refused_wounded_bandit')).toBe(true);
  await postGameAction(request, token, characterId, 'talk to Nib');
  const nibHeat = await fetchCharacterState(request, token, characterId);
  expect(nibHeat.quest_flags?.mc_refused_bandit).toBeTruthy();
  await expect(page.locator('[data-interaction-id="market.press_refuse_iou"]')).toBeVisible({
    timeout: 20_000,
  });
  const refuseScene = await page.getByTestId('adventure-scene-context').innerText();
  expect(refuseScene).toMatch(/IOU|refus|Nib|blood|hard|scrap/i);
  await shot(page, 'market-after-refuse');

  await clickInteraction(page, 'market.press_refuse_iou');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_bandit_refuse_iou_collected);
  }, { timeout: 30_000 }).toBe(true);
  const after = await fetchCharacterState(request, token, characterId) as SceneState;
  expect((after.gold ?? 0) - goldBefore).toBeGreaterThanOrEqual(3);
  const afterRecall = new Set(
    (after.scene_package?.campaign_recall || []).map(row => row.fact_id),
  );
  expect(afterRecall.has('bargain:nib:refuse_iou_hush')).toBe(true);

  token = await reloadAndSyncTelegramToken(page, initData);
  await clickOverviewResumeOrEnter(page);
  await waitForAdventureComposerReady(page);
  const reloaded = await fetchCharacterState(request, token, characterId) as SceneState;
  expect(reloaded.quest_flags?.mc_refused_bandit).toBeTruthy();
  expect(reloaded.quest_flags?.mc_bandit_refuse_iou_collected).toBeTruthy();
  expect(
    (reloaded.scene_package?.description_facts || []).join(' '),
  ).toMatch(/hush|IOU|refus|Nib/i);
});
