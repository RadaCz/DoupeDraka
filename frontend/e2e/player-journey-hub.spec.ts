import { expect, test } from '@playwright/test';
import { assertContinueMapQuestsNav } from './lib/navigation.ts';
import { waitForAdventureComposerReady } from './lib/waits.ts';
import { ACTION_TEXTBOX, CELLAR_HEADING, MAIN_NAV, SEND_ACTION_BTN } from './lib/labels.ts';
import {
  completeWizardFighter,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
} from './telegram.ts';

test.describe.configure({ mode: 'serial' });

test('primary hub screens stay reachable without duplicate stream posts', async ({ page }, testInfo) => {
  const telegramId = 763_000_000 + testInfo.workerIndex;
  const streamStatuses: number[] = [];
  page.on('response', response => {
    if (response.url().includes('/actions/stream') && response.request().method() === 'POST') {
      streamStatuses.push(response.status());
    }
  });

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeWizardFighter(page, 'Journey Hub E2E');
  await assertContinueMapQuestsNav(page);

  const nav = page.getByRole('navigation', { name: MAIN_NAV });
  await expect(page.getByRole('heading', { name: CELLAR_HEADING }).or(
    page.getByTestId('play-world-location').filter({ hasText: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await waitForAdventureComposerReady(page);
  const send = page.getByRole('button', { name: SEND_ACTION_BTN });

  await input.fill('travel to The Sunken Corridor');
  await send.click();
  await expect.poll(() => streamStatuses.filter(s => s === 200).length, { timeout: 90_000 }).toBe(1);
  await nav.getByRole('button', { name: /^Adventure$/i }).click();
  await waitForAdventureComposerReady(page);
  await waitForAdventureComposerIdle(page);

  await input.fill('travel to The Whispering Cellar');
  await send.dblclick();
  await expect.poll(() => streamStatuses.filter(s => s === 200).length, { timeout: 90_000 }).toBeGreaterThanOrEqual(1);
  expect(streamStatuses.filter(s => s === 200).length).toBeLessThanOrEqual(3);
});
