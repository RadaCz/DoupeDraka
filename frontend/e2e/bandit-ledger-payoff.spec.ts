import { expect, test } from '@playwright/test';
import {
  completeBellQuestViaEngine,
  fetchCharacterEvents,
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
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';

const API = 'http://127.0.0.1:8001';
const SHRINE = /The Shrine of the Forgotten|Sanctum zapomenutých|Svatyně/i;
const LEDGER_TALK = 'talk to Caldus about the bandit ledger';

test.describe.configure({ mode: 'serial' });
test.setTimeout(240_000);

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

  await seedBanditLedgerEvidence(request, token, characterId);
  await completeBellQuestViaEngine(request, token, characterId);
  await unlockVaultViaCaldusAfterBell(request, token, characterId);
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');

  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await clickOverviewResume(page);
  await waitForGameScreenIdle(page);
  await expect(page.getByRole('heading', { name: SHRINE })).toBeVisible({ timeout: 25_000 });
  await waitForAdventureComposerReady(page);
  await syncCombatOrAdventurePlay(page);

  const ledgerChip = page.locator('[data-interaction-id="shrine.present_bandit_ledger"]');
  await expect(ledgerChip).toBeVisible({ timeout: 25_000 });
  const stream = playStreamResponse(page);
  await ledgerChip.click();
  await stream;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.vault_briefed_bandits);
  }, { timeout: 30_000 }).toBe(true);

  const afterBrief = await fetchCharacterState(request, token, characterId);
  expect(afterBrief.inventory?.some(i => /shrine goods ledger/i.test(i))).toBeTruthy();
  const briefEvents = await fetchCharacterEvents(request, token, characterId, 40);
  expect(
    briefEvents.some((row) => /ledger|bandit|brief/i.test(`${row.action ?? ''} ${row.result ?? ''}`)),
    'Ledger briefing should persist a journal event row',
  ).toBeTruthy();

  await postGameAction(request, token, characterId, LEDGER_TALK);
  const repeat = await fetchCharacterState(request, token, characterId);
  expect(repeat.quest_flags?.vault_briefed_bandits).toBeTruthy();
  expect(repeat.quest_flags?.vault_briefed_bandits_spent).toBeFalsy();
  expect(repeat.inventory?.some(i => /shrine goods ledger/i.test(i))).toBeTruthy();

  await syncCombatOrAdventurePlay(page);
  await expect(page.locator('[data-interaction-id="shrine.present_bandit_ledger"]')).toHaveCount(0, {
    timeout: 20_000,
  });
});