/**
 * Default cleric casts Spare the Dying in a cellar fight while still standing.
 * The turn outcome names that nothing changes. Stabilizing at 0 HP is the engine beat.
 * Auth and character reads only. Playwright ≠ Telegram WebView.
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

const CLERIC_NAME = 'Nia';

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Spare the Dying names that it does nothing while you are standing', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.clericSpareDying);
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
  expect(state.prepared_spells ?? []).toContain('Spare the Dying');
  const hpBefore = state.hp;

  for (let attempt = 0; attempt < 30 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so Spare the Dying can be cast').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  const hub = page.getByRole('button', { name: /^Cast spell\b|^Seslat\b/i });
  await expect(hub).toBeVisible({ timeout: 15_000 });
  if ((await hub.getAttribute('aria-expanded')) !== 'true') {
    await hub.click();
  }
  const spell = page.getByRole('button', { name: /^Spare the Dying\b|^Ušetření umírajícího\b/i });
  await expect(spell).toBeEnabled({ timeout: 15_000 });
  await clickStream(page, spell);
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /Spare the Dying: no effect while you are standing|Ušetření umírajícího: dokud stojíš, nic se nemění/i,
    { timeout: 15_000 },
  );

  const cast = await fetchCharacterState(request, token, characterId!);
  expect(cast.hp).toBe(hpBefore);

  await page.reload();
  const continueBtn = page.locator('[data-action="continue-adventure"]');
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!);
  expect(kept.name).toBe(CLERIC_NAME);
  expect(kept.hp).toBe(hpBefore);
  expect(kept.prepared_spells ?? []).toContain('Spare the Dying');
});
