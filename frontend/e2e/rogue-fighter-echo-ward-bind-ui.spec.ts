/**
 * Rogue / Fighter Echo Ward bind UI — class-distinct crypt disarm + bind playpass.
 * Rogue: thieves' tools chip + pinned Sleight of Hand. Fighter: Dex disarm + pin.
 * Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  resolveAbilityChoiceIfPresent,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWarningCharmInInventoryUi,
  bindEchoWardPreserveWarning,
  clickSuggestedChip,
  countInventoryItem,
  disarmEchoGlyphTrap,
  pinNextE2eSkillSuccess,
  travelEchoWardGraphToCrypt,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardFighter,
  completeWizardRogue,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

async function runEchoWardBindPlaypass(
  page: import('@playwright/test').Page,
  request: import('@playwright/test').APIRequestContext,
  telegramId: number,
  completeWizard: (page: import('@playwright/test').Page, name: string) => Promise<void>,
  heroName: string,
  expectedClass: 'rogue' | 'fighter',
) {
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizard(page, heroName);

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/echo-ward-offered`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  const seeded = await fetchCharacterState(request, token, characterId);
  expect(seeded.character_class?.toLowerCase()).toBe(expectedClass);

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  await clickSuggestedChip(page, /Ask Caldus about the Echo Ward|Echo Ward|ozvěn/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_ward_quest_accepted);
  }, { timeout: 90_000 }).toBe(true);

  await travelEchoWardGraphToCrypt(page, request, token, characterId);

  const streamRest = playStreamResponse(page);
  await page.getByRole('textbox').fill('take a short rest');
  await page.getByRole('textbox').press('Enter');
  await streamRest;
  await waitForAdventureComposerReady(page);

  const studyById = page.locator('button.suggested-chip[data-interaction-id="crypt.study_echo_ward"]');
  if (await studyById.first().isVisible().catch(() => false)) {
    await pinNextE2eSkillSuccess(request, token, characterId);
    await clickSuggestedChip(page, /Study the Echo Ward|study the Echo/i);
    await expect.poll(async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.echo_ward_studied || s.quest_flags?.echo_ward_study_failed);
    }, { timeout: 90_000 }).toBe(true);
  }

  await resolveAbilityChoiceIfPresent(page);
  await disarmEchoGlyphTrap(page, request, token, characterId);
  await bindEchoWardPreserveWarning(page, request, token, characterId);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_bound || done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(done.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);
  expect(done.quest_flags?.echo_ward_trap_triggered).toBeFalsy();

  const reloadedInit = signedTelegramInitData(telegramId);
  const tokenRef = { current: token };
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Forgotten Crypt|Zapomenut/i,
    initData: reloadedInit,
    tokenRef,
  });
  token = tokenRef.current;
  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(reloaded.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);

  await assertEchoWarningCharmInInventoryUi(page);
}

test('Rogue Echo Ward: thieves\' tools disarm → bind charm pack', async ({ page, request }, testInfo) => {
  test.setTimeout(360_000);
  const telegramId = E2E_TELEGRAM_ID.rogueEchoWardBind + testInfo.workerIndex;
  await runEchoWardBindPlaypass(page, request, telegramId, completeWizardRogue, 'Rogue Echo Bind', 'rogue');
});

test('Fighter Echo Ward: Dex disarm pin → bind charm pack', async ({ page, request }, testInfo) => {
  test.setTimeout(360_000);
  const telegramId = E2E_TELEGRAM_ID.fighterEchoWardBind + testInfo.workerIndex;
  await runEchoWardBindPlaypass(page, request, telegramId, completeWizardFighter, 'Fighter Echo Bind', 'fighter');
});