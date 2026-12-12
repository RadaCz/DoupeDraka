/**
 * Market sell chip in Play UI + reload keeps gold/inventory (engine authority).
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  refreshAdventureUiAfterFixtureMutation,
  travelChapterOneRouteToGoblinMarket,
} from './chapter-one-e2e-helpers.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { apiTelegramToken } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

/** Engine list 45 gp minus Nib ledger discount 5 gp (`healing_potion_price_gp`). */
const DISCOUNTED_HEALING_POTION_GP = 40;
const DISCOUNT_ACTION = 'negotiate a 5 gp healing potion discount with Nib';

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

  /** Deterministic shop budget: E2E ledger seed tops gold to discounted potion price. */
  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/bandit-ledger-evidence`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok()).toBeTruthy();
  await travelChapterOneRouteToGoblinMarket(request, token, characterId);
  await postGameAction(request, token, characterId, DISCOUNT_ACTION);
  let funded = await fetchCharacterState(request, token, characterId);
  expect(
    funded.gold ?? 0,
    `Need ≥${DISCOUNTED_HEALING_POTION_GP} gp after ledger seed; have ${funded.gold ?? 0}`,
  ).toBeGreaterThanOrEqual(DISCOUNTED_HEALING_POTION_GP);
  await postGameAction(request, token, characterId, 'buy healing potion');

  let state = await fetchCharacterState(request, token, characterId);
  expect(
    state.inventory?.some(item => /healing potion/i.test(item)),
    `Expected potion after buy; gold=${state.gold ?? 0} inventory=${JSON.stringify(state.inventory ?? [])}`,
  ).toBeTruthy();
  const goldBefore = state.gold ?? 0;

  // API travel/buy left the Mini App on Cellar — reload into Market before asserting chips.
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Goblin Market|Gobliní tržiště|Gobliní trziste/i,
  });
  await waitForAdventureComposerReady(page);
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);
  const sellBtn = page.locator('button.suggested-chip').filter({
    hasText: /Sell healing potion|Prodat lečivý lektvar/i,
  });
  await expect(sellBtn).toBeVisible({ timeout: 30_000 });
  await sellBtn.click();
  await expect.poll(async () => {
    const fresh = await fetchCharacterState(request, token, characterId);
    return fresh.gold ?? 0;
  }, { timeout: 90_000 }).toBeGreaterThan(goldBefore);
  const sellEvents = await fetchCharacterEvents(request, token, characterId, 30);
  expect(
    sellEvents.some((row) => /sell|prodat|potion|lektvar/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
    'Market sell should persist a journal event row',
  ).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Goblin Market|Gobliní tržiště|Gobliní trziste/i,
  });
  const afterReload = await fetchCharacterState(request, token, characterId);
  expect(afterReload.gold ?? 0).toBeGreaterThan(goldBefore);
  expect(afterReload.inventory?.some(item => /healing potion/i.test(item))).toBeFalsy();
});