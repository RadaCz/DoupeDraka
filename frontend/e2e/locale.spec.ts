import { expect, test } from '@playwright/test';
import {
  CELLAR_HEADING,
  completeWizardFighter,
  mockTelegramWebApp,
  setPlayLanguage,
  signedTelegramInitData,
} from './telegram.ts';

test('switches to Czech UI and patches narration language', async ({ page }, testInfo) => {
  const telegramId = 720_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  const settingsPatches: Array<Record<string, unknown>> = [];
  page.on('request', request => {
    if (request.url().includes('/settings') && request.method() === 'PATCH') {
      settingsPatches.push(request.postDataJSON() as Record<string, unknown>);
    }
  });

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await expect(page.getByRole('heading', { name: /adventure awaits/i })).toBeVisible({ timeout: 20_000 });
  await completeWizardFighter(page, 'Locale E2E');
  await setPlayLanguage(page, 'cs');
  await expect.poll(() => settingsPatches.some(patch => patch.language === 'cs')).toBeTruthy();
  await expect(page.getByRole('heading', { name: CELLAR_HEADING })).toBeVisible();
});
