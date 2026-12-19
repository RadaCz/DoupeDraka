/**
 * P1-4 Combat ↔ exploration continuity — Mini App path.
 * Cellar inspect → noisy force → explore encounter → UI resolve → Scene Context + chips → reload.
 * No __e2e combat seed, no API teleport of victory.
 */
import { expect, test } from '@playwright/test';
import {
  resolveOpenCombatViaUi,
  submitAdventureAction,
  completeCellarPanelViaUi,
  tryClickOverviewResume
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  fetchCharacterEvents,
  fetchCharacterState,
  syncPlayScreen,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  mockTelegramWebAppReturning,
  playStreamResponse,
  reloadAndSyncTelegramToken,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  CELLAR_HEADING,
} from './telegram.ts';
import { assertContinueMapQuestsNav } from './lib/navigation.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(240_000);

type ContinuityState = CharacterSnapshot & {
  exploration_cooldown?: number;
  scene_package?: {
    description_facts?: string[];
    risks?: Array<{ risk_id?: string; summary?: string }>;
    ui_suggestions?: Array<{ interaction_id?: string }>;
  } | null;
};

const POST_COMBAT_SCENE = /fight just ended|broke away from the fight|souboj právě skončil|unikl[oa]? z boje|surveying again so soon|prohledávat znovu tak brzy/i;
const POST_COMBAT_THREAT = /Surveying again so soon will not check|Prohledávat znovu tak brzy neověří/i;

async function clickInteraction(page: Parameters<typeof syncPlayScreen>[0], interactionId: string) {
  const chip = page.locator(`[data-interaction-id="${interactionId}"]`);
  await expect(chip).toBeVisible({ timeout: 15_000 });
  const stream = playStreamResponse(page);
  await chip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

async function assertCombatDecisionContextFitsMobile(page: Parameters<typeof syncPlayScreen>[0]) {
  const context = page.getByTestId('combat-decision-context');
  await expect(context).toBeVisible({ timeout: 15_000 });
  await expect(context).toContainText(/Target:|Cíl:/i);
  await expect(context).toContainText(/Distance:|Vzdálenost:/i);
  await expect(context).toContainText(/Movement left:|Zbývá pohybu:/i);
  await expect(context.getByTestId('combat-action-economy')).toContainText(/Main action|Hlavní akce/i);

  for (const width of [320, 375, 430]) {
    await page.setViewportSize({ width, height: 844 });
    await expect(context).toBeVisible();
    const box = await context.boundingBox();
    expect(box, `Pinned combat context should render at ${width}px`).not.toBeNull();
    expect(box!.x).toBeGreaterThanOrEqual(0);
    expect(box!.x + box!.width).toBeLessThanOrEqual(width + 1);
    const documentWidth = await page.evaluate(() => ({
      client: document.documentElement.clientWidth,
      scroll: document.documentElement.scrollWidth,
    }));
    expect(documentWidth.scroll, `No horizontal overflow at ${width}px`).toBeLessThanOrEqual(
      documentWidth.client + 2,
    );
  }
  await page.setViewportSize({ width: 390, height: 844 });
}

test('explore → combat → exit → scene context + chips survive reload', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.combatExplorationContinuity + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Combat Continuity');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.getByTestId('play-world-location').filter({ hasText: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  // Real player path into combat: inspect → one force attempt. A miss cannot reroll;
  // resolve with an unused approach, then survey for a genuine encounter.
  await clickInteraction(page, 'cellar.inspect_panel');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  const forceChip = page.locator('.suggested-actions-row button[data-interaction-id="cellar.panel_force"]');
  await expect(forceChip).toBeVisible({ timeout: 15_000 });
  const forceStream = playStreamResponse(page);
  await forceChip.click();
  await forceStream;
  let state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  if (state.quest_flags?.cellar_panel_noise_alert) {
    expect(state.quest_flags?.cellar_panel_opened).toBe(true);
    expect(state.quest_flags?.cellar_panel_force_spent).toBeFalsy();
  } else {
    expect(state.quest_flags?.cellar_panel_force_spent).toBe(true);
    await completeCellarPanelViaUi(page, request, token, characterId!, 'cellar.panel_dex');
    state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  }

  if (!state.in_combat) {
    // On a successful force this consumes the disclosed noise risk; otherwise surveys
    // still use the real encounter roll after the force attempt was spent.
    for (let attempt = 0; attempt < 8 && !state.in_combat; attempt += 1) {
      const look = page.locator('.suggested-actions-row button, [data-interaction-id="explore.survey"]').filter({
        hasText: /Look around|Rozhléd|Survey|Prozkoum|explore/i,
      });
      if (await look.first().isVisible().catch(() => false)) {
        const streamDone = playStreamResponse(page);
        await look.first().click();
        await streamDone;
      } else {
        await submitAdventureAction(page, 'look around');
      }
      state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
      // Combat UI hides the adventure composer — do not wait for Send Action here.
      if (state.in_combat) {
        await syncPlayScreen(page);
        break;
      }
      await waitForAdventureComposerIdle(page);
    }
  }

  expect(
    state.in_combat,
    'Expected combat via disclosed panel noise or the real exploration roll (no e2e combat seed).',
  ).toBeTruthy();

  await syncPlayScreen(page);
  const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  await expect(deck).toBeVisible({ timeout: 15_000 });
  await assertCombatDecisionContextFitsMobile(page);

  const foeName = state.combatant?.name ?? '';
  const heroHp = state.hp;
  const foeHp = state.combatant?.hp;
  const foeMax = state.combatant?.max_hp;
  const turn = state.combat_turn;
  expect(foeName).toBeTruthy();
  expect(foeHp).toBeGreaterThan(0);

  await page.reload();
  await tryClickOverviewResume(page);
  await syncPlayScreen(page);
  await expect(deck).toBeVisible({ timeout: 15_000 });
  await expect(page.getByTestId('combat-enemy-hp')).toContainText(`${foeHp}/${foeMax}`);
  const mid = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  expect(mid.in_combat, 'Reload during the fight must keep combat open').toBe(true);
  expect(mid.hp).toBe(heroHp);
  expect(mid.combatant?.name).toBe(foeName);
  expect(mid.combatant?.hp).toBe(foeHp);
  expect(mid.combat_turn).toBe(turn);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

  const result = await resolveOpenCombatViaUi(page, request, token, characterId!);
  expect(result.completedChapter).toBeFalsy();

  state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  expect(state.in_combat, 'Combat must end through the UI deck').toBeFalsy();
  expect(state.location).toBeTruthy();
  expect(
    state.exploration_cooldown ?? 0,
    'Post-combat exploration cooldown must remain so ScenePackage can echo the fight',
  ).toBeGreaterThan(0);

  const facts = (state.scene_package?.description_facts ?? []).join(' ');
  expect(facts, 'ScenePackage must recall the fight just ended').toMatch(POST_COMBAT_SCENE);
  const riskSummaries = (state.scene_package?.risks ?? []).map(r => r.summary ?? '').join(' ');
  expect(riskSummaries).toMatch(/Surveying again so soon will not check/i);
  const chipIds = (state.scene_package?.ui_suggestions ?? []).map(row => row.interaction_id);
  expect(chipIds).toContain('explore.survey');
  if ((state.hp ?? 0) < (state.max_hp ?? 0)) {
    expect(chipIds.some(id => id === 'rest.short' || id === 'rest.long')).toBeTruthy();
  }

  await syncPlayScreen(page);
  await expect(deck).toBeHidden({ timeout: 15_000 });
  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible({ timeout: 15_000 });
  const showScene = scene.getByRole('button', { name: /Show scene|Zobrazit scénu/i });
  if (await showScene.isVisible().catch(() => false)) {
    await showScene.click();
  }
  await expect(scene).toContainText(POST_COMBAT_SCENE, { timeout: 10_000 });
  await expect(scene).toContainText(POST_COMBAT_THREAT);

  const exploreChip = page.locator(
    '[data-interaction-id="explore.survey"], .suggested-actions-row button',
  ).filter({ hasText: /Look around|Rozhléd|Survey|Prozkoum|explore/i });
  await expect(exploreChip.first()).toBeVisible({ timeout: 10_000 });

  await mockTelegramWebAppReturning(page, initData);
  const syncedToken = await reloadAndSyncTelegramToken(page, initData);
  await syncPlayScreen(page);

  const reloaded = await fetchCharacterState(request, syncedToken, characterId!) as ContinuityState;
  expect(reloaded.in_combat).toBeFalsy();
  expect(reloaded.location).toBe(state.location);
  expect((reloaded.scene_package?.description_facts ?? []).join(' ')).toMatch(POST_COMBAT_SCENE);
  await expect(page.getByTestId('adventure-scene-context')).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole('group', { name: /combat actions|bojové akce/i })).toBeHidden();
  await assertContinueMapQuestsNav(page);
});

test('new hero: first d6 survey enters combat in the same scene with a clear handoff', async ({
  page,
  request,
}) => {
  // E2E_RNG_SEED=27 + this Telegram identity and hero name make the first survey roll 1.
  const telegramId = E2E_TELEGRAM_ID.firstSurveyCombatHandoff;
  const heroName = 'D6 Handoff';
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, heroName);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  const adventure = page.locator('.adventure-screen');
  await expect(adventure).toBeVisible();
  await expect(page.getByTestId('play-world-location')).toContainText(CELLAR_HEADING);

  const survey = page.getByTestId('explore-dice-chip');
  await expect(survey).toBeVisible();
  await expect(survey).toBeEnabled();
  const stream = playStreamResponse(page);
  await survey.click();
  await stream;

  await expect(page.getByTestId('combat-fantasy-screen')).toBeVisible({ timeout: 20_000 });
  await expect(adventure).toHaveCount(0);
  await expect(page.getByTestId('play-world-location')).toContainText(CELLAR_HEADING);
  const encounterScene = page.getByTestId('play-scene-illustration');
  await expect(encounterScene).toHaveAttribute('data-has-photo', 'true');
  const encounterPlate = page.getByTestId('play-scene-photo');
  await expect(encounterPlate).toHaveAttribute('src', '/locations/whispering-cellar.webp');
  await expect
    .poll(
      () => encounterPlate.evaluate((image: HTMLImageElement) => image.complete && image.naturalWidth > 0),
      { timeout: 10_000 },
    )
    .toBe(true);
  await expect(page.getByRole('group', { name: /combat actions|bojové akce/i })).toBeVisible();
  await assertCombatDecisionContextFitsMobile(page);
  await expect(page.getByTestId('combat-first-fight-guide')).toContainText(/d6 landed on 1/i);

  const state = await fetchCharacterState(request, token, characterId!);
  expect(state.in_combat, 'The encounter must be resolved and saved by the game engine').toBe(true);
  expect(state.location).toMatch(/Whispering Cellar/i);
  expect(state.combatant?.hp).toBeGreaterThan(0);
  const events = await fetchCharacterEvents(request, token, characterId!, 10);
  expect(events.some(event => (
    /Exploration roll: 1 on a six-sided die/i.test(event.result)
      && /An enemy appears:/i.test(event.result)
  )), 'The d6 result and encounter must persist in the journal').toBe(true);
});
