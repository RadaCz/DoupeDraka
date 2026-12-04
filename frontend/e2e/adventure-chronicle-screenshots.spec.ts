import { expect, test } from '@playwright/test';
import {
  claimCryptRelicViaEngine,
  completeBellQuestViaEngine,
  fetchCharacterState,
  postGameAction,
  seedBanditLedgerEvidence,
  syncCombatOrAdventurePlay,
  travelToLocation,
  unlockVaultViaCaldusAfterBell,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForCharacterInventoryIdle,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const WIDTHS = [320, 375, 430] as const;
const NAV = /Main navigation|Hlavní navigace/i;

test.describe.configure({ mode: 'serial' });

async function openQuestsChronicle(page: import('@playwright/test').Page) {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  const nav = page.getByRole('navigation', { name: NAV });
  await nav.getByRole('button', { name: /Quests|Úkoly/i }).click();
  await expect(page.getByRole('heading', { name: /Quests|Úkoly/i })).toBeVisible({ timeout: 15_000 });
}

async function openCharacterInventory(page: import('@playwright/test').Page) {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  const nav = page.getByRole('navigation', { name: NAV });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
}

for (const width of [...WIDTHS, 1280]) {
  test(`Adventure Chronicle + inventory visuals @ ${width}px`, async ({ page, request }, testInfo) => {
    test.setTimeout(300_000);
    const height = width >= 1280 ? 900 : 740;
    await page.setViewportSize({ width, height });

    const telegramId = E2E_TELEGRAM_ID.classIdentity + 89_200 + width;
    const initData = signedTelegramInitData(telegramId, { language_code: 'en' });
    await mockTelegramWebApp(page, initData);
    await page.addInitScript(() => localStorage.setItem('app_locale', 'en'));
    const token = await apiTelegramToken(request, initData);

    const created = await request.post(`${E2E_API_BASE}/characters`, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      data: {
        name: `Chronicle ${width}`,
        race: 'human',
        character_class: 'fighter',
        abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 14 },
      },
    });
    const { id: characterId } = await created.json() as { id: string };

    await seedBanditLedgerEvidence(request, token, characterId);
    await openQuestsChronicle(page);
    await expect(page.getByText(/Optional leads|Volitelné stopy/i)).toBeVisible();
    await expect(page.getByText(/bandit|ledger|evidence/i)).toBeVisible();
    let shot = await page.screenshot({ fullPage: true });
    await testInfo.attach(`chronicle-optional-leads-${width}`, { body: shot, contentType: 'image/png' });

    await completeBellQuestViaEngine(request, token, characterId);
    await unlockVaultViaCaldusAfterBell(request, token, characterId);
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
    await postGameAction(request, token, characterId, 'talk to Caldus about the bandit ledger');
    await syncCombatOrAdventurePlay(page);
    await openQuestsChronicle(page);
    await expect(page.getByText(/Bell Warden|Caldus|briefing|chorus/i)).toBeVisible();
    shot = await page.screenshot({ fullPage: true });
    await testInfo.attach(`chronicle-bell-briefing-${width}`, { body: shot, contentType: 'image/png' });

    await openCharacterInventory(page);
    await expect(page.getByText(/Shrine goods ledger/i)).toBeVisible();
    shot = await page.locator('.character-screen, section.char-v2, main').first().screenshot();
    await testInfo.attach(`inventory-ledger-${width}`, { body: shot, contentType: 'image/png' });

    const state = await fetchCharacterState(request, token, characterId);
    if (!state.inventory?.some(i => /echo shard/i.test(i))) {
      await claimCryptRelicViaEngine(request, token, characterId);
    }
    await syncCombatOrAdventurePlay(page);
    await openCharacterInventory(page);
    await expect(page.getByText(/echo shard/i)).toBeVisible();
    shot = await page.locator('.character-screen, section.char-v2, main').first().screenshot();
    await testInfo.attach(`inventory-echo-shard-${width}`, { body: shot, contentType: 'image/png' });
  });
}