/**
 * Green Hand adventure UI playpass (post–Chapter One coda seed).
 * Chips + composer: evidence-first GH spine (persuade → manifests → seals → deals) →
 * Echo accept → crypt bind → Mara pier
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
import { playGreenHandCampaignSpineToEchoAccept } from './campaign-ch1-green-hand-spine-ui-helpers.ts';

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

  await playGreenHandCampaignSpineToEchoAccept(page, request, token, characterId);

  const ghDone = await fetchCharacterState(request, token, characterId);
  expect(ghDone.quest_flags?.echo_ward_quest_accepted).toBeTruthy();
  expect(ghDone.quest_flags?.green_hand_toll_persuaded || ghDone.quest_flags?.green_hand_vex_exposed).toBeTruthy();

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
