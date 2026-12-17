/**
 * Cleric Echo Ward bind UI — class-distinct ritual spells + deterministic crypt disarm.
 * Narrow scope: echo-ward-offered seed → accept → crypt → Detect Magic study →
 * Guidance + pinned disarm → bind → inventory/reload. Playwright ≠ Telegram WebView.
 * Name must stay Heloise.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
  resolveAbilityChoiceIfPresent,
} from './chapter-one-e2e-helpers.ts';
import {
  assertEchoWarningCharmInInventoryUi,
  bindEchoWardPreserveWarning,
  clickSuggestedChip,
  countInventoryItem,
  disarmEchoGlyphTrap,
  pinNextE2eSkillSuccess,
  travelEchoWardGraphToCrypt,
} from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardCleric,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const CLERIC_NAME = 'Heloise';

test('Cleric Echo Ward: accept → crypt → bind with Guidance disarm (no shadow flake)', async ({
  page,
  request,
}, testInfo) => {
  test.setTimeout(360_000);
  const telegramId = E2E_TELEGRAM_ID.clericEchoWardBind + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardCleric(page, CLERIC_NAME);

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

  const seeded = await fetchCharacterState(request, token, characterId);
  expect(seeded.character_class?.toLowerCase()).toBe('cleric');
  expect((seeded.prepared_spells ?? []).some(s => /Detect Magic|Guidance/i.test(s))).toBeTruthy();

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
  expect(done.quest_flags?.echo_ward_bound || done.quest_flags?.echo_ward_complete).toBeTruthy();
  expect(countInventoryItem(done.inventory, 'Echo warning charm')).toBeGreaterThanOrEqual(1);
  expect(done.quest_flags?.echo_ward_trap_triggered).toBeFalsy();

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
});