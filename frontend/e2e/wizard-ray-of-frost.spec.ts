/**
 * Elf wizard replaces the default Fire Bolt with Ray of Frost in the creation UI.
 * The cellar fight then offers that cantrip and the cast names it.
 * Auth/state reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  CELLAR_HEADING,
  ENTER_ADVENTURE_BTN,
  MEET_ADVENTURER_HEADING,
  STEP_BY_STEP_WIZARD_BTN,
  WIZARD_CONTINUE_BTN,
  apiTelegramToken,
  mockTelegramWebApp,
  openCharacterCreation,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const WIZARD_NAME = 'Iria Frost';

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Wizard creation keeps Ray of Frost and combat casts it', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.wizardRayOfFrost);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await openCharacterCreation(page);
  await page.getByRole('button', { name: STEP_BY_STEP_WIZARD_BTN }).click();
  await page.getByRole('button', { name: /^Elf\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Wizard\b/i }).click();
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByRole('button', { name: /^Sage\b/i }).click();
  for (let index = 0; index < 4; index += 1) {
    await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  }

  const spellStep = page.getByRole('heading', { name: /Cantrips and level-1|Kouzla a magie/i });
  await expect(spellStep).toBeVisible({ timeout: 20_000 });
  const fireBolt = page.getByRole('button', { name: /^Fire Bolt\b|^Ohnivá střela\b/i });
  const ray = page.getByRole('button', { name: /^Ray of Frost\b|^Mrazivý paprsek\b/i });
  await expect(fireBolt).toHaveClass(/selected/);
  await fireBolt.click();
  await ray.click();
  await expect(fireBolt).not.toHaveClass(/selected/);
  await expect(ray).toHaveClass(/selected/);

  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await page.getByLabel(/character name|jméno postavy/i).fill(WIZARD_NAME);
  await page.getByRole('button', { name: WIZARD_CONTINUE_BTN }).click();
  await expect(page.getByRole('heading', { name: MEET_ADVENTURER_HEADING })).toBeVisible();
  await page.getByRole('button', { name: ENTER_ADVENTURE_BTN }).click();
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('wizard');
  expect(state.name).toBe(WIZARD_NAME);
  expect(state.known_spells ?? []).toContain('Ray of Frost');
  expect(state.known_spells ?? []).not.toContain('Fire Bolt');

  const inspect = page.locator('[data-interaction-id="cellar.inspect_panel"]');
  if (await inspect.isVisible().catch(() => false)) {
    await clickStream(page, inspect);
    await waitForAdventureComposerIdle(page);
  } else {
    await submitAdventureAction(page, 'inspect the stone panel');
  }
  for (let attempt = 0; attempt < 6 && !state.quest_flags?.cellar_panel_opened && !state.in_combat; attempt += 1) {
    const force = page.locator('[data-interaction-id="cellar.panel_force"]');
    if (await force.isVisible().catch(() => false)) {
      await clickStream(page, force);
    } else {
      await submitAdventureAction(page, 'force the stone panel');
    }
    state = await fetchCharacterState(request, token, characterId!);
    if (!state.in_combat) await waitForAdventureComposerIdle(page);
  }
  for (let attempt = 0; attempt < 8 && !state.in_combat; attempt += 1) {
    const look = page.locator('.suggested-actions-row button, [data-interaction-id="explore.survey"]').filter({
      hasText: /Look around|Rozhléd|Survey|Prozkoum|explore/i,
    });
    if (await look.first().isVisible().catch(() => false)) {
      await clickStream(page, look.first());
    } else {
      await submitAdventureAction(page, 'look around');
    }
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so the chosen cantrip can be cast').toBeTruthy();
  await syncPlayScreen(page);

  await page.locator('[data-combat-action-id="abilities"]').click();
  const rayButton = page.locator('[data-combat-action-id="spell-Ray of Frost"]');
  await expect(rayButton).toBeVisible({ timeout: 15_000 });
  await expect(page.locator('[data-combat-action-id="spell-Fire Bolt"]')).toHaveCount(0);
  for (let step = 0; step < 6 && !(await rayButton.isEnabled()); step += 1) {
    const advance = page.locator('[data-combat-action-id="advance"]');
    if (!(await advance.isEnabled().catch(() => false))) break;
    await clickStream(page, advance);
    await syncPlayScreen(page);
  }
  await expect(rayButton).toBeEnabled();
  await clickStream(page, rayButton);
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Ray of Frost/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.known_spells ?? []).toContain('Ray of Frost');
  expect(cast.known_spells ?? []).not.toContain('Fire Bolt');
  expect(cast.in_combat).toBe(true);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 20_000 }).catch(() => false)) {
    await continueBtn.click();
  }
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(WIZARD_NAME);
  expect(kept.character_class).toBe('wizard');
  expect(kept.in_combat).toBe(true);
  expect(kept.known_spells ?? []).toContain('Ray of Frost');
  expect(kept.known_spells ?? []).not.toContain('Fire Bolt');
  const decline = page.getByRole('button', { name: /Decline reaction|Odmítnout reakci/i });
  if (await decline.isVisible().catch(() => false)) {
    await clickStream(page, decline);
    await syncPlayScreen(page);
  }
  const castHub = page.locator('[data-combat-action-id="abilities"]');
  await expect(castHub).toBeVisible({ timeout: 20_000 });
  await castHub.click();
  await expect(page.locator('[data-combat-action-id="spell-Ray of Frost"]')).toBeVisible();
  await expect(page.locator('[data-combat-action-id="spell-Fire Bolt"]')).toHaveCount(0);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
