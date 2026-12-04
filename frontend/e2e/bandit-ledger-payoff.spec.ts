import { expect, test } from '@playwright/test';
import {
  completeBellQuestViaEngine,
  fetchCharacterState,
  postGameAction,
  syncCombatOrAdventurePlay,
  travelToLocation,
  unlockVaultViaCaldusAfterBell,
  waitForQuestFlag,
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
import { E2E_TELEGRAM_ID } from './test-config.ts';

const API = 'http://127.0.0.1:8001';
const SHRINE = /The Shrine of the Forgotten|Sanctum zapomenutých|Svatyně/i;

test.describe.configure({ mode: 'serial' });
test.setTimeout(240_000);

async function grantBanditEvidence(
  request: import('@playwright/test').APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.quest_flags?.bandit_shrine_evidence) {
    return state;
  }
  await travelToLocation(request, token, characterId, 'The Bandit Camp');
  await postGameAction(request, token, characterId, 'inspect the bounty notice');
  await postGameAction(request, token, characterId, 'bluff the bandit captain');
  await waitForQuestFlag(request, token, characterId, 'bandit_shrine_evidence');
  return fetchCharacterState(request, token, characterId);
}

test('ledger chip at shrine sets vault briefing flag', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 88_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
  const token = await apiTelegramToken(request, initData);
  const created = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Ledger Payoff',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 14 },
    },
  });
  const fighter = (await created.json()) as { id: string };
  const characterId = fighter.id;

  await grantBanditEvidence(request, token, characterId);
  await completeBellQuestViaEngine(request, token, characterId);
  await unlockVaultViaCaldusAfterBell(request, token, characterId);
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await page.getByRole('button', { name: /continue adventure|pokračovat/i }).click();
  await waitForGameScreenIdle(page);
  await expect(page.getByRole('heading', { name: SHRINE })).toBeVisible({ timeout: 25_000 });
  await waitForAdventureComposerReady(page);
  await syncCombatOrAdventurePlay(page);

  const ledgerChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Předložit Caldusovi|bandit ledger|ledger/i,
  });
  await expect(ledgerChip.first()).toBeVisible({ timeout: 25_000 });
  const stream = playStreamResponse(page);
  await ledgerChip.first().click();
  await stream;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.vault_briefed_bandits);
  }, { timeout: 30_000 }).toBe(true);

  await syncCombatOrAdventurePlay(page);
  await expect(
    page.locator('.suggested-actions-row button').filter({ hasText: /Předložit Caldusovi|ledger/i }),
  ).toHaveCount(0);
});