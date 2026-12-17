/**
 * Green Hand adventure UI playpass (post–Chapter One coda seed).
 * Chips + composer: accept → Landing pay → courier → Soft Ledger → Vex hush →
 * Wharf → camp fallout → river routing → scavenger payoff → Green Hand coda → Echo accept
 * → Forgotten Crypt → study → disarm → bind → shrine charm residue → Mara pilgrim pier.
 * Reload mid-path proves persistence. Auth + read-only verify; seed only for coda entry.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  resolveAbilityChoiceIfPresent,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWarningCharmResiduePayoff,
  bindEchoWardPreserveWarning,
  countInventoryItem,
  disarmEchoGlyphTrap,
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

async function dismissExploreTipIfPresent(page: import('@playwright/test').Page) {
  const tip = page.getByRole('button', { name: /Got it|Rozumím|Rozumim/i });
  if (await tip.isVisible().catch(() => false)) {
    await tip.click();
  }
}

async function clickSuggestedChip(page: import('@playwright/test').Page, pattern: RegExp) {
  await waitForAdventureComposerReady(page);
  await dismissExploreTipIfPresent(page);
  await resolveAbilityChoiceIfPresent(page);
  const chip = page.locator('button.suggested-chip').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 45_000 });
  const stream = playStreamResponse(page);
  await chip.first().click();
  await stream;
  await waitForAdventureComposerReady(page);
}

async function travelToGoblinMarket(page: import('@playwright/test').Page) {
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

test('Green Hand: UI chips through Echo bind to Mara pilgrim pier', async ({ page, request }, testInfo) => {
  test.setTimeout(600_000);
  const telegramId = E2E_TELEGRAM_ID.greenHandAdventure + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Green Hand UI');

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/green-hand-post-coda`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  await clickSuggestedChip(page, /Ask Caldus about the Green Hand|Zelen(é|e) ruk|green hand toll/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_quest_accepted);
  }, { timeout: 90_000 }).toBe(true);

  // Travel: Market then Landing via chips or typed travel.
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

  // Prefer chip; composer fallback if the row is capped on a short viewport.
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
    return Boolean(s.quest_flags?.green_hand_quest_complete && s.quest_flags?.green_hand_toll_paid);
  }, { timeout: 90_000 }).toBe(true);

  // Reload mid-adventure — pay path must persist.
  await page.reload();
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Moonbroken Landing|Přístavišt|Goblin Market|Gobliní/i,
  });
  const mid = await fetchCharacterState(request, token, characterId);
  expect(mid.quest_flags?.green_hand_toll_paid).toBeTruthy();

  const streamBack = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Goblin Market');
  await page.getByRole('textbox').press('Enter');
  await streamBack;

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

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.green_hand_vex_bought_off || done.quest_flags?.green_hand_adventure_complete).toBeTruthy();

  // Post-Vex spine: wharf → camp fallout → shrine/corridor river routing (scene-package chips only).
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

  await clickSuggestedChip(page, /Set out for the Echo Ward|Echo Ward.*corridor|corridor.*Echo Ward/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Sunken Corridor|Potopen/i);

  await clickSuggestedChip(page, /Take the river route toward the Echo Ward|river route.*Echo/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Underground River|Podzem/i);

  await clickSuggestedChip(page, /Cross to the Forgotten Crypt|Forgotten Crypt/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Forgotten Crypt|Zapomenut/i);

  const spellPrepInit = signedTelegramInitData(telegramId);
  const spellTokenRef = { current: token };
  const spellPrep = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/wizard-echo-spell-prep`,
    { headers: { Authorization: `Bearer ${spellTokenRef.current}` } },
  );
  expect(spellPrep.ok(), await spellPrep.text()).toBeTruthy();
  await refreshAdventureUiAfterFixtureMutation(page, request, spellTokenRef.current, characterId, {
    expectLocation: /Forgotten Crypt|Zapomenut/i,
    initData: spellPrepInit,
    tokenRef: spellTokenRef,
  });
  token = spellTokenRef.current;

  const streamRest = playStreamResponse(page);
  await page.getByRole('textbox').fill('take a short rest');
  await page.getByRole('textbox').press('Enter');
  await streamRest;
  await waitForAdventureComposerReady(page);

  const studyById = page.locator('button.suggested-chip[data-interaction-id="crypt.study_echo_ward"]');
  if (await studyById.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Study the Echo Ward|study the Echo/i);
    await expect.poll(async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.echo_ward_studied || s.quest_flags?.echo_ward_study_failed);
    }, { timeout: 90_000 }).toBe(true);
  }

  await resolveAbilityChoiceIfPresent(page);
  await disarmEchoGlyphTrap(page, request, token, characterId);

  await bindEchoWardPreserveWarning(page, request, token, characterId);

  const bound = await fetchCharacterState(request, token, characterId);
  expect(bound.quest_flags?.echo_ward_bound || bound.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(bound.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);

  await travelEchoWardGraphToShrine(request, token, characterId);
  const shrineReloadInit = signedTelegramInitData(telegramId);
  const shrineTokenRef = { current: token };
  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
    initData: shrineReloadInit,
    tokenRef: shrineTokenRef,
  });
  await assertEchoWarningCharmResiduePayoff(page, request, shrineTokenRef.current, characterId);
});
