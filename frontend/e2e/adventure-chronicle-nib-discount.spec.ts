import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  postGameAction,
  syncCombatOrAdventurePlay,
  travelToGoblinMarketViaShrine,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  MAIN_NAV,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

test('Nib discount bargain, potion purchase, and Quest Chronicle stay consistent', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 89_100 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'en' });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'en'));
  const token = await apiTelegramToken(request, initData);
  const created = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Chronicle Nib',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 14 },
    },
  });
  const fighter = (await created.json()) as { id: string };
  const characterId = fighter.id;

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/bandit-ledger-evidence`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok()).toBeTruthy();

  await travelToGoblinMarketViaShrine(request, token, characterId);

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
  await waitForGameScreenIdle(page);
  await waitForAdventureComposerReady(page);
  await syncCombatOrAdventurePlay(page);

  const discountChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Negotiate 5 gp potion discount|Vyjednat slevu 5 zl|healing potion discount/i,
  });
  await expect(discountChip.first()).toBeVisible({ timeout: 25_000 });
  const stream1 = playStreamResponse(page);
  await discountChip.first().click();
  await stream1;
  await waitForAdventureComposerIdle(page);

  let state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.nib_ledger_bargain_discount).toBeTruthy();
  expect(state.quest_flags?.nib_ledger_discount_available).toBeTruthy();

  const goldBeforePurchase = state.gold ?? 0;
  const discountedPotionPriceGp = 40;

  await postGameAction(request, token, characterId, 'buy healing potion');

  await expect.poll(async () => {
    const refreshed = await fetchCharacterState(request, token, characterId);
    return Boolean(refreshed.quest_flags?.nib_ledger_discount_consumed);
  }, { timeout: 30_000 }).toBe(true);

  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.nib_ledger_discount_available).toBeFalsy();
  expect(state.gold).toBe(goldBeforePurchase - discountedPotionPriceGp);
  expect(state.inventory?.some(i => /shrine goods ledger/i.test(i))).toBeTruthy();
  expect(state.inventory?.some(i => /potion/i.test(i))).toBeTruthy();
  expect(state.quest_flags?.vault_briefed_bandits).toBeFalsy();

  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
  await waitForGameScreenIdle(page);

  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await nav.getByRole('button', { name: /^More$/i }).click();
  await page.getByRole('button', { name: /Quests|Úkoly/i }).click();
  await expect(page.getByRole('heading', { name: /^Quests$|^Úkoly$/i })).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole('heading', { name: /Optional leads/i })).toBeVisible();
  await expect(page.getByText(/honored your potion discount|ledger is still valid/i)).toBeVisible();
  await expect(page.getByText(/paid you 5 gp|Nib paid you/i)).toHaveCount(0);
  await expect(page.getByText(/discount is still available|one-time markdown on a healing potion/i)).toHaveCount(0);
  await expect(page.getByText(/Caldus can still study|still valid evidence/i)).toBeVisible();
});