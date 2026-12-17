/**
 * Echo Ward campaign UI playpass (post–Green Hand close).
 * Chips + composer: accept at shrine → Forgotten Crypt → Detect Magic study.
 * Seed only for campaign entry; actions are real Mini App posts.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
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
  const chip = page.locator('button.suggested-chip').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 45_000 });
  const stream = playStreamResponse(page);
  await chip.first().click();
  await stream;
  await waitForAdventureComposerReady(page);
}

test('Echo Ward: accept → crypt → Detect Magic study via UI', async ({ page, request }, testInfo) => {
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

  // Echo Ward graph hops via scene-package chips (shrine → corridor → river → crypt).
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
  await waitForAdventureComposerReady(page);

  const detectChip = page.locator('button.suggested-chip').filter({
    hasText: /Detect Magic|Odhal.*magi|study the Echo|prostuduj.*Echo/i,
  });
  if (await detectChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Detect Magic|Odhal.*magi|study the Echo|prostuduj.*Echo/i);
  } else {
    const streamCast = playStreamResponse(page);
    await page.getByRole('textbox').fill('cast Detect Magic');
    await page.getByRole('textbox').press('Enter');
    await streamCast;
    await waitForAdventureComposerReady(page);
  }

  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.echo_ward_studied);
  }, { timeout: 90_000 }).toBe(true);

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
});
