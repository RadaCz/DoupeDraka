/**
 * Shared Mini App spine: Shrine Green Hand evidence-first path → river seals → coda → Echo Ward accept.
 * Mirrors pytest `run_green_hand_evidence_spine_from_shrine`, `run_green_hand_coda_and_echo_offer`.
 * Pay hush/toll chips remain available in product; this helper prefers proof/deal when surfaced.
 */
import { expect, type APIRequestContext, type Page } from '@playwright/test';
import {
  fetchCharacterState,
  resolveAbilityChoiceIfPresent,
} from './chapter-one-e2e-helpers.ts';
import { clickSuggestedChip, pinNextE2eSkillSuccess } from './echo-ward-ui-helpers.ts';
import { playStreamResponse, waitForAdventureComposerReady } from './telegram.ts';

/** One chip click with a full natural poll; pin and retry only if the beat never lands. */
async function clickSkillChipPreferNaturalPass(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  chipPattern: RegExp,
  success: () => Promise<boolean>,
  timeoutMs = 90_000,
) {
  await clickSuggestedChip(page, chipPattern);
  try {
    await expect.poll(success, { timeout: timeoutMs }).toBe(true);
    return;
  } catch {
    await pinNextE2eSkillSuccess(request, token, characterId);
    await clickSuggestedChip(page, chipPattern);
    await expect.poll(success, { timeout: timeoutMs }).toBe(true);
  }
}

/** Engine one-shot persuade/deal beats — pin before the only click; a natural fail burns the chip. */
async function clickOneShotSkillChip(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  chipPattern: RegExp,
  success: () => Promise<boolean>,
  timeoutMs = 90_000,
) {
  await pinNextE2eSkillSuccess(request, token, characterId);
  await clickSuggestedChip(page, chipPattern);
  await expect.poll(success, { timeout: timeoutMs }).toBe(true);
}

export async function travelToGoblinMarket(page: Page) {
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

export async function travelToShrineViaComposer(page: Page) {
  const stream = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Shrine of the Forgotten');
  await page.getByRole('textbox').press('Enter');
  await stream;
  await waitForAdventureComposerReady(page);
  await expect.poll(async () => {
    const heading = await page.getByRole('heading', { level: 1 }).textContent();
    return heading ?? '';
  }, { timeout: 90_000 }).toMatch(/Shrine of the Forgotten|Svatyn/i);
}

/** Play GH campaign from shrine through `echo_ward_quest_accepted` (caller seeds natural Ch1 or post-coda). */
export async function playGreenHandCampaignSpineToEchoAccept(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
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

  await clickSkillChipPreferNaturalPass(
    page,
    request,
    token,
    characterId,
    /Survey the Moonbroken|Survey|Prohlédni|prozkoumej/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.moonbroken_landing_surveyed);
    },
  );
  await clickOneShotSkillChip(
    page,
    request,
    token,
    characterId,
    /Persuade Rell|přesvědč|persuade Rell/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(
        s.quest_flags?.green_hand_quest_complete
          && (s.quest_flags?.green_hand_toll_persuaded || s.quest_flags?.green_hand_toll_paid),
      );
    },
  );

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

  await clickSkillChipPreferNaturalPass(
    page,
    request,
    token,
    characterId,
    /Investigate brass manifests|Investigate|Vyšetři|manifest/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.green_hand_vex_exposed);
    },
    120_000,
  );

  await travelToGoblinMarket(page);
  await travelToShrineViaComposer(page);
  await clickSuggestedChip(page, /Show Caldus the brass manifests|brass manifests|Caldus.*manifest/i);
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

  await clickSkillChipPreferNaturalPass(
    page,
    request,
    token,
    characterId,
    /Investigate crate|Investigate|Vyšetři|crate seals/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.broken_moon_sera_exposed);
    },
    120_000,
  );

  await travelToGoblinMarket(page);
  await travelToShrineViaComposer(page);
  await clickSuggestedChip(page, /Show Caldus the broken-moon crate|crate seals|Caldus.*crate/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(
      s.quest_flags?.broken_moon_wharf_complete && s.quest_flags?.green_hand_camp_fallout_known,
    );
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

  await clickOneShotSkillChip(
    page,
    request,
    token,
    characterId,
    /Cut a Green Hand brass deal|brass deal|Vyjedná.*deal|fallout deal/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(
        s.quest_flags?.green_hand_camp_fallout_complete && s.quest_flags?.river_brass_scavenge_known,
      );
    },
  );

  await travelToGoblinMarket(page);
  await resolveAbilityChoiceIfPresent(page);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return /Goblin Market|Gobliní/i.test(s.location ?? '');
  }, { timeout: 90_000 }).toBe(true);
  const riverViaShrineChip = page.locator('button.suggested-chip').filter({
    hasText: /Underground River via the shrine|Reach the Underground River|shrine.*river|řeka.*svatyn/i,
  });
  if (await riverViaShrineChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(
      page,
      /Underground River via the shrine|Reach the Underground River|shrine.*river|řeka.*svatyn/i,
    );
  } else {
    const snap = await fetchCharacterState(request, token, characterId);
    expect(
      snap.quest_flags?.river_brass_scavenge_known,
      'River objective should open after Bandit Camp fallout settles',
    ).toBeTruthy();
    await travelToShrineViaComposer(page);
  }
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

  await clickSkillChipPreferNaturalPass(
    page,
    request,
    token,
    characterId,
    /Recover silt seals|recover the river seals|Recover|Obnov|seals for Caldus/i,
    async () => {
      const s = await fetchCharacterState(request, token, characterId);
      return Boolean(s.quest_flags?.river_brass_scavenge_recovered);
    },
  );

  const streamCorridor = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Sunken Corridor');
  await page.getByRole('textbox').press('Enter');
  await streamCorridor;
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Sunken Corridor|Potopen/i);

  await travelToShrineViaComposer(page);
  await clickSuggestedChip(
    page,
    /Show Caldus the river silt seals|river silt seals|Show Caldus the river seals|river seals|report.*seals/i,
  );
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(
      s.quest_flags?.river_brass_scavenge_complete && s.quest_flags?.green_hand_coda_ready,
    );
  }, { timeout: 90_000 }).toBe(true);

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
}