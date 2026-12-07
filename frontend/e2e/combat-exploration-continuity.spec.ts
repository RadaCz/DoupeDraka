/**
 * P1-4 Combat ↔ exploration continuity — Mini App path.
 * Cellar inspect → noisy force → explore encounter → UI resolve → Scene Context + chips → reload.
 * No __e2e combat seed, no API teleport of victory.
 */
import { expect, test } from '@playwright/test';
import {
  resolveOpenCombatViaUi,
  submitAdventureAction,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  fetchCharacterState,
  syncPlayScreen,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  CELLAR_HEADING,
} from './telegram.ts';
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

  // Real player path into combat: inspect → noisy force → next survey answers the noise.
  await clickInteraction(page, 'cellar.inspect_panel');
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  for (let attempt = 0; attempt < 6; attempt += 1) {
    const state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
    if (state.quest_flags?.cellar_panel_opened || state.quest_flags?.cellar_panel_noise_alert) {
      break;
    }
    if (state.in_combat) break;
    const forceChip = page.locator('[data-interaction-id="cellar.panel_force"]');
    if (await forceChip.isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await forceChip.click();
      await stream;
      await waitForAdventureComposerIdle(page);
    } else {
      await submitAdventureAction(page, 'force the stone panel');
    }
  }

  let state = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  if (!state.in_combat) {
    // Noise-forced encounter on the next survey (engine force_encounter path).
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
    'Expected combat via panel noise → explore (real engine path, no e2e combat seed).',
  ).toBeTruthy();

  await syncPlayScreen(page);
  const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  await expect(deck).toBeVisible({ timeout: 15_000 });

  const foeName = state.combatant?.name ?? '';
  const heroHp = state.hp;
  const foeHp = state.combatant?.hp;
  const foeMax = state.combatant?.max_hp;
  const turn = state.combat_turn;
  expect(foeName).toBeTruthy();
  expect(foeHp).toBeGreaterThan(0);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 20_000 }).catch(() => false)) {
    await continueBtn.click();
  }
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

  await page.reload();
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await syncPlayScreen(page);

  const reloaded = await fetchCharacterState(request, token, characterId!) as ContinuityState;
  expect(reloaded.in_combat).toBeFalsy();
  expect(reloaded.location).toBe(state.location);
  expect((reloaded.scene_package?.description_facts ?? []).join(' ')).toMatch(POST_COMBAT_SCENE);
  await expect(page.getByTestId('adventure-scene-context')).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole('group', { name: /combat actions|bojové akce/i })).toBeHidden();
});
