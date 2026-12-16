import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  syncCombatOrAdventurePlay,
} from './chapter-one-e2e-helpers.ts';
import {
  apiTelegramToken,
  HOME_HEADING,
  playStreamResponse,
  signedTelegramInitData,
  mockTelegramWebApp,
  waitForGameScreenIdle,
  waitForAdventureComposerReady,
  waitForAdventureComposerIdle,
  CELLAR_HEADING,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';
import {
  clickOverviewResume,
} from './chapter-one-complete-ui-helpers.ts';

const API = 'http://127.0.0.1:8001';

test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

async function clickChip(page: import('@playwright/test').Page, pattern: RegExp) {
  const chip = page.locator('.suggested-actions-row button').filter({ hasText: pattern });
  await expect(chip.first()).toBeVisible({ timeout: 25_000 });
  const stream = playStreamResponse(page);
  await chip.first().click();
  await stream;
  await waitForAdventureComposerIdle(page);
}

test('cellar survey discovers panel then exposes panel actions', async ({ page, request }, testInfo) => {
  const telegramId = E2E_TELEGRAM_ID.classIdentity + 77_500 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId, { language_code: 'cs' });
  await mockTelegramWebApp(page, initData);
  await page.addInitScript(() => localStorage.setItem('app_locale', 'cs'));
  const token = await apiTelegramToken(request, initData);
  const response = await request.post(`${API}/characters`, {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    data: {
      name: 'Discovery Loop',
      race: 'human',
      character_class: 'fighter',
      abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 8 },
    },
  });
  const fighter = (await response.json()) as { id: string };
  await page.goto('/');
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 25_000 });
  await clickOverviewResume(page);
  await waitForGameScreenIdle(page);
  const characterId = fighter.id;

  await expect(page.getByTestId('play-world-location')).toHaveText(CELLAR_HEADING, { timeout: 25_000 });
  await expect(page.getByTestId('adventure-scene-context')).toBeVisible();
  await waitForAdventureComposerReady(page);
  await syncCombatOrAdventurePlay(page);

  await clickChip(page, /Prohlédnout kamennou desku/i);
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId!);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  // Discovery must leave a real DM beat (peek mounts once events exist).
  await expect(page.getByTestId('play-story-peek')).toBeVisible({ timeout: 20_000 });
  await expect(page.getByTestId('play-story-peek').locator('.journal-action').last()).toContainText('Prohlédnout kamennou desku');
  await expect(page.getByRole('log', { name: /adventure journal|deník dobrodružství|dobrodru/i })).toBeVisible();

  await syncCombatOrAdventurePlay(page);
  const panelChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Vynutit otevření|Force the stone panel|panel mechanism|mechanism/i,
  });
  await expect(panelChip.first()).toBeVisible({ timeout: 20_000 });
});
