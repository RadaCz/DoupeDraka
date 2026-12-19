/**
 * Echo Ward fight path — steel resolves the haunt (muted brass dust, no warning charm).
 * Seed only for campaign entry; attack + combat deck via real Mini App posts.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWardAftermathVisible,
  assertMutedBrassDustInInventoryUi,
  clickSuggestedChip,
  countInventoryItem,
  fightEchoWardBrassShadow,
  travelEchoWardGraphToCrypt,
  travelEchoWardGraphToShrine,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Echo Ward: accept → crypt → fight shadow → muted brass dust in pack', async ({ page, request }, testInfo) => {
  test.setTimeout(480_000);
  const telegramId = E2E_TELEGRAM_ID.echoWardFight + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardFighter(page, 'Echo Fight UI');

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

  token = await fightEchoWardBrassShadow(page, request, token, characterId!);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_fought).toBeTruthy();
  expect(done.quest_flags?.echo_ward_silenced).toBeFalsy();
  expect(done.quest_flags?.echo_ward_bound).toBeFalsy();
  expect(countInventoryItem(done.inventory, 'Muted brass dust')).toBeGreaterThanOrEqual(1);
  expect(countInventoryItem(done.inventory, 'Echo warning charm')).toBe(0);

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
  expect(countInventoryItem(reloaded.inventory, 'Muted brass dust')).toBeGreaterThanOrEqual(1);

  await assertMutedBrassDustInInventoryUi(page);

  await travelEchoWardGraphToShrine(request, token, characterId);
  await assertEchoWardAftermathVisible(request, token, characterId, 'fight');
});