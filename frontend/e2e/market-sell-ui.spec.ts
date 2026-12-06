/**
 * Market sell chip in Play UI + reload keeps gold/inventory (engine authority).
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  postGameAction,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import {
  ACTION_TEXTBOX,
  SEND_ACTION_BTN,
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { apiTelegramToken } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Market: sell healing potion chip survives page reload', async ({ page, request }, testInfo) => {
  test.setTimeout(300_000);
  const telegramId = E2E_TELEGRAM_ID.marketOpenIntent + 200 + testInfo.workerIndex;
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardFighter(page, 'Market Sell UI');

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = await createResponse.json() as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await postGameAction(request, token, characterId, 'talk to Caldus about the shrine bell');
  await travelToLocation(request, token, characterId, 'The Goblin Market');
  await postGameAction(request, token, characterId, 'buy healing potion');

  let state = await fetchCharacterState(request, token, characterId);
  expect(state.inventory?.some(item => /healing potion/i.test(item))).toBeTruthy();
  const goldBefore = state.gold ?? 0;

  await page.getByRole('button', { name: /^Adventure$/i }).click();
  await waitForAdventureComposerReady(page);
  await expect(page.getByTestId('play-market-trade')).toBeVisible({ timeout: 30_000 });
  const sellBtn = page.getByRole('button', { name: /Sell healing potion|Prodat lečivý lektvar/i });
  await sellBtn.click();
  await expect.poll(async () => {
    const fresh = await fetchCharacterState(request, token, characterId);
    return fresh.gold ?? 0;
  }, { timeout: 90_000 }).toBeGreaterThan(goldBefore);

  await page.reload();
  await waitForAdventureComposerReady(page);
  const afterReload = await fetchCharacterState(request, token, characterId);
  expect(afterReload.gold ?? 0).toBeGreaterThan(goldBefore);
  expect(afterReload.inventory?.some(item => /healing potion/i.test(item))).toBeFalsy();
});