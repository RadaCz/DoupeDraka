import { expect, test } from '@playwright/test';
import {
  backToAdventure,
  fetchCharacterEvents,
  fetchCharacterState,
  mapTravelTo,
  openMap,
  waitForActionRound,
  waitForQuestFlag,
  apiTelegramToken,
} from './chapter-one-e2e-helpers.ts';
import { completeWizardFighter, mockTelegramWebApp, signedTelegramInitData } from './telegram.ts';

/** DM-1: bell quest segment using natural-language composer input (no quest chips). */
test.describe.configure({ mode: 'serial' });
test.setTimeout(180_000);

async function submitNatural(page: import('@playwright/test').Page, text: string) {
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  await composer.fill(text);
  await page.getByRole('button', { name: /send action|odeslat akci/i }).click();
  await waitForActionRound(page);
}

test('natural language: Caldus bell quest through Nib acquisition', async ({ page, request }, testInfo) => {
  const telegramId = 756_000_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, 'NL Bell Quest');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await openMap(page);
  await mapTravelTo(page, /Sunken Corridor|Potopen/i);
  await backToAdventure(page);
  await submitNatural(page, 'Prohlédnu si mosazný žeton v bahně.');
  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.disc_clue_sunken_corridor).toBe(true);
  await openMap(page);
  await mapTravelTo(page, /Shrine|Forgotten|Svatyn/i);
  await backToAdventure(page);

  await submitNatural(page, 'listen for movement');
  const journal = page.getByRole('log', { name: /adventure journal|deník dobrodružství/i });
  await expect(journal).toContainText(/listen|movement|roleplay|You try/i, { timeout: 30_000 });
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_quest_accepted).toBeFalsy();

  await submitNatural(page, 'promluvím s Caldusem o ukradeném chrámovém zvonu');
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_accepted');

  await openMap(page);
  await mapTravelTo(page, /Goblin Market|Gobliní trh/i);
  await backToAdventure(page);

  await submitNatural(page, 'zeptám se Niba na chrámový zvon');
  state = await fetchCharacterState(request, token, characterId!);
  const firstApproachFailed = Boolean(state.quest_flags?.nib_bell_persuasion_failed);
  expect(state.quest_flags?.bell_acquired || firstApproachFailed).toBe(true);
  const firstApproach = (await fetchCharacterEvents(request, token, characterId!, 12))
    .slice().reverse().find(row => /Persuasion check:/i.test(row.result));
  expect(firstApproach?.result).toMatch(/Persuasion check:.*vs DC 12 — (success|failure)/i);
  if (firstApproachFailed) {
    expect(state.quest_flags?.bell_acquired).toBeFalsy();
    await submitNatural(page, 'Předložím Nibovi mosazný žeton s rozlomeným měsícem.');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.corridor_brass_moon_pressed_on_nib).toBe(true);
    await submitNatural(page, 'Požádám Niba o chrámový zvon.');
    await waitForQuestFlag(request, token, characterId!, 'bell_acquired');
  }

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bell_acquired || state.quest_flags?.bell_found).toBeTruthy();
  expect(state.inventory?.some((item: string) => /bell|zvon/i.test(item))).toBeTruthy();

  await openMap(page);
  await mapTravelTo(page, /Shrine|Forgotten|Svatyn/i);
  await backToAdventure(page);
  await submitNatural(page, 'vrátím chrámový zvon Caldusovi');
  await waitForQuestFlag(request, token, characterId!, 'bell_quest_complete');
});
