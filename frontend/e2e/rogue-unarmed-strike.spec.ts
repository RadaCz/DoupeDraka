/**
 * Human rogue sheathes the shortsword, then swings in a cellar fight.
 * The turn outcome names the unarmed strike. Reload keeps her hands empty.
 * Auth and character reads only. Playwright ≠ Telegram WebView.
 */
import { expect, test, type Page } from '@playwright/test';
import { fetchCharacterState, syncPlayScreen } from './chapter-one-e2e-helpers.ts';
import { dismissTurnMomentIfPresent, submitAdventureAction } from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ROGUE_NAME = 'Kitt';

type GearRow = { name?: string; equipped_slot?: string | null };

function wornWeapon(state: { item_instances?: GearRow[] }): string | null {
  const row = (state.item_instances ?? []).find(entry => entry.equipped_slot === 'weapon');
  return row?.name ?? null;
}

async function clickStream(page: Page, target: ReturnType<Page['locator']>) {
  const stream = playStreamResponse(page);
  await target.click();
  await stream;
}

test('Sheathed rogue swing names the unarmed strike, and reload keeps empty hands', async ({ page, request }) => {
  test.setTimeout(180_000);
  const initData = signedTelegramInitData(E2E_TELEGRAM_ID.rogueUnarmed);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: ROGUE_NAME,
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });
  await waitForAdventureComposerReady(page);

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await submitAdventureAction(page, 'sheathe the shortsword');
  let state = await fetchCharacterState(request, token, characterId!) as Awaited<ReturnType<typeof fetchCharacterState>> & {
    item_instances?: GearRow[];
  };
  expect(state.quest_flags?.weapon_sheathed).toBe(true);
  expect(wornWeapon(state)).toBeNull();

  for (let attempt = 0; attempt < 30 && !state.in_combat; attempt += 1) {
    await submitAdventureAction(page, 'look around');
    state = await fetchCharacterState(request, token, characterId!) as typeof state;
    if (state.in_combat) break;
    await waitForAdventureComposerIdle(page);
  }
  expect(state.in_combat, 'Expected a cellar encounter so the empty-handed swing can land').toBeTruthy();
  await syncPlayScreen(page);
  await dismissTurnMomentIfPresent(page);

  const attack = () => page.getByRole('button', { name: /^Attack\b|^Útok\b/i });
  const advance = page.getByRole('button', { name: /^Advance\b|^Postup\b/i });
  const sprint = page.getByRole('button', { name: /^Sprint\b/i });
  const endTurn = page.getByRole('button', { name: /^End turn\b|^Konec tahu\b/i });
  for (let step = 0; step < 12 && !(await attack().isEnabled({ timeout: 1_000 }).catch(() => false)); step += 1) {
    if (await advance.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      await clickStream(page, advance);
    } else if (await sprint.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      await clickStream(page, sprint);
    } else if (await endTurn.isEnabled({ timeout: 1_000 }).catch(() => false)) {
      await clickStream(page, endTurn);
      await dismissTurnMomentIfPresent(page);
    }
    await syncPlayScreen(page);
  }
  await expect(attack()).toBeEnabled({ timeout: 15_000 });
  await clickStream(page, attack());
  await syncPlayScreen(page);
  await expect(page.getByRole('region', { name: /Latest combat beat|Poslední bojový moment/i })).toContainText(
    /unarmed strike/i,
    { timeout: 15_000 },
  );

  const swung = await fetchCharacterState(request, token, characterId!) as typeof state;
  expect(swung.quest_flags?.weapon_sheathed).toBe(true);
  expect(wornWeapon(swung)).toBeNull();

  await page.reload();
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  await expect(continueBtn).toBeVisible({ timeout: 20_000 });
  await continueBtn.click();
  await syncPlayScreen(page);
  const kept = await fetchCharacterState(request, await apiTelegramToken(request, initData), characterId!) as typeof state;
  expect(kept.name).toBe(ROGUE_NAME);
  expect(kept.quest_flags?.weapon_sheathed).toBe(true);
  expect(wornWeapon(kept)).toBeNull();
});
