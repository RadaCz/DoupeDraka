/**
 * Cold playpass: `echo-fight-payoff` seed only (no GH marathon).
 * Steel echo resolution + Quest chronicle muted brass lead.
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

test('Echo fight payoff: seed → steel stakes → Quest chronicle brass lead', async ({ page, request }, testInfo) => {
  test.setTimeout(180_000);
  const telegramId = E2E_TELEGRAM_ID.echoFightConsequence + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardWizardCaster(page, 'Echo Fight Chronicle');

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/echo-fight-payoff`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.echo_ward_fought).toBeTruthy();

  await openQuestsFromNav(page);
  await expect(page.getByTestId('quest-resume-echo')).toBeVisible({ timeout: 30_000 });
  await expect(page.getByTestId('quest-resume-echo')).toContainText(/shattered|steel|blade-work/i);
  await expect(page.getByRole('heading', { name: /Muted brass dust/i })).toBeVisible({
    timeout: 30_000,
  });
  await expect(page.getByText(/Stealth advantage/i).first()).toBeVisible();
  await expect(page.getByText(/muted brass dust in your pack still buys/i).first()).toBeVisible();
  await expect(page.getByText(/broke the Echo Ward haunt in steel/i).first()).toBeVisible();
});