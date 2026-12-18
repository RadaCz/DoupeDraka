/**
 * Campaign Ch1-entry segment — engine-natural Chapter One closure (not post-coda seed)
 * then Mini App Green Hand spine through river scavengers and Echo Ward offer.
 *
 * Mirrors pytest `run_green_hand_quiet_spine_from_shrine`, `finish_river_scavengers_natural`,
 * `run_green_hand_coda_and_echo_offer`, rogue crypt bind on seed 2, bind aftermath Caldus/Nib,
 * Mara pilgrim pier payoff.
 */
import { expect, test } from '@playwright/test';
import type { Page } from '@playwright/test';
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
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const HERO_NAME = 'Pilgrim';

async function travelToGoblinMarket(page: Page) {
  await resolveAbilityChoiceIfPresent(page);
  const returnChip = page.locator('button.suggested-chip').filter({
    hasText: /Return to the Goblin Market|Gobliní trh/i,
  });
  if (await returnChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Return to the Goblin Market|Gobliní trh/i);
    return;
  }
  const stream = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Goblin Market');
  await page.getByRole('textbox').press('Enter');
  await stream;
  await waitForAdventureComposerReady(page);
  await expect.poll(async () => {
    const heading = await page.getByRole('heading', { level: 1 }).textContent();
    return heading ?? '';
  }, { timeout: 90_000 }).toMatch(/Goblin Market|Gobliní/i);
}

test('Ch1 natural closure: UI GH spine → Echo accept → crypt bind (no post-coda seed)', async ({
  page,
  request,
}, testInfo) => {
  test.setTimeout(660_000);
  const telegramId = E2E_TELEGRAM_ID.campaignCh1Entry + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: HERO_NAME,
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/chapter-one-natural-closure?character_class=rogue&seed=2`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  const atShrine = await fetchCharacterState(request, token, characterId);
  expect(atShrine.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(atShrine.quest_flags?.caldus_warden_victory_reported).toBeTruthy();
  expect(atShrine.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
  expect(atShrine.quest_flags?.green_hand_quest_accepted).toBeFalsy();

  await clickSuggestedChip(page, /Ask Caldus about the Green Hand|Zelen(é|e) ruk|green hand toll/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_quest_accepted);
  }, { timeout: 90_000 }).toBe(true);

  const streamMarket = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Goblin Market');
  await page.getByRole('textbox').press('Enter');
  await streamMarket;
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Goblin Market/i);

  await clickSuggestedChip(page, /Moonbroken Landing|Přístavišt/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Moonbroken Landing|Přístavišt/i);

  const payChip = page.locator('button.suggested-chip').filter({
    hasText: /Pay the Green Hand toll|Zapla.*mýt|toll \(8/i,
  });
  if (await payChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Pay the Green Hand toll|Zapla.*mýt|toll \(8/i);
  } else {
    const streamPay = playStreamResponse(page);
    await page.getByRole('textbox').fill('pay the green hand toll');
    await page.getByRole('textbox').press('Enter');
    await streamPay;
    await waitForAdventureComposerReady(page);
  }

  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_toll_paid && s.quest_flags?.green_hand_quest_complete);
  }, { timeout: 90_000 }).toBe(true);

  await travelToGoblinMarket(page);
  await clickSuggestedChip(page, /Green Hand courier|kurýr|kuryr|courier/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_courier_met);
  }, { timeout: 90_000 }).toBe(true);

  await clickSuggestedChip(page, /Soft Ledger|měkké účetní|Ledger Cut/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Soft Ledger/i);

  await clickSuggestedChip(page, /Read the soft|Přečti|soft-bound|soft ledger/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_north_yard_known);
  }, { timeout: 90_000 }).toBe(true);

  await clickSuggestedChip(page, /North Brass Yard|mosazný dvůr|Brass Yard/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/North Brass Yard|mosazn/i);

  await clickSuggestedChip(page, /Pay Vex hush|hush gold|Zapla.*Vex|Vex hush/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_adventure_complete);
  }, { timeout: 120_000 }).toBe(true);

  await travelToGoblinMarket(page);
  await clickSuggestedChip(page, /Broken Moon Wharf|Rozbit/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Broken Moon Wharf|Rozbit/i);

  const seraChip = page.locator('button.suggested-chip').filter({
    hasText: /Pay Sera|Sera.*hush|crate hush|Zapla.*Sera/i,
  });
  if (await seraChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Pay Sera|Sera.*hush|crate hush|Zapla.*Sera/i);
  } else {
    const streamSera = playStreamResponse(page);
    await page.getByRole('textbox').fill('pay Sera crate hush gold');
    await page.getByRole('textbox').press('Enter');
    await streamSera;
    await waitForAdventureComposerReady(page);
  }
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.broken_moon_wharf_complete && s.quest_flags?.green_hand_camp_fallout_known);
  }, { timeout: 90_000 }).toBe(true);

  await travelToGoblinMarket(page);
  const banditTravelChip = page.locator('button.suggested-chip').filter({
    hasText: /Bandit Camp fallout|táboř|taboř|fallout/i,
  });
  if (await banditTravelChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Bandit Camp fallout|táboř|taboř|fallout/i);
  } else {
    const streamBandit = playStreamResponse(page);
    await page.getByRole('textbox').fill('travel to The Bandit Camp');
    await page.getByRole('textbox').press('Enter');
    await streamBandit;
    await waitForAdventureComposerReady(page);
  }
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Bandit Camp|Bandit/i);

  await clickSuggestedChip(page, /Pay camp heat|camp heat|Zapla.*táboř|teplo táboře/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_camp_fallout_complete && s.quest_flags?.river_brass_scavenge_known);
  }, { timeout: 90_000 }).toBe(true);

  await travelToGoblinMarket(page);
  await clickSuggestedChip(page, /Underground River via the shrine|Reach the Underground River|shrine.*river|řeka.*svatyn/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Shrine of the Forgotten|Svatyn/i);

  await clickSuggestedChip(page, /Travel toward the Underground River|toward the Underground River|Sunken Corridor|Potopen/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Sunken Corridor|Potopen/i);

  await clickSuggestedChip(page, /Travel to the Underground River|Underground River|Podzem/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Underground River|Podzem/i);

  const river = await fetchCharacterState(request, token, characterId);
  expect(river.quest_flags?.river_brass_scavenge_known).toBeTruthy();

  const rfl = river.quest_flags ?? {};
  let scavengerPayoffGp = 10;
  if (rfl.mc_helped_bandit || rfl.green_hand_camp_fallout_deal) {
    scavengerPayoffGp = 5;
  } else if (rfl.green_hand_camp_fallout_fought || rfl.broken_moon_sera_defeated) {
    scavengerPayoffGp = 15;
  }
  const riverGold = typeof river.gold === 'number' ? river.gold : 0;

  if (riverGold >= scavengerPayoffGp) {
    const payScavChip = page.locator('button.suggested-chip').filter({
      hasText: /Buy scavengers off|pay the scavengers|Zapla.*lupič|lupič/i,
    });
    if (await payScavChip.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Buy scavengers off|pay the scavengers|Zapla.*lupič/i);
    } else {
      const streamScav = playStreamResponse(page);
      await page.getByRole('textbox').fill('pay the scavengers off');
      await page.getByRole('textbox').press('Enter');
      await streamScav;
      await waitForAdventureComposerReady(page);
    }
  } else {
    await pinNextE2eSkillSuccess(request, token, characterId);
    const bargainChip = page.locator('button.suggested-chip').filter({
      hasText: /Bargain with brass scavengers|Bargain|Vyjedná/i,
    });
    if (await bargainChip.first().isVisible().catch(() => false)) {
      await clickSuggestedChip(page, /Bargain with brass scavengers|Bargain|Vyjedná/i);
    } else {
      const streamScav = playStreamResponse(page);
      await page.getByRole('textbox').fill('negotiate a deal about the river brass');
      await page.getByRole('textbox').press('Enter');
      await streamScav;
      await waitForAdventureComposerReady(page);
    }
  }
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(
      s.quest_flags?.river_brass_scavenge_complete && s.quest_flags?.green_hand_coda_ready,
    );
  }, { timeout: 90_000 }).toBe(true);

  const streamCorridor = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Sunken Corridor');
  await page.getByRole('textbox').press('Enter');
  await streamCorridor;
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Sunken Corridor|Potopen/i);

  const streamShrine = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Shrine of the Forgotten');
  await page.getByRole('textbox').press('Enter');
  await streamShrine;
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Shrine of the Forgotten|Svatyn/i);

  await clickSuggestedChip(page, /Close the Green Hand war|ending the Green Hand brass war|Ukonči.*Zelen/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(
      s.quest_flags?.green_hand_campaign_complete && s.quest_flags?.echo_ward_quest_offered,
    );
  }, { timeout: 90_000 }).toBe(true);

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
  expect(done.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(done.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
  expect(done.quest_flags?.green_hand_campaign_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_quest_offered).toBeTruthy();
  expect(done.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
  expect(done.quest_flags?.echo_ward_bound || done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(done.quest_flags?.echo_ward_trap_triggered).toBeFalsy();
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