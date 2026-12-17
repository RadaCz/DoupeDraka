/**
 * Cold playpass: `echo-charm-payoff` seed only (no GH marathon).
 * Pilgrim charm chain + Quest chronicle lead after bind payoff.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import { assertEchoWarningCharmResiduePayoff } from './echo-ward-ui-helpers.ts';
import { openQuestsFromNav } from './lib/navigation.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Echo charm payoff: seed → pilgrim chain → Quest chronicle', async ({ page, request }, testInfo) => {
  test.setTimeout(360_000);
  const telegramId = E2E_TELEGRAM_ID.echoCharmConsequence + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Echo Charm UI');

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/echo-charm-payoff`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  await assertEchoWarningCharmResiduePayoff(page, request, token, characterId);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.mara_pilgrim_pier_tip).toBeTruthy();

  await openQuestsFromNav(page);
  await expect(page.getByRole('heading', { name: /Pilgrim warning chain/i })).toBeVisible({
    timeout: 30_000,
  });
  await expect(page.getByText(/quieter ferry chalk/i).first()).toBeVisible();
});