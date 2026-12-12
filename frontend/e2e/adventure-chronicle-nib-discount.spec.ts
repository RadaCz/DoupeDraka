import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
  postGameAction,
  travelChapterOneRouteToGoblinMarket,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const DISCOUNT_ACTION = 'negotiate a 5 gp healing potion discount with Nib';

/** Engine: 45 gp list price minus 5 gp Nib ledger discount (`healing_potion_price_gp`). */
const DISCOUNTED_HEALING_POTION_GP = 40;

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

  await travelChapterOneRouteToGoblinMarket(request, token, characterId);

  await postGameAction(request, token, characterId, DISCOUNT_ACTION);
  let state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.nib_ledger_bargain_discount).toBeTruthy();
  expect(state.quest_flags?.nib_ledger_discount_available).toBeTruthy();
  expect(
    state.gold ?? 0,
    `E2E ledger seed tops up to post-discount potion price (${DISCOUNTED_HEALING_POTION_GP} gp); have ${state.gold ?? 0}`,
  ).toBeGreaterThanOrEqual(DISCOUNTED_HEALING_POTION_GP);

  await postGameAction(request, token, characterId, 'buy healing potion');
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return (snap.inventory ?? []).some((item) => /potion/i.test(String(item)));
  }, { timeout: 30_000 }).toBe(true);

  await expect.poll(async () => {
    const refreshed = await fetchCharacterState(request, token, characterId);
    return Boolean(refreshed.quest_flags?.nib_ledger_discount_consumed);
  }, { timeout: 30_000 }).toBe(true);

  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.nib_ledger_discount_available).toBeFalsy();
  expect(state.inventory?.some(i => /shrine goods ledger/i.test(i))).toBeTruthy();
  expect(state.inventory?.some(i => /potion/i.test(i))).toBeTruthy();
  const events = await fetchCharacterEvents(request, token, characterId, 20);
  const buyEvent = events.find((row) => /buy|potion|healing/i.test(`${row.action ?? ''} ${row.result ?? ''}`));
  expect(buyEvent, 'Shop purchase should persist a journal event row').toBeTruthy();

  const mainNav = /main navigation|hlavní navigace/i;
  await page.goto('/');
  await page.evaluate((id) => {
    localStorage.setItem('active_character_id', id);
  }, characterId);
  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  const questsHome = page.getByRole('button', { name: /^Quests$|^Úkoly$/i });
  if (await questsHome.first().isVisible().catch(() => false)) {
    await questsHome.first().click();
  } else {
    await page.getByRole('navigation', { name: mainNav }).getByRole('button', { name: /Adventure|Hra|Dobrodružství/i }).click();
    await page.getByRole('navigation', { name: mainNav }).getByRole('button', { name: /Quests|Úkoly/i }).click();
  }
  await expect(page.getByRole('heading', { name: /^Quests$/i })).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole('heading', { name: /Optional leads/i })).toBeVisible();
  await expect(page.getByText(/honored your potion discount|ledger is still valid/i)).toBeVisible();
  await expect(page.getByText(/discount is still available/i)).toHaveCount(0);
});