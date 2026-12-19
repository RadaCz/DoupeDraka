/**
 * Cold playpass: `echo-silence-payoff` seed only (no GH marathon).
 * Mute echo resolution + Quest chronicle muted brass lead.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import { openQuestsFromNav } from './lib/navigation.ts';
import {
  apiTelegramToken,
  completeWizardWizardCaster,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

test('Echo silence payoff: seed → mute stakes → Quest chronicle brass lead', async ({ page, request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.echoSilenceConsequence + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Echo Silence Chronicle');

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/echo-silence-payoff`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_silenced).toBeTruthy();

  await openQuestsFromNav(page);
  await expect(page.getByTestId('quest-resume-echo')).toBeVisible({ timeout: 30_000 });
  await expect(page.getByTestId('quest-resume-echo')).toContainText(/silenced|went dark|missing warning/i);
  await expect(page.getByRole('heading', { name: /Muted brass dust/i })).toBeVisible({
    timeout: 30_000,
  });
  await expect(page.getByText(/must not echo/i).first()).toBeVisible();
  await expect(page.getByText(/crypt warning is gone/i).first()).toBeVisible();
  await expect(page.getByText(/silenced the Echo Ward/i).first()).toBeVisible();
});