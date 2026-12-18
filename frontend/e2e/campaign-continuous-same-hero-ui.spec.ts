/**
 * Main Roll&Die RC proof: one Mini App session, same hero — no story-seed hooks.
 *
 * creation → UI-only Chapter One → Green Hand → Echo Ward bind → shrine aftermath /
 * reason to continue (Mara pilgrim pier / charm residue).
 *
 * Forbidden as main proof: __e2e/chapter-one-natural-closure, post-coda seeds,
 * artificial gold/HP, spell grants, postGameAction progression.
 *
 * Skill pins: only the spine helper's one-shot persuade/deal chips (product parity
 * with pytest); survey prefers natural pass then pin-on-retry.
 *
 * Playwright ≠ Telegram WebView.
 */
import { expect, test } from '@playwright/test';
import { playChapterOneCompleteUiJourney } from './chapter-one-complete-ui-journey.ts';
import {
  playGreenHandCampaignSpineToEchoAccept,
  travelToShrineViaComposer,
} from './campaign-ch1-green-hand-spine-ui-helpers.ts';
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
import { playStreamResponse, signedTelegramInitData, waitForAdventureComposerReady } from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(900_000);

test('continuous same hero: UI Ch1 → GH → Echo bind → continue', async ({
  page,
  request,
}, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.campaignContinuousSameHero + testInfo.workerIndex;

  const { characterId, token: initialToken, initData } = await playChapterOneCompleteUiJourney(
    page,
    request,
    {
      telegramId,
      heroName: 'Same Hero RC',
      includeResponsiveMapWidths: false,
    },
  );
  let token = initialToken;

  await travelToShrineViaComposer(page);
  let state = await fetchCharacterState(request, token, characterId);
  expect(state.location ?? '').toMatch(/Shrine of the Forgotten|Svatyn/i);
  expect(state.quest_flags?.green_hand_quest_accepted).toBeFalsy();

  // Agency: EN free-text before accepting the GH charge (Caldus is at the shrine).
  const streamAsk = playStreamResponse(page);
  await page.getByRole('textbox').fill('ask Caldus who is collecting the false tolls at the landing');
  await page.getByRole('textbox').press('Enter');
  await streamAsk;
  await waitForAdventureComposerReady(page);

  await playGreenHandCampaignSpineToEchoAccept(page, request, token, characterId);

  // Moonbroken: CZ free-text survey fallback when chip path is ambiguous.
  state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.moonbroken_landing_surveyed && /Moonbroken|Přístavišt/i.test(state.location ?? '')) {
    const streamSurvey = playStreamResponse(page);
    await page.getByRole('textbox').fill('prohlédni si přístaviště a hledej stopy po falešných výběrech');
    await page.getByRole('textbox').press('Enter');
    await streamSurvey;
    await waitForAdventureComposerReady(page);
  }

  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.green_hand_campaign_complete).toBeTruthy();
  expect(state.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
  expect(state.quest_flags?.e2e_natural_chapter_closure).toBeFalsy();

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
  expect(done.quest_flags?.green_hand_campaign_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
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

  await assertEchoWarningCharmInInventoryUi(page);

  await travelEchoWardGraphToShrine(request, token, characterId);
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: reloadedInit,
    tokenRef,
  });
  token = tokenRef.current;

  await assertEchoWardAftermathVisible(request, token, characterId, 'bind');
  await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: reloadedInit,
    tokenRef,
  });
  token = tokenRef.current;

  await assertEchoWarningCharmResiduePayoff(page, request, token, characterId);

  const payoff = await fetchCharacterState(request, token, characterId);
  expect(payoff.quest_flags?.mara_pilgrim_pier_tip).toBeTruthy();
  expect(payoff.quest_flags?.echo_charm_shrine_blessing).toBeTruthy();
  expect(payoff.quest_flags?.soft_ledger_pilgrim_door).toBeTruthy();
  expect(payoff.quest_flags?.e2e_natural_chapter_closure).toBeFalsy();

  // Same hero still active after full campaign beat (no new character / seed).
  const list = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const roster = (await list.json()) as Array<{ id: string; name?: string }>;
  expect(roster.some((c) => c.id === characterId)).toBe(true);
});