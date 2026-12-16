/**
 * Thin regression anchor — shared Continue / Map / Quests nav contract.
 * Scheduled once per regression CI shard (see e2e-harness-config.mjs).
 */
import { expect, test } from '@playwright/test';
import { relativeLuminance } from '../src/telegram/colorUtils.ts';
import { assertMapNodesDoNotOverlap, openMap } from './chapter-one-e2e-helpers.ts';
import { CELLAR_HEADING } from './lib/labels.ts';
import { assertContinueMapQuestsNav, resumeAdventureAfterReload } from './lib/navigation.ts';
import { waitForAdventureComposerReady } from './lib/waits.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  setPlayLanguage,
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
    await page.screenshot({ path: testInfo.outputPath(`cellar-${width}.png`), scale: 'css' });
  }

  await campaignMap.getByRole('button', { name: /Sunken Corridor|Potopená chodba/i }).click();
  const locationSheet = page.getByRole('dialog', { name: /Sunken Corridor|Potopená chodba/i });
  await expect(locationSheet).toBeVisible();
  await expect(locationSheet).toContainText(/Available route|Dostupná cesta/i);
  await page.screenshot({ path: testInfo.outputPath('sheet-430.png'), scale: 'css' });
  await locationSheet.getByRole('button', { name: /Set out|Vydat se/i }).click();
  await expect(map).toHaveCount(0, { timeout: 15_000 });
  await waitForAdventureComposerReady(page);
  const currentLocation = page.getByTestId('play-world-location');
  await expect(currentLocation).toHaveText(/Sunken Corridor|Potopená chodba/i, { timeout: 30_000 });

  await page.reload();
  await resumeAdventureAfterReload(page);
  await expect(map).toHaveCount(0);
  await expect(currentLocation).toHaveText(/Sunken Corridor|Potopená chodba/i, { timeout: 30_000 });
  await openMap(page);
  await expect(currentNode).toHaveAccessibleName(/Sunken Corridor|Potopená chodba/i);
  for (const width of [320, 375, 390, 430]) {
    await page.setViewportSize({ width, height: 640 });
    await assertMapNodesDoNotOverlap(page);
    await page.screenshot({ path: testInfo.outputPath(`corridor-${width}.png`), scale: 'css' });
  }

  await expect(campaignMap.getByRole('button', { name: /Cellar.*Visited/i })).toHaveAccessibleDescription('Available route');
  const next = page.getByTestId('map-node-next-step');
  await expect(next).toHaveAccessibleName(/Shrine.*Next stop/i);
  await next.click();
  const shrine = page.getByRole('dialog', { name: /Shrine of the Forgotten/i });
  await shrine.getByRole('button', { name: 'Set out' }).click();
  await expect(map).toHaveCount(0);
  await expect(currentLocation).toHaveText(/Shrine of the Forgotten/i);
  await waitForAdventureComposerReady(page);

  // The return trip is two edges. Inspecting its first leg cannot spend a turn.
  await setPlayLanguage(page, 'cs');
  await openMap(page);
  await expect(currentNode).toHaveAccessibleName(/Svatyně zapomenutých.*Jsi tady/i);
  for (const width of [320, 375, 390, 430]) {
    await page.setViewportSize({ width, height: width === 320 ? 568 : 812 });
    await assertMapNodesDoNotOverlap(page);
    await page.screenshot({ path: testInfo.outputPath(`shrine-${width}.png`), scale: 'css' });
  }
  const objective = map.getByTestId('map-still-open-objective');
  await expect(objective).toContainText('Tady můžeš pokračovat v úkolu.');
  const colors = await map.getByTestId('map-resume-card').evaluate(card => {
    const context = document.createElement('canvas').getContext('2d')!;
    const toHex = (color: string) => {
      context.fillStyle = color;
      return context.fillStyle;
    };
    return [
      toHex(getComputedStyle(card).backgroundColor),
      ...Array.from(card.querySelectorAll('h2, .eyebrow, .map-quest-context, .map-quest-objective-label'),
        label => toHex(getComputedStyle(label).color)),
    ];
  });
  const [stone, ...inks] = colors.map(color => relativeLuminance(color)!);
  for (const ink of inks) {
    expect((ink + 0.05) / (stone + 0.05), 'readable location and objective on the dark map footer').toBeGreaterThanOrEqual(4.5);
  }
  await campaignMap.getByRole('button', { name: /Komnata ozvěn.*Zamčená cesta/i }).click();
  const gate = page.getByRole('dialog', { name: /Komnata ozvěn/i });
  await expect(gate).toContainText('Zamčeno — nejdřív dokonči úkol se zvonem u svatyně.');
  await expect(gate.getByRole('button', { name: /Vydat se|Další zastávka/i })).toHaveCount(0);
  await page.screenshot({ path: testInfo.outputPath('sheet-locked.png'), scale: 'css' });
  await gate.getByRole('button', { name: /Zavřít/i }).click();
  await expect(gate).toHaveCount(0);

  await campaignMap.getByRole('button', { name: /Šeptající sklep.*Navštíveno/i }).click();
  const cellar = page.getByRole('dialog', { name: /Šeptající sklep/i });
  await expect(cellar.getByRole('button', { name: 'Vydat se' })).toHaveCount(0);
  const firstLeg = cellar.getByRole('button', { name: /Další zastávka.*Potopená chodba/i });
  await expect(firstLeg).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('sheet-route.png'), scale: 'css' });
  await firstLeg.click();
  await expect(cellar).toHaveCount(0);
  await expect(currentNode).toHaveAccessibleName(/Svatyně zapomenutých.*Jsi tady/i);
  await expect(locationSheet).toContainText('Dostupná cesta');
  await locationSheet.getByRole('button', { name: 'Vydat se' }).click();
  await expect(map).toHaveCount(0);
  await expect(currentLocation).toHaveText(/Potopená chodba/i);
});
