import { expect, test } from '@playwright/test';
import { completeWizardFighter, mockTelegramWebApp, signedTelegramInitData } from './telegram.ts';

test.describe('visual baseline (optional QA)', () => {
  test('hub and wizard layout', async ({ page }, testInfo) => {
    test.setTimeout(180_000);
    const telegramId = 710_000_000 + testInfo.workerIndex;
    await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
    await page.goto('/');
    await expect(page.getByRole('heading', { name: /adventure awaits|dobrodružství čeká/i })).toBeVisible({
      timeout: 20_000,
    });
    await page.screenshot({ path: testInfo.outputPath('hub.png'), fullPage: true });

    await page.getByRole('button', { name: /create your character|vytvořit postavu/i }).click();
    await expect(page.getByRole('heading', { name: /how do you want to begin|jak chceš začít/i })).toBeVisible();
    await page.screenshot({ path: testInfo.outputPath('wizard-path.png'), fullPage: true });

    await completeWizardFighter(page, 'Visual QA');
    await expect(page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i })).toBeVisible({
      timeout: 20_000,
    });
    await page.screenshot({ path: testInfo.outputPath('adventure.png'), fullPage: true });
  });
});
