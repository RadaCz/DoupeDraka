/**
 * Shared UI-only Chapter One journey (creation → Mara coda → reload continuity).
 * No __e2e seeds, postGameAction, or engine fixtures.
 */
import { expect, type APIRequestContext, type Page } from '@playwright/test';
import {
  apiTelegramToken,
  BANDIT_CAMP_SOCIAL_BEAT_MATCH,
  BANDIT_CAMP_STEALTH_BEAT_MATCH,
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  openMap,
  backToAdventure,
} from './chapter-one-e2e-helpers.ts';
import {
  assertCaldusWardenReportJournalEcho,
  assertMaraChapterCodaJournalEcho,
  assertWardenDefeatEchoAfterBellChorusBeat,
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  freeVaultCaptiveViaUi,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reloadMidAdventureAndContinueToMarket,
  reportWardenVictoryToCaldusViaUi,
  talkMaraChapterCodaViaUi,
} from './chapter-one-complete-ui-helpers.ts';
import { resumeAdventureAfterReload } from './lib/navigation.ts';
import { completeWizardFighter, mockTelegramWebApp, signedTelegramInitData } from './telegram.ts';

const ADVENTURE_JOURNAL =
  /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

export type ChapterOneCompleteUiJourneyResult = {
  characterId: string;
  token: string;
  initData: string;
};

export type ChapterOneCompleteUiJourneyOptions = {
  telegramId: number;
  heroName?: string;
  /** Responsive map width proof (chapter-one-complete-ui only). */
  includeResponsiveMapWidths?: boolean;
  onPhase?: (label: string) => void;
};

export async function playChapterOneCompleteUiJourney(
  page: Page,
  request: APIRequestContext,
  options: ChapterOneCompleteUiJourneyOptions,
): Promise<ChapterOneCompleteUiJourneyResult> {
  const heroName = options.heroName ?? 'Chapter Complete UI';
  const initData = signedTelegramInitData(options.telegramId);
  const phase = (label: string) => options.onPhase?.(label);

  await mockTelegramWebApp(page, initData);
  await page.goto('/');
  await completeWizardFighter(page, heroName);
  phase?.('wizard');

  const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(characterId).toBeTruthy();
  let token = await apiTelegramToken(request, initData);

  let state = await fetchCharacterState(request, token, characterId!);
  expect(state.location).toMatch(/Whispering Cellar|Šeptající/i);
  expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

  await page.setViewportSize({ width: 390, height: 844 });

  if (options.includeResponsiveMapWidths) {
    await openMap(page);
    const currentMapNode = page.getByTestId('map-node-current');
    const mapGraph = page.locator('.map-graph-wrap');
    for (const width of [320, 375, 430]) {
      await page.setViewportSize({ width, height: 568 });
      await expect(mapGraph).toBeVisible();
      await currentMapNode.scrollIntoViewIfNeeded();
      await expect(currentMapNode).toBeVisible();
      expect(await currentMapNode.getAttribute('aria-label')).toMatch(/· (You are here|Jsi tady)$/i);
      const graphBox = await mapGraph.boundingBox();
      expect(graphBox, `Map graph should render at ${width}px`).not.toBeNull();
      expect(graphBox!.x).toBeGreaterThanOrEqual(0);
      expect(graphBox!.x + graphBox!.width).toBeLessThanOrEqual(width + 1);
      const documentWidth = await page.evaluate(() => ({
        client: document.documentElement.clientWidth,
        scroll: document.documentElement.scrollWidth,
      }));
      expect(documentWidth.scroll, `No horizontal page overflow at ${width}px`).toBeLessThanOrEqual(
        documentWidth.client + 2,
      );
    }
    await page.setViewportSize({ width: 390, height: 844 });
  }

  await mapTravelHandlingCombat(page, request, token, characterId!, /Sunken Corridor|Potopen/i, {
    viaMapGraph: true,
  });
  if (options.includeResponsiveMapWidths) {
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.location).toMatch(/Sunken Corridor|Potopen/i);
    await page.reload();
    await resumeAdventureAfterReload(page);
    await openMap(page);
    await expect(page.getByTestId('map-resume-location')).toContainText(/Sunken Corridor|Potopen/i);
    await expect(page.getByTestId('map-node-current')).toHaveAttribute(
      'aria-label',
      /· (You are here|Jsi tady)$/i,
    );
    await backToAdventure(page);
  }

  await completeBellQuestViaUi(page, request, token, characterId!);
  phase?.('vault_unlocked');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);

  const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
  token = mid.token;
  phase?.('mid_reload_continue');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_unlocked).toBe(true);
  expect(/Goblin Market|Gobliní trh/i.test(state.location ?? '')).toBeTruthy();

  await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
  phase?.('bandit_moral');
  state = await fetchCharacterState(request, token, characterId!);
  const banditEvents = await fetchCharacterEvents(request, token, characterId!, 120);
  const banditBeats = flattenResolutionBeats(banditEvents);
  if (banditBeats.some((beat) => beat.challenge_id === 'bandit_camp_social')) {
    expect(journalHasResolutionBeat(banditEvents, BANDIT_CAMP_SOCIAL_BEAT_MATCH)).toBe(true);
  } else if (banditBeats.some((beat) => beat.challenge_id === 'bandit_camp_stealth')) {
    expect(journalHasResolutionBeat(banditEvents, BANDIT_CAMP_STEALTH_BEAT_MATCH)).toBe(true);
  }
  expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
  expect(state.quest_flags?.mc_refused_bandit).toBe(true);
  expect(state.quest_flags?.mc_bandit_refuse_iou_collected).toBe(true);

  await presentLedgerToCaldusViaUi(page, request, token, characterId!);
  phase?.('caldus_ledger');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.vault_briefed_bandits).toBe(true);

  await recoverAtSafeHubViaUi(page, request, token, characterId!);
  await completeVaultDescentViaUi(page, request, token, characterId!);
  phase?.('vault_descent');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.level).toBeGreaterThanOrEqual(3);
  expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);

  await freeVaultCaptiveViaUi(page, request, token, characterId!);
  phase?.('captive_free');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();

  await recoverAtSafeHubViaUi(page, request, token, characterId!);
  token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
  phase?.('boss');

  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.chapter_one_complete).toBe(true);
  expect(state.quest_flags?.mc_freed_prisoner).toBeTruthy();

  await assertWardenDefeatEchoAfterBellChorusBeat(page, request, token, characterId!);

  await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
  phase?.('caldus_report');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);

  await assertCaldusWardenReportJournalEcho(page, request, token, characterId!);

  await talkMaraChapterCodaViaUi(page, request, token, characterId!);
  phase?.('mara_coda');
  await assertMaraChapterCodaJournalEcho(page);
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(
    /shrine bells quiet|Caldus was told the Warden|Caldus knows the Bell Warden|Warden fell/i,
    { timeout: 15_000 },
  );
  state = await fetchCharacterState(request, token, characterId!);
  expect(/Sunken Corridor|Potopen/i.test(state.location ?? '')).toBeTruthy();
  expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
  expect(state.quest_flags?.e2e_natural_chapter_closure).toBeFalsy();

  await reloadAndAssertChapterComplete(page, request, initData, characterId!, {
    pathFlags: [
      'mc_refused_bandit',
      'mc_bandit_refuse_iou_collected',
      'mc_freed_prisoner',
      'caldus_warden_victory_reported',
    ],
  });
  phase?.('reload');

  return { characterId: characterId!, token, initData };
}