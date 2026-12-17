/**
 * Echo Ward campaign UI playpass (post–Green Hand close).
 * Chips + composer: accept at shrine → Forgotten Crypt → Detect Magic study →
 * Mage Hand disarm → bind (warning charm) → inventory UI.
 * Seed only for campaign entry; actions are real Mini App posts.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWardAftermathVisible,
  assertEchoWarningCharmResiduePayoff,
  assertEchoWarningCharmInInventoryUi,
  bindEchoWardPreserveWarning,
  clickSuggestedChip,
  countInventoryItem,
  disarmEchoGlyphTrap,
  studyEchoWardWithDetectMagic,
  travelEchoWardGraphToCrypt,
  travelEchoWardGraphToShrine,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Echo Ward: accept → crypt → Detect Magic → bind → charm in pack', async ({ page, request }, testInfo) => {
  test.setTimeout(420_000);
  const telegramId = E2E_TELEGRAM_ID.echoWardCampaign + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Echo Ward UI');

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

  await studyEchoWardWithDetectMagic(page);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_ward_studied);
  }, { timeout: 90_000 }).toBe(true);

  await disarmEchoGlyphTrap(page, request, token, characterId);
  await bindEchoWardPreserveWarning(page, request, token, characterId);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_bound || done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(done.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);

  const reloadedInit = signedTelegramInitData(telegramId);
  const tokenRef = { current: token };
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Forgotten Crypt|Zapomenut/i,
    initData: reloadedInit,
    tokenRef,
  });
  token = tokenRef.current;
  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
  expect(reloaded.quest_flags?.echo_ward_studied).toBeTruthy();
  expect(reloaded.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(reloaded.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);

  await assertEchoWarningCharmInInventoryUi(page);

  await travelEchoWardGraphToShrine(request, token, characterId);
  await assertEchoWardAftermathVisible(request, token, characterId, 'bind');
  // Aftermath proof ends at Goblin Market; residue payoff needs shrine chips again.
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');

  const shrineReloadInit = signedTelegramInitData(telegramId);
  const shrineTokenRef = { current: token };
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: shrineReloadInit,
    tokenRef: shrineTokenRef,
  });
  await assertEchoWarningCharmResiduePayoff(page, request, shrineTokenRef.current, characterId);
});