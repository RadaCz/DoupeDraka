import { expect, test } from '@playwright/test';
import { apiTelegramToken, fetchCharacterState } from './chapter-one-e2e-helpers.ts';
import { assertContinueMapQuestsNav, clickOverviewResume } from './lib/navigation.ts';
import {
  CELLAR_HEADING,
  HOME_HEADING,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
  waitForAdventureComposerIdle,
} from './telegram.ts';
import { expectPlayCurrentObjectiveVisible } from './mobile-helpers.ts';

/**
 * Sprint 38 — real first-session UI path for a new player.
 * No vault/boss API grind. Proves chips + overview + Caldus + Shrine ScenePackage survey/inspect.
 */
test.describe.configure({ mode: 'serial' });
test.setTimeout(110_000);

test('first session: create → overview → travel chip → Caldus → explore', async ({ page, request }, testInfo) => {
  const telegramId = 764_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeWizardFighter(page, 'First Session');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  // World-stage location title (single) + situation card — not banner badge / parchment place.
  const worldLocation = page.getByTestId('play-world-location');
  await expect(worldLocation).toBeVisible({ timeout: 20_000 });
  await expect(worldLocation).toHaveText(CELLAR_HEADING);
  await expect(page.locator('.play-location-badge')).toHaveCount(0);
  await expect(page.getByTestId('journal-opening-beat')).toHaveCount(0);
  await expect(page.getByText(/Your moves will be written here|Tvoje tahy se tady zapíšou/i)).toHaveCount(0);
  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible();
  await expect(scene).toHaveClass(/play-situation/);
  await expectPlayCurrentObjectiveVisible(page);
  await expect(page.getByTestId('play-scene-illustration')).toBeVisible();
  await waitForAdventureComposerReady(page);

  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^Home$|^Overview$|^Přehled$/i }).click();
  // Campaign-home contract (not the old MAIN QUEST dashboard eyebrow).
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole('heading', { name: /^First Session$/i })).toBeVisible();
  await expect(page.getByTestId('overview-location')).toBeVisible();
  await expect(page.getByTestId('overview-location')).toHaveText(CELLAR_HEADING);
  await expect(page.getByText(/CURRENT OBJECTIVE|AKTUÁLNÍ CÍL/i).first()).toBeVisible();
  await expect(page.getByTestId('overview-objective')).toBeVisible();
  // Story beat is optional early on, but must never be duplicated on Overview.
  const lastBeat = page.getByTestId('overview-last-beat');
  if (await lastBeat.count()) {
    await expect(lastBeat).toHaveCount(1);
  }
  await clickOverviewResume(page);
  await expect(page.getByTestId('play-world-location')).toHaveText(CELLAR_HEADING, { timeout: 15_000 });
  await expect(page.getByTestId('adventure-scene-context')).toBeVisible();
  await expect(page.getByTestId('adventure-scene-context')).toHaveClass(/play-situation/);
  await waitForAdventureComposerReady(page);
  await assertContinueMapQuestsNav(page);
  await waitForAdventureComposerReady(page);

  const travelChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Cesta do Potopen|Travel to The Sunken Corridor|Sunken Corridor|Potopen/i,
  });
  await expect(travelChip.first()).toBeVisible({ timeout: 15_000 });
  const stream1 = playStreamResponse(page);
  await travelChip.first().click();
  await stream1;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);

  const stateAfterCorridor = await fetchCharacterState(request, token, characterId!);
  if (stateAfterCorridor.in_combat) {
    const flee = page.getByRole('button', { name: /^Flee$|^Útěk$|^Utek$/i });
    if (await flee.isVisible().catch(() => false) && await flee.isEnabled().catch(() => false)) {
      const streamFlee = playStreamResponse(page);
      await flee.click();
      await streamFlee.catch(() => undefined);
      await waitForAdventureComposerIdle(page).catch(() => undefined);
    }
  }
  const shrineChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Cesta ke Svatyni|Travel to The Shrine|Shrine of the Forgotten|Svatyn[ií] zapomenut/i,
  });
  await expect(shrineChip.first()).toBeVisible({ timeout: 20_000 });
  const stream2 = playStreamResponse(page);
  await shrineChip.first().click();
  await stream2;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return state.location;
  }, { timeout: 30_000 }).toMatch(/Shrine|Forgotten|Svatyn/i);

  const caldus = page.locator('.suggested-actions-row button').filter({ hasText: /Caldus|zvon|bell/i });
  await expect(caldus.first()).toBeVisible({ timeout: 20_000 });
  const stream3 = playStreamResponse(page);
  await caldus.first().click();
  await stream3;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.bell_quest_accepted);
  }, { timeout: 30_000 }).toBe(true);

  // After accepting the bell quest, Survey is demoted; scene/quest chips remain.
  const shrineSceneChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Prozkoumat okolí|Survey the area|Prohlédnout mísu|Inspect the offering bowl|altar|oltář|Goblin Market|Gobliní trh|Travel to/i,
  });
  await expect(shrineSceneChip.first()).toBeVisible({ timeout: 15_000 });
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  await expect(composer).toBeEnabled();
  const stream4 = playStreamResponse(page);
  await shrineSceneChip.first().click();
  await stream4;
  const combatDeck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  if (!(await combatDeck.isVisible().catch(() => false))) {
    await waitForAdventureComposerIdle(page);
  }

  let state = await fetchCharacterState(request, token, characterId!);
  const journal = page.getByRole('log', { name: /adventure journal|deník dobrodružství/i });
  if (state.in_combat) {
    await expect(combatDeck).toBeVisible({ timeout: 15_000 });
    const attackBtn = combatDeck.getByRole('button', { name: /^Attack$|^Útok$/i });
    const advanceBtn = combatDeck.getByRole('button', { name: /Přiblížit|Advance|Move closer/i });
    const endTurnBtn = combatDeck.getByRole('button', { name: /End turn|Ukončit tah/i });
    for (let round = 0; round < 28; round += 1) {
      state = await fetchCharacterState(request, token, characterId!);
      if (!state.in_combat) break;
      if (await attackBtn.isEnabled().catch(() => false)) {
        const streamAtk = playStreamResponse(page);
        await attackBtn.click();
        await streamAtk;
      } else if (await advanceBtn.isEnabled().catch(() => false)) {
        const streamMove = playStreamResponse(page);
        await advanceBtn.click();
        await streamMove;
      } else if (await endTurnBtn.isEnabled().catch(() => false)) {
        const streamEnd = playStreamResponse(page);
        await endTurnBtn.click();
        await streamEnd;
      }
      await waitForAdventureComposerIdle(page).catch(() => undefined);
    }
    await expect.poll(async () => {
      const next = await fetchCharacterState(request, token, characterId!);
      return Boolean(next.in_combat);
    }, { timeout: 120_000 }).toBe(false);
    await expect(journal).toBeVisible();
  } else {
    await expect(journal).toBeVisible();
    await expect(page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i })).toBeEnabled();
  }
});
