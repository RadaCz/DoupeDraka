/**
 * Campaign Ch1-entry segment — engine-natural Chapter One closure (not post-coda seed)
 * then Mini App Green Hand accept + landing toll via chips.
 *
 * Mirrors pytest `test_natural_chapter_one_bridge_to_echo_silence` entry spine;
 * stops after first paid campaign beat to keep CI budget reasonable.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterState,
  refreshAdventureUiAfterFixtureMutation,
} from './chapter-one-e2e-helpers.ts';
import { clickSuggestedChip } from './echo-ward-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_API_BASE, E2E_TELEGRAM_ID } from './test-config.ts';

const HERO_NAME = 'Pilgrim';

test('Ch1 natural closure: UI Green Hand accept and landing toll (no post-coda seed)', async ({
  page,
  request,
}, testInfo) => {
  test.setTimeout(360_000);
  const telegramId = E2E_TELEGRAM_ID.campaignCh1Entry + testInfo.workerIndex;
  let token = await apiTelegramToken(request, signedTelegramInitData(telegramId));

  await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  await page.goto('/');
  await completeCharacterWizard(page, {
    name: HERO_NAME,
    race: 'Human',
    characterClass: 'Rogue',
    background: 'Criminal',
  });

  const createResponse = await request.get(`${E2E_API_BASE}/characters`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const characters = (await createResponse.json()) as Array<{ id: string }>;
  const characterId = characters[0]?.id;
  expect(characterId).toBeTruthy();

  const seed = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/chapter-one-natural-closure?character_class=rogue&seed=2`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(seed.ok(), await seed.text()).toBeTruthy();

  await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId, {
    expectLocation: /Shrine of the Forgotten|Svatyn/i,
  });
  await page.setViewportSize({ width: 375, height: 667 });
  await waitForAdventureComposerReady(page);

  const atShrine = await fetchCharacterState(request, token, characterId);
  expect(atShrine.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(atShrine.quest_flags?.caldus_warden_victory_reported).toBeTruthy();
  expect(atShrine.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
  expect(atShrine.quest_flags?.green_hand_quest_accepted).toBeFalsy();

  await clickSuggestedChip(page, /Ask Caldus about the Green Hand|Zelen(é|e) ruk|green hand toll/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_quest_accepted);
  }, { timeout: 90_000 }).toBe(true);

  const streamMarket = playStreamResponse(page);
  await page.getByRole('textbox').fill('travel to The Goblin Market');
  await page.getByRole('textbox').press('Enter');
  await streamMarket;
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Goblin Market/i);

  await clickSuggestedChip(page, /Moonbroken Landing|Přístavišt/i);
  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return s.location ?? '';
  }, { timeout: 90_000 }).toMatch(/Moonbroken Landing|Přístavišt/i);

  const payChip = page.locator('button.suggested-chip').filter({
    hasText: /Pay the Green Hand toll|Zapla.*mýt|toll \(8/i,
  });
  if (await payChip.first().isVisible().catch(() => false)) {
    await clickSuggestedChip(page, /Pay the Green Hand toll|Zapla.*mýt|toll \(8/i);
  } else {
    const streamPay = playStreamResponse(page);
    await page.getByRole('textbox').fill('pay the green hand toll');
    await page.getByRole('textbox').press('Enter');
    await streamPay;
    await waitForAdventureComposerReady(page);
  }

  await expect.poll(async () => {
    const s = await fetchCharacterState(request, token, characterId);
    return Boolean(s.quest_flags?.green_hand_toll_paid && s.quest_flags?.green_hand_quest_complete);
  }, { timeout: 90_000 }).toBe(true);

  const done = await fetchCharacterState(request, token, characterId);
  expect(done.quest_flags?.green_hand_quest_accepted).toBeTruthy();
  expect(done.quest_flags?.chapter_one_complete).toBeTruthy();
  expect(done.quest_flags?.e2e_natural_chapter_closure).toBeTruthy();
});