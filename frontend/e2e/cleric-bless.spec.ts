/**
 * Human cleric casts the default Bless in a cellar fight.
 * The turn outcome names the attack bonus. Reload keeps concentration.
 * Auth/state reads only. No API story fixtures. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { dismissTurnMomentIfPresent, submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardCleric,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const CLERIC_NAME = 'Sera';

function slotCount(slots: Record<string, number> | undefined): number {
  return Number(slots?.['1'] ?? 0);
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Cleric Bless shows its bonus, and reload keeps concentration', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.clericBless);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardCleric(page, CLERIC_NAME);
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.character_class).toBe('cleric');
  expect(state.name).toBe(CLERIC_NAME);
  expect(state.prepared_spells ?? []).toContain('Bless');
  const slotsBefore = slotCount(state.spell_slots);

  for (let attempt = 0; attempt < 30 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Bless can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  const hub = page.getByRole('button', { name: /^Cast spell\b|^Seslat\b/i });
  await expect(hub).toBeVisible({ timeout: 15_000 });
  if ((await hub.getAttribute('aria-expanded')) !== 'true') {
    await hub.click();
  }
  const bless = page.getByRole('button', { name: /^Bless\b/i });
  await expect(bless).toBeVisible({ timeout: 15_000 });
  if (!(await bless.isEnabled())) {
    const endTurn = page.getByRole('button', { name: /^End turn\b|^Konec tahu\b/i });
    await expect(endTurn).toBeEnabled({ timeout: 10_000 });
    await clickStream(page, endTurn);
    await dismissTurnMomentIfPresent(page);
    await syncPlayScreen(page);
    if ((await hub.getAttribute('aria-expanded')) !== 'true') {
      await hub.click();
    }
  }
  await expect(bless).toBeEnabled({ timeout: 15_000 });
  await clickStream(page, bless);
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Bless: \+\d+ to attacks and saving throws|Bless: \+\d+ k útokům a záchranám/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.concentration_spell).toBe('Bless');
  expect(slotCount(cast.spell_slots)).toBe(slotsBefore - 1);

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(CLERIC_NAME);
  expect(kept.concentration_spell).toBe('Bless');
  expect(slotCount(kept.spell_slots)).toBe(slotsBefore - 1);
  expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
});
