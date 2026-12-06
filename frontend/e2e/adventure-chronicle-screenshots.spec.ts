import { expect, test } from '@playwright/test';
import type { APIRequestContext } from '@playwright/test';
import {
  claimCryptRelicViaEngine,
  completeBellQuestViaEngine,
  fetchCharacterState,
  postGameAction,
  seedBanditLedgerEvidence,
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

const WIDTHS = [320, 375, 430, 1280] as const;
const NAV = /Main navigation|Hlavní navigace/i;

const TELEGRAM_OPTIONAL = E2E_TELEGRAM_ID.classIdentity + 89_200;
const TELEGRAM_BRIEFING = TELEGRAM_OPTIONAL + 1;

type ChroniclePrepared = {
  optionalInitData: string;
  briefingInitData: string;
  optionalLeadsCharacterId: string;
  briefingCharacterId: string;
};

async function createFighter(
  request: APIRequestContext,
  token: string,
  name: string,
): Promise<string> {
  const created = await request.post(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name,
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 14 },
    },
  });
  const { id } = await created.json() as { id: string };
  return id;
}

async function prepareChronicleStates(request: APIRequestContext): Promise<ChroniclePrepared> {
  const optionalInitData = signedTelegramInitData(TELEGRAM_OPTIONAL, { language_code: 'en' });
  const optionalToken = await apiTelegramToken(request, optionalInitData);
  const optionalLeadsCharacterId = await createFighter(request, optionalToken, 'Chronicle Optional Leads');
  await seedBanditLedgerEvidence(request, optionalToken, optionalLeadsCharacterId);

  const briefingInitData = signedTelegramInitData(TELEGRAM_BRIEFING, { language_code: 'en' });
  const briefingToken = await apiTelegramToken(request, briefingInitData);
  const briefingCharacterId = await createFighter(request, briefingToken, 'Chronicle Briefing');
  await seedBanditLedgerEvidence(request, briefingToken, briefingCharacterId);
  await completeBellQuestViaEngine(request, briefingToken, briefingCharacterId);
  await unlockVaultViaCaldusAfterBell(request, briefingToken, briefingCharacterId);
  await travelToLocation(request, briefingToken, briefingCharacterId, 'The Shrine of the Forgotten');
  await postGameAction(request, briefingToken, briefingCharacterId, 'talk to Caldus about the bandit ledger');
  await claimCryptRelicViaEngine(request, briefingToken, briefingCharacterId);
  const state = await fetchCharacterState(request, briefingToken, briefingCharacterId);
  expect(state.inventory?.some(i => /echo shard/i.test(i))).toBeTruthy();
  return { optionalInitData, briefingInitData, optionalLeadsCharacterId, briefingCharacterId };
}

async function openQuestsChronicle(page: import('@playwright/test').Page, characterId: string) {
  if (page.url() === 'about:blank') {
    await page.goto('/');
  }
  await activateCharacter(page, characterId);
  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  const quests = page.getByRole('button', { name: /^Quests$|^Úkoly$/i });
  const navQuests = page.getByRole('navigation', { name: NAV }).getByRole('button', { name: /Quests|Úkoly/i });
  if (await quests.first().isVisible().catch(() => false)) {
    await quests.first().click();
  } else {
    await page.getByRole('navigation', { name: NAV }).getByRole('button', { name: /Adventure|Hra|Dobrodružství/i }).click();
    await navQuests.click();
  }
  await expect(page.getByRole('heading', { name: /Quests|Úkoly/i })).toBeVisible({ timeout: 15_000 });
}

async function activateCharacter(page: import('@playwright/test').Page, characterId: string) {
  await page.evaluate((id) => {
    localStorage.setItem('active_character_id', id);
  }, characterId);
}

async function openCharacterInventory(page: import('@playwright/test').Page, characterId: string) {
  await activateCharacter(page, characterId);
  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  const nav = page.getByRole('navigation', { name: NAV });
  await nav.getByRole('button', { name: /^Character$|^Postava$/i }).click();
  await waitForCharacterInventoryIdle(page);
}

test.describe('Adventure Chronicle visuals', () => {
  test.describe.configure({ mode: 'serial' });

  let prepared: ChroniclePrepared;

  test.beforeAll(async ({ request }) => {
    prepared = await prepareChronicleStates(request);
  });

  for (const width of WIDTHS) {
    test(`Chronicle + inventory screenshots @ ${width}px`, async ({ page }, testInfo) => {
      test.setTimeout(180_000);
      const height = width >= 1280 ? 900 : 740;
      await page.setViewportSize({ width, height });
      await mockTelegramWebApp(page, prepared.optionalInitData);
      await page.addInitScript(() => localStorage.setItem('app_locale', 'en'));
      await openQuestsChronicle(page, prepared.optionalLeadsCharacterId);
      await expect(page.getByText(/Optional leads|Volitelné stopy/i)).toBeVisible();
      await expect(page.getByText(/bandit|ledger|evidence/i).first()).toBeVisible();
      let shot = await page.screenshot({ fullPage: true });
      await testInfo.attach(`chronicle-optional-leads-${width}`, { body: shot, contentType: 'image/png' });

      // openQuestsChronicle activates + reloads onto Overview→Quests; do not syncPlay
      // (that waits for Adventure journal/combat and can stall on the home Overview).
      await mockTelegramWebApp(page, prepared.briefingInitData);
      await openQuestsChronicle(page, prepared.briefingCharacterId);
      await expect(page.getByText(/Bell Warden|Caldus|briefing|chorus/i).first()).toBeVisible();
      shot = await page.screenshot({ fullPage: true });
      await testInfo.attach(`chronicle-bell-briefing-${width}`, { body: shot, contentType: 'image/png' });

      await mockTelegramWebApp(page, prepared.briefingInitData);
      await openCharacterInventory(page, prepared.briefingCharacterId);
      await expect(page.getByText(/Shrine goods ledger/i)).toBeVisible();
      shot = await page.locator('.character-screen, section.char-v2, main').first().screenshot();
      await testInfo.attach(`inventory-ledger-${width}`, { body: shot, contentType: 'image/png' });

      await expect(page.getByText(/echo shard/i)).toBeVisible({ timeout: 20_000 });
      shot = await page.locator('.character-screen, section.char-v2, main').first().screenshot();
      await testInfo.attach(`inventory-echo-shard-${width}`, { body: shot, contentType: 'image/png' });
    });
  }
});