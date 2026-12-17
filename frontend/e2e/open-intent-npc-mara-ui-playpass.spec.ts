/**
 * Open Intent Phase 3 — Mara talk via real Mini App composer UI.
 * Wizard → cellar panel → corridor travel (player chips/composer), then natural CS/EN
 * talk. No mara_warned seeding; no API travel that substitutes for the talk outcome.
 */
import { expect, test, type Page, type Response } from '@playwright/test';
import {
  clickOverviewResume,
  completeCellarPanelViaUi,
} from './chapter-one-complete-ui-helpers.ts';
import {
  expandAdventureSceneContext,
  fetchCharacterEvents,
  fetchCharacterState,
  type CharacterSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  ACTION_TEXTBOX,
  CELLAR_HEADING,
  HOME_HEADING,
  SEND_ACTION_BTN,
  apiTelegramToken,
  completeWizardFighter,
  mockTelegramWebApp,
  playStreamResponse,
  signedTelegramInitData,
  setPlayLanguage,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { ADVENTURE_JOURNAL } from './lib/labels.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(420_000);
const PLAY_ACTION_RESPONSE_TIMEOUT_MS = 30_000;

type StreamPayload = Record<string, unknown>;

type CharacterWithScene = CharacterSnapshot & {
  scene_package?: {
    npcs_present?: Array<{ npc_id?: string; display_name?: string; talk_available?: boolean }>;
    interactions?: Array<{ interaction_id?: string }>;
  } | null;
};

/** Mobile chapter-one scrolls in `.play-chapter-main`, not the inner journal log. */
async function scrollLatestNarrationIntoChapterMain(page: Page) {
  await page.locator('.play-chapter-main').evaluate((main) => {
    if (!(main instanceof HTMLElement)) return;
    const beat = main.querySelector('.journal-beat:last-child .journal-narration');
    if (!(beat instanceof HTMLElement)) return;
    const viewTop = main.getBoundingClientRect().top;
    const viewBottom = viewTop + main.clientHeight;
    const prose = beat.querySelector(':scope > p');
    const target = prose instanceof HTMLElement ? prose : beat;
    const box = target.getBoundingClientRect();
    if (box.bottom > viewBottom) main.scrollTop += box.bottom - viewBottom + 40;
    else if (box.top < viewTop) main.scrollTop += box.top - viewTop;
  });
}

function parseStreamResolution(body: string): StreamPayload {
  const chunks: StreamPayload[] = [];
  for (const line of body.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed.startsWith('data:')) continue;
    const raw = trimmed.slice(5).trim();
    if (!raw || raw === '[DONE]') continue;
    try {
      chunks.push(JSON.parse(raw) as StreamPayload);
    } catch {
      /* ignore partial SSE */
    }
  }
  for (let i = chunks.length - 1; i >= 0; i -= 1) {
    const row = chunks[i];
    if (row.resolution || row.character || row.events) return row;
  }
  return chunks[chunks.length - 1] || {};
}

async function sendComposer(
  page: Page,
  text: string,
): Promise<{ response: Response; payload: StreamPayload }> {
  const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  await expect(input).toBeEnabled();
  await input.fill(text);
  const pending = playStreamResponse(page, PLAY_ACTION_RESPONSE_TIMEOUT_MS);
  await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  const response = await pending;
  const body = await response.text();
  await waitForAdventureComposerIdle(page);
  return { response, payload: parseStreamResolution(body) };
}

async function reachSunkenCorridorViaPlay(
  page: Page,
  request: Parameters<typeof fetchCharacterState>[0],
  token: string,
  characterId: string,
) {
  await expect(page.getByTestId('play-world-location').or(
    page.getByRole('heading', { name: CELLAR_HEADING }),
  ).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const inspectChip = page.locator('[data-interaction-id="cellar.inspect_panel"]');
  await expect(inspectChip).toBeVisible({ timeout: 15_000 });
  const streamInspect = playStreamResponse(page, PLAY_ACTION_RESPONSE_TIMEOUT_MS);
  await inspectChip.click();
  await streamInspect;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.cellar_panel_marked);
  }, { timeout: 30_000 }).toBe(true);

  await completeCellarPanelViaUi(page, request, token, characterId, 'cellar.panel_force');
  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId);
    return Boolean(next.quest_flags?.cellar_panel_opened);
  }, { timeout: 45_000 }).toBe(true);

  const corridorChip = page.locator('[data-interaction-id="cellar.passage_to_corridor"]').or(
    page.getByRole('button', { name: /Travel to The Sunken Corridor|Cesta do Potopen/i }),
  );
  await expect(corridorChip.first()).toBeVisible({ timeout: 20_000 });
  const streamTravel = playStreamResponse(page, PLAY_ACTION_RESPONSE_TIMEOUT_MS);
  await corridorChip.first().click();
  await streamTravel;
  await waitForAdventureComposerIdle(page);

  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId);
    return next.location;
  }, { timeout: 30_000 }).toMatch(/Sunken Corridor|Potopen/i);
}

function maraPresent(state: CharacterWithScene): boolean {
  const npcs = state.scene_package?.npcs_present || [];
  return npcs.some(npc => String(npc.npc_id || '').toLowerCase() === 'mara');
}

test('Phase 3 UI: Mara CS/EN composer talk + clarify + reload', async ({ page, request }, testInfo) => {
  const telegramId = 784_100_000 + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  await mockTelegramWebApp(page, initData);
  await page.goto('/');

  await completeWizardFighter(page, 'Mara P3 UI');
  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  const token = await apiTelegramToken(request, initData);

  await reachSunkenCorridorViaPlay(page, request, token, characterId!);

  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Sunken Corridor|Potopená chodba|Potopen/i,
  }).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  let state = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  expect(maraPresent(state)).toBeTruthy();
  expect(state.quest_flags?.mara_warned).toBeFalsy();
  expect(
    (state.scene_package?.interactions || []).some(row => row.interaction_id === 'corridor.talk_mara'),
  ).toBeTruthy();

  await expandAdventureSceneContext(page);
  await expect(page.getByTestId('adventure-scene-context')).toContainText(/Mara/i, { timeout: 10_000 });

  // Discover the prints through the real composer before asking Mara about them.
  const { payload: tracksPayload } = await sendComposer(page, 'Prohlédnu si mokré stopy.');
  const tracksResolution = (tracksPayload.resolution || {}) as Record<string, unknown>;
  expect(tracksResolution.interaction_id).toBe('corridor.inspect_tracks');
  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return Boolean(next.quest_flags?.disc_track_sunken_corridor);
  }, { timeout: 30_000 }).toBe(true);

  // Absent NPC: Caldus is not in the corridor — clarify, no quest mutation.
  const beforeAbsent = await fetchCharacterState(request, token, characterId!);
  const { payload: absentPayload } = await sendComposer(page, 'Ask Caldus about the bell');
  const absentRes = (absentPayload.resolution || {}) as Record<string, unknown>;
  expect(
    String(absentRes.dm_interpretation || absentRes.status || '').toLowerCase(),
  ).toMatch(/clarif|reject|need/);
  const afterAbsent = await fetchCharacterState(request, token, characterId!);
  expect(afterAbsent.quest_flags?.mara_warned).toBeFalsy();
  expect(afterAbsent.quest_flags?.bell_quest_accepted).toBeFalsy();
  expect(afterAbsent.quest_flags).toEqual(beforeAbsent.quest_flags);

  // Ambiguous Mara ask — clarification must not mutate.
  const beforeAmbiguous = await fetchCharacterState(request, token, characterId!);
  const { payload: ambiguousPayload } = await sendComposer(page, 'Something with Mara');
  const ambiguousRes = (ambiguousPayload.resolution || {}) as Record<string, unknown>;
  expect(String(ambiguousRes.dm_interpretation || '').toLowerCase()).toMatch(/clarif/);
  const afterAmbiguous = await fetchCharacterState(request, token, characterId!);
  expect(afterAmbiguous.quest_flags).toEqual(beforeAmbiguous.quest_flags);
  expect(afterAmbiguous.quest_flags?.mara_warned).toBeFalsy();

  // Natural Czech composer ask → existing corridor.talk_mara engine path.
  await setPlayLanguage(page, 'cs');

  const { payload: csPayload } = await sendComposer(page, 'Zeptám se Mary na nebezpečí ve vodě');
  const csRes = (csPayload.resolution || {}) as Record<string, unknown>;
  expect(csRes.interaction_id || csRes.dm_interpretation).toBeTruthy();
  expect(String(csRes.interaction_id || '')).toMatch(/corridor\.talk_mara|talk/i);

  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return Boolean(next.quest_flags?.mara_warned);
  }, { timeout: 30_000 }).toBe(true);

  state = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  expect(state.quest_flags?.heard_waterway_danger).toBeTruthy();
  expect(maraPresent(state)).toBeTruthy();

  const eventsAfterCs = await fetchCharacterEvents(request, token, characterId!, 12);
  expect(eventsAfterCs.length).toBeGreaterThan(0);
  const journalBlob = eventsAfterCs.map(row => `${row.action} ${row.result}`).join('\n');
  expect(journalBlob.toLowerCase()).toMatch(/mara|vod|water|warn|varov|nebez/);
  const firstMaraBeat = page.getByRole('log', { name: ADVENTURE_JOURNAL })
    .locator('.journal-beat').last();
  const firstMaraProse = (await firstMaraBeat.locator('.journal-narration').innerText()).trim();
  const idsBeforeRepeat = new Set(eventsAfterCs.map(row => row.id));

  // Repeat the same real Czech question: the journal should use a different
  // existing voice line, while the engine still records this as a new event.
  await sendComposer(page, 'Zeptám se Mary na nebezpečí ve vodě');
  const afterRepeatedTalk = await fetchCharacterState(request, token, characterId!);
  expect(afterRepeatedTalk.quest_flags).toEqual(state.quest_flags);
  const repeatedMaraBeat = page.getByRole('log', { name: ADVENTURE_JOURNAL })
    .locator('.journal-beat').last();
  await expect(repeatedMaraBeat.locator('.journal-narration')).not.toHaveText(firstMaraProse);
  const eventsAfterRepeat = await fetchCharacterEvents(request, token, characterId!, 12);
  const repeatedActionEvent = eventsAfterRepeat.find(row => !idsBeforeRepeat.has(row.id));
  expect(repeatedActionEvent, 'the repeated NPC talk must persist as its own EventRecord').toBeTruthy();

  // The remembered trail is a specific answer to a specific question, localized in the live journal.
  await page.setViewportSize({ width: 320, height: 568 });
  const { payload: trailPayload } = await sendComposer(page, 'Zeptám se Mary na mokré stopy.');
  const trailResolution = (trailPayload.resolution || {}) as Record<string, unknown>;
  expect(trailResolution.interaction_id).toBe('corridor.talk_mara');
  const trailAnswer = page.getByRole('log', { name: ADVENTURE_JOURNAL })
    .locator('.journal-beat').last().locator('.journal-narration');
  await expect(trailAnswer).toContainText('Mara přikývne nad mokrou stopou');
  await expect(trailAnswer).toContainText('dveře svatyně');
  const trailReply = trailAnswer.locator(':scope > p').first();
  await expect(trailReply).toContainText('Mara přikývne nad mokrou stopou');
  await scrollLatestNarrationIntoChapterMain(page);
  await trailReply.scrollIntoViewIfNeeded();
  await expect(trailReply).toBeInViewport({ ratio: 0.97 });
  await page.screenshot({ path: testInfo.outputPath('trail-cs.png'), scale: 'css' });
  const recall = trailAnswer.locator('details.journal-recall');
  const passage = recall.getByText(/Stará cesta ze sklepa/);
  await expect(passage).toBeHidden();
  await recall.getByText('Pamatují si', { exact: true }).click();
  await expect(passage).toBeVisible();
  await expect(recall).not.toContainText('She notes');
  await page.setViewportSize({ width: 375, height: 812 });

  // English topical ask still binds to the same talk handler (already warned — no flag regression).
  await setPlayLanguage(page, 'en');
  const beforeEn = await fetchCharacterState(request, token, characterId!);
  const { payload: enPayload } = await sendComposer(page, 'Ask Mara about the waterway danger');
  const enRes = (enPayload.resolution || {}) as Record<string, unknown>;
  expect(String(enRes.interaction_id || enRes.dm_interpretation || '')).toMatch(/talk|mara|corridor/i);
  const afterEn = await fetchCharacterState(request, token, characterId!);
  expect(afterEn.quest_flags?.mara_warned).toBeTruthy();
  expect(afterEn.quest_flags?.heard_waterway_danger).toBe(beforeEn.quest_flags?.heard_waterway_danger);

  const firstEnMaraBeat = page.getByRole('log', { name: ADVENTURE_JOURNAL })
    .locator('.journal-beat').last();
  const firstEnMaraProse = (await firstEnMaraBeat.locator('.journal-narration').innerText()).trim();
  await expect(firstEnMaraBeat.locator('.journal-narration > p').first()).toContainText('Mara adjusts her lantern');
  const advice = firstEnMaraBeat.getByText(/Listen for the stalker/);
  await scrollLatestNarrationIntoChapterMain(page);
  await advice.scrollIntoViewIfNeeded();
  await expect(advice).toBeInViewport({ ratio: 0.97 });
  await page.screenshot({ path: testInfo.outputPath('mara-en.png'), scale: 'css' });
  const idsBeforeEnRepeat = new Set((await fetchCharacterEvents(request, token, characterId!, 12))
    .map(row => row.id));
  await sendComposer(page, 'Ask Mara about the waterway danger');
  const afterRepeatedEn = await fetchCharacterState(request, token, characterId!);
  expect(afterRepeatedEn.quest_flags).toEqual(afterEn.quest_flags);
  const repeatedEnMaraBeat = page.getByRole('log', { name: ADVENTURE_JOURNAL })
    .locator('.journal-beat').last();
  await expect(repeatedEnMaraBeat.locator('.journal-narration')).not.toHaveText(firstEnMaraProse);
  const eventsAfterEnRepeat = await fetchCharacterEvents(request, token, characterId!, 12);
  const repeatedEnglishEvent = eventsAfterEnRepeat.find(row => !idsBeforeEnRepeat.has(row.id));
  expect(repeatedEnglishEvent, 'repeated English NPC talk must persist as its own EventRecord').toBeTruthy();

  // Reload — flags, location, Mara presence, and journal survive.
  const beforeReload = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  const eventsBefore = await fetchCharacterEvents(request, token, characterId!, 20);

  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 20_000 });
  await clickOverviewResume(page);
  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Sunken Corridor|Potopená chodba|Potopen/i,
  }).first()).toBeVisible({ timeout: 20_000 });
  await waitForAdventureComposerReady(page);

  const afterReload = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  expect(afterReload.location).toMatch(/Sunken Corridor|Potopen/i);
  expect(afterReload.quest_flags?.mara_warned).toBeTruthy();
  expect(afterReload.quest_flags?.heard_waterway_danger).toBeTruthy();
  expect(maraPresent(afterReload)).toBeTruthy();
  expect(afterReload.quest_flags?.mara_warned).toBe(beforeReload.quest_flags?.mara_warned);

  const eventsAfter = await fetchCharacterEvents(request, token, characterId!, 20);
  expect(eventsAfter.length).toBeGreaterThanOrEqual(Math.min(eventsBefore.length, 1));
  expect(eventsAfter.some(row => row.id === repeatedActionEvent!.id),
    'the separate NPC talk EventRecord must survive reload').toBe(true);
  expect(eventsAfter.some(row => row.id === repeatedEnglishEvent!.id),
    'the separate English NPC talk EventRecord must survive reload').toBe(true);

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL }).first();
  await expect(journal, 'The returning play screen should restore its adventure journal').toBeVisible({ timeout: 10_000 });
  const restoredAnswer = journal.locator('.journal-beat').last().locator('.journal-narration');
  await expect(restoredAnswer.locator(':scope > p').first()).toContainText('Mara adjusts her lantern');
  const restoredMemory = restoredAnswer.locator('details.journal-recall');
  await restoredMemory.getByText('They remember', { exact: true }).click();
  await expect(restoredMemory.getByText(/old cellar passage/)).toBeVisible();

  // The route-discovery leg is explicitly Czech, including any free-text fallback.
  await setPlayLanguage(page, 'cs');

  // Player follows the discovered route through natural Czech text.
  let tracksState = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  if (!tracksState.quest_flags?.disc_track_sunken_corridor) {
    const inspectTracks = page.locator('[data-interaction-id="corridor.inspect_tracks"]');
    if (await inspectTracks.isVisible()) {
      const inspectStream = playStreamResponse(page, PLAY_ACTION_RESPONSE_TIMEOUT_MS);
      await inspectTracks.click();
      await inspectStream;
      await waitForAdventureComposerIdle(page);
    } else {
      // The visible chip row is intentionally compact; free text must reach the same resolver.
      const { payload } = await sendComposer(page, 'Prohlédnu si mokré stopy.');
      const resolution = (payload.resolution || {}) as Record<string, unknown>;
      expect(resolution.interaction_id).toBe('corridor.inspect_tracks');
    }
    tracksState = await fetchCharacterState(request, token, characterId!) as CharacterWithScene;
  }
  expect(tracksState.quest_flags?.disc_track_sunken_corridor).toBeTruthy();
  expect(tracksState.location).toMatch(/Sunken Corridor|Potopen/i);
  expect((tracksState.scene_package?.interactions || []).some(
    row => row.interaction_id === 'corridor.follow_tracks_to_shrine',
  )).toBeTruthy();

  const { payload: followPayload } = await sendComposer(page, 'Následuju mokré stopy ke svatyni.');
  const followResolution = (followPayload.resolution || {}) as Record<string, unknown>;
  expect(followResolution.interaction_id).toBe('corridor.follow_tracks_to_shrine');
  await expect.poll(async () => {
    const next = await fetchCharacterState(request, token, characterId!);
    return next.location;
  }, { timeout: 30_000 }).toMatch(/Shrine of the Forgotten|Svatyně zapomenutých/i);

  await page.reload();
  await expect(page.getByRole('heading', { name: HOME_HEADING })).toBeVisible({ timeout: 20_000 });
  await clickOverviewResume(page);
  await expect(page.getByTestId('play-world-location').filter({
    hasText: /Shrine of the Forgotten|Svatyně zapomenutých/i,
  }).first()).toBeVisible({ timeout: 20_000 });
  const atShrineAfterReload = await fetchCharacterState(request, token, characterId!) as CharacterSnapshot & {
    visited_locations?: string[];
  };
  expect(atShrineAfterReload.location).toMatch(/Shrine of the Forgotten|Svatyně zapomenutých/i);
  expect(atShrineAfterReload.visited_locations).toContain('The Shrine of the Forgotten');
});
