import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshCombatUiAfterFixtureMutation,
  startCellarCombat,
  waitForPlayerCombatTurn,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  completeWizardCleric,
  completeWizardFighter,
  completeWizardRogue,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

const COMBAT_DECK = /combat actions|bojové akce/i;

async function openCombatDeck(
  page: import('@playwright/test').Page,
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  await startCellarCombat(request, token, characterId);
  await waitForPlayerCombatTurn(request, token, characterId);
  await refreshCombatUiAfterFixtureMutation(page, request, token, characterId);
  await expect(page.getByRole('group', { name: COMBAT_DECK })).toBeVisible({ timeout: 20_000 });
}

test('fighter attacks through main combat deck', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.combatUiResolve + 40 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'Deck Fighter');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);
  const before = await fetchCharacterState(request, token, characterId!);
  await openCombatDeck(page, request, token, characterId!);
  const attackBtn = page.locator('[data-combat-action-id="attack"]');
  await expect(attackBtn).toBeEnabled();
  const stream = page.waitForResponse(
    r => r.url().includes('/actions/stream') && r.request().method() === 'POST' && r.ok(),
    { timeout: 90_000 },
  );
  await attackBtn.click();
  await stream;
  const after = await fetchCharacterState(request, token, characterId!);
  expect(after.combatant?.hp ?? before.combatant?.hp ?? 0).toBeLessThanOrEqual(
    before.combatant?.hp ?? 99,
  );
});

test('wizard casts a picked modeled spell through combat deck', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.spellSave + 90 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Deck Wizard');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  const token = await apiTelegramToken(request, initData);
  const hero = await fetchCharacterState(request, token, characterId!);
  expect(hero.known_spells?.length ?? 0).toBeGreaterThan(0);
  await openCombatDeck(page, request, token, characterId!);
  const castHub = page.locator('[data-combat-action-id="abilities"]');
  await castHub.click();
  const spellBtn = page.locator('[data-combat-action-id^="spell-"]').first();
  await expect(spellBtn).toBeVisible();
  await spellBtn.click();
  const journal = page.getByRole('region', { name: /latest combat beat|poslední bojový/i });
  await expect(journal).toBeVisible({ timeout: 45_000 });
});

test('rogue opens combat with sneak status chrome', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.combatUiResolve + 50 + testInfo.workerIndex;
  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardRogue(page, 'Deck Rogue');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  await openCombatDeck(page, request, token, characterId!);
  await expect(page.getByTestId('combat-sneak-attack-status')).toBeVisible();
  await expect(page.getByTestId('combat-target-card')).toBeVisible();
});

test('cleric opens combat deck after spell picks', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.combatUiResolve + 60 + testInfo.workerIndex;
  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardCleric(page, 'Deck Cleric');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  const token = await apiTelegramToken(request, signedTelegramInitData(telegramId));
  const hero = await fetchCharacterState(request, token, characterId!);
  expect(hero.prepared_spells?.length ?? 0).toBeGreaterThan(0);
  await openCombatDeck(page, request, token, characterId!);
  await expect(page.locator('[data-combat-action-id="attack"]')).toBeVisible();
});

test('step-by-step wizard persists chosen spells on character sheet', async ({ page }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.spellSave + 100 + testInfo.workerIndex;
  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: 'Picker Wizard',
    race: 'Human',
    characterClass: 'Wizard',
    background: 'Sage',
  });
  await page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i })
    .getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await expect(page.getByRole('heading', { name: 'Picker Wizard' })).toBeVisible();
  await expect(page.getByText(/Fire Bolt|Magic Missile|Burning Hands/i).first()).toBeVisible();
});