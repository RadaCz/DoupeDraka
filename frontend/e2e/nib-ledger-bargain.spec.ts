import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  syncCombatOrAdventurePlay,
  travelChapterOneRouteToGoblinMarket,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

test('Nib ledger gold compensation chip resolves once', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 89_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
  const token = await apiTelegramToken(request, initData);
  const created = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Nib Bargain',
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

  await travelChapterOneRouteToGoblinMarket(request, token, characterId);

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await clickOverviewResume(page);
  await waitForGameScreenIdle(page);
  await waitForAdventureComposerReady(page);
  await syncCombatOrAdventurePlay(page);

  const goldChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Požadovat odškodné|Demand 5 gp compensation/i,
  });
  await expect(goldChip.first()).toBeVisible({ timeout: 25_000 });
  const beforeGold = (await fetchCharacterState(request, token, characterId)).gold ?? 0;
  const stream = playStreamResponse(page);
  await goldChip.first().click();
  await stream;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.nib_ledger_bargain_resolved);
  }, { timeout: 30_000 }).toBe(true);

  const after = await fetchCharacterState(request, token, characterId);
  expect(after.gold).toBe(beforeGold + 5);
  expect(after.inventory?.some(i => /shrine goods ledger/i.test(i))).toBeTruthy();

  await syncCombatOrAdventurePlay(page);
  await expect(
    page.locator('.suggested-actions-row button').filter({ hasText: /odškodné|ledger|Konfrontovat Niba/i }),
  ).toHaveCount(0);
});