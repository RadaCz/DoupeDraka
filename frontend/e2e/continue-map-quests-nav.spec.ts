/**
 * Thin regression anchor — shared Continue / Map / Quests nav contract.
 * Scheduled once per regression CI shard (see e2e-harness-config.mjs).
 */
import { expect, test } from '@playwright/test';
import { assertMapNodesDoNotOverlap, openMap } from './chapter-one-e2e-helpers.ts';
import { CELLAR_HEADING } from './lib/labels.ts';
import { assertContinueMapQuestsNav, resumeAdventureAfterReload } from './lib/navigation.ts';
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

  await openMap(page);
  const map = page.getByTestId('map-fantasy-screen');
  const campaignMap = page.getByRole('region', { name: /Campaign map|Mapa kampaně/i });
  const currentNode = page.getByTestId('map-node-current');
  await expect(map.getByTestId('map-orientation')).toContainText(CELLAR_HEADING);
  for (const width of [320, 375, 390, 430]) {
    await page.setViewportSize({ width, height: 640 });
    await expect(campaignMap).toBeInViewport({ ratio: 0.95 });
    await expect(currentNode).toBeInViewport();
    await assertMapNodesDoNotOverlap(page);
  }

  await page.getByRole('button', { name: /Sunken Corridor|Potopená chodba/i }).first().click();
  const locationSheet = page.getByRole('dialog', { name: /Sunken Corridor|Potopená chodba/i });
  await expect(locationSheet).toBeVisible();
  await expect(locationSheet).toContainText(/Available route|Dostupná cesta/i);
  await locationSheet.getByRole('button', { name: /Set out|Vydat se/i }).click();
  await expect(map).toHaveCount(0, { timeout: 15_000 });
  await waitForAdventureComposerReady(page);
  const currentLocation = page.getByTestId('play-world-location');
  await expect(currentLocation).toHaveText(/Sunken Corridor|Potopená chodba/i, { timeout: 30_000 });

  await page.reload();
  await resumeAdventureAfterReload(page);
  await expect(map).toHaveCount(0);
  await expect(currentLocation).toHaveText(/Sunken Corridor|Potopená chodba/i, { timeout: 30_000 });
});
