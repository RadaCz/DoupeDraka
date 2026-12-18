/**
 * Campaign Ch1 natural closure (wizard) → Green Hand spine → Echo bind → Caldus/shrine aftermath.
 * Mirrors pytest `test_natural_cleric_echo_ward_bind_with_rite_spells` + cleric `campaign-ch1-cleric-bind-ui`.
 * Playwright ≠ Telegram WebView. Name must stay Orin.
 */
import { expect, test } from '@playwright/test';
import { playGreenHandCampaignSpineToEchoAccept } from './campaign-ch1-green-hand-spine-ui-helpers.ts';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  resolveAbilityChoiceIfPresent,
  travelToLocation,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWardAftermathVisible,
  assertEchoWarningCharmInInventoryUi,
  assertEchoWarningCharmResiduePayoff,
  bindEchoWardPreserveWarning,
  clickSuggestedChip,
  countInventoryItem,
  disarmEchoGlyphTrap,
  pinNextE2eSkillSuccess,
  travelEchoWardGraphToCrypt,
  travelEchoWardGraphToShrine,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const WIZARD_NAME = 'Orin';

test('Ch1 natural closure: wizard GH spine → Echo bind → shrine charm payoff', async ({
  page,
  request,
}, testInfo) => {
  test.setTimeout(660_000);
  const telegramId = E2E_TELEGRAM_ID.campaignCh1WizardBind + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, WIZARD_NAME);

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/chapter-one-natural-closure?character_class=wizard&seed=2`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  const atShrine = await fetchCharacterState(request, token, characterId);
  expect(atShrine.character_class?.toLowerCase()).toBe('wizard');
  expect((atShrine.prepared_spells ?? []).some(s => /Mage Hand/i.test(s))).toBeTruthy();
  expect(atShrine.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(atShrine.quest_flags?.caldus_warden_victory_reported).toBeTruthy();
  expect(atShrine.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
  expect(atShrine.quest_flags?.green_hand_quest_accepted).toBeFalsy();

  await playGreenHandCampaignSpineToEchoAccept(page, request, token, characterId);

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
  expect(done.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(done.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
  expect(done.quest_flags?.green_hand_campaign_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_quest_offered).toBeTruthy();
  expect(done.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
  expect(done.quest_flags?.echo_ward_bound || done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_trap_triggered).toBeFalsy();
  expect((done.prepared_spells ?? []).some(s => /Detect Magic|Mage Hand/i.test(s))).toBeTruthy();
  expect(countInventoryItem(done.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);
  expect(done.location ?? '').toMatch(/Forgotten Crypt|Zapomenut/i);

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

  await travelEchoWardGraphToShrine(request, token, characterId);
  const shrineReloadInit = signedTelegramInitData(telegramId);
  const shrineTokenRef = { current: token };
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: shrineReloadInit,
    tokenRef: shrineTokenRef,
  });
  token = shrineTokenRef.current;
  await assertEchoWardAftermathVisible(request, token, characterId, 'bind');

  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: shrineReloadInit,
    tokenRef: shrineTokenRef,
  });
  token = shrineTokenRef.current;

  await assertEchoWarningCharmResiduePayoff(page, request, token, characterId);

  const charmPayoff = await fetchCharacterState(request, token, characterId);
  expect(charmPayoff.quest_flags?.mara_pilgrim_pier_tip).toBeTruthy();
  expect(charmPayoff.quest_flags?.echo_charm_shrine_blessing).toBeTruthy();
  expect(charmPayoff.quest_flags?.soft_ledger_pilgrim_door).toBeTruthy();
});