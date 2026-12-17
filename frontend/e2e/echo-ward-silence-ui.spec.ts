/**
 * Echo Ward silence path — distinct lasting outcome from bind (muted brass dust, no warning charm).
 * Seed only for campaign entry; disarm + silence via real Mini App posts.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  resolveAbilityChoiceIfPresent,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWardAftermathVisible,
  assertMutedBrassDustInInventoryUi,
  useMutedBrassDustFromPackUi,
  proveMutedBrassStealthAdvantageAtBanditCamp,
  clickSuggestedChip,
  castGuidanceForEchoRite,
  countInventoryItem,
  disarmEchoGlyphTrap,
  pinNextE2eSkillSuccess,
  silenceEchoWardEraseMemory,
  studyEchoWardWithDetectMagic,
  travelEchoWardGraphToCrypt,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Echo Ward: accept → crypt → silence → muted brass dust in pack', async ({ page, request }, testInfo) => {
  test.setTimeout(480_000);
  const telegramId = E2E_TELEGRAM_ID.echoWardSilence + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Echo Silence UI');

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

  await studyEchoWardWithDetectMagic(page, request, token, characterId);
  await resolveAbilityChoiceIfPresent(page);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_ward_studied);
  }, { timeout: 90_000 }).toBe(true);

  await disarmEchoGlyphTrap(page, request, token, characterId);
  await castGuidanceForEchoRite(page);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return /guidance/i.test(String(s.concentration_spell ?? ''));
  }, { timeout: 45_000 }).toBe(true);
  await pinNextE2eSkillSuccess(request, token, characterId);
  await silenceEchoWardEraseMemory(page, request, token, characterId);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_silenced).toBeTruthy();
  expect(done.quest_flags?.echo_ward_bound).toBeFalsy();
  expect(done.quest_flags?.echo_ward_complete).toBeTruthy();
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
  expect(reloaded.quest_flags?.echo_ward_silenced).toBeTruthy();
  expect(countInventoryItem(reloaded.inventory, 'Muted brass dust')).toBeGreaterThanOrEqual(1);

  await assertMutedBrassDustInInventoryUi(page);
  await useMutedBrassDustFromPackUi(page, request, token, characterId!);
  await proveMutedBrassStealthAdvantageAtBanditCamp(page, request, token, characterId!);

  await travelToLocation(request, token, characterId!, 'The Goblin Market');
  await travelToLocation(request, token, characterId!, 'The Shrine of the Forgotten');
  await assertEchoWardAftermathVisible(request, token, characterId, 'silence');
});