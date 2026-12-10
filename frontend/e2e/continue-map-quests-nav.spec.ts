/**
 * Thin regression anchor — shared Continue / Map / Quests nav contract.
 * Scheduled once per regression CI shard (see e2e-harness-config.mjs).
 */
import { expect, test } from '@playwright/test';
import { CELLAR_HEADING } from './lib/labels.ts';
import { assertContinueMapQuestsNav } from './lib/navigation.ts';
import { waitForAdventureComposerReady } from './lib/waits.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(120_000);

test('after create, Overview Continue plus Map and Quests replace prior screen', async ({ page }, testInfo) => {
  const telegramId = 765_100_000 + testInfo.workerIndex;
  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardFighter(page, 'Nav Integrity');

  await expect(page.getByTestId('play-world-location')).toHaveText(CELLAR_HEADING, { timeout: 20_000 });
  await waitForAdventureComposerReady(page);
  await assertContinueMapQuestsNav(page);
  await waitForAdventureComposerReady(page);
});