import { expect, test } from '@playwright/test';
import {
  apiTelegramToken,
  bossLoopSnapshot,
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
import { E2E_TELEGRAM_ID } from './test-config.ts';

const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

/**
 * Continuous Mini App Chapter One journey — primary vertical-slice proof.
 *
 * UI path: wizard, responsive map travel + reload, composer free-text (talk to Caldus), chips, combat deck.
 * Read-only API: auth token + character/quest/inventory/journal polling.
 * Forbidden: __e2e seeds, postGameAction progression, inventory/flag mutation,
 * forced skill rolls, prepareBellWardenUiFight / completeVaultDescentViaEngine fixtures.
 *
 * Integrity checkpoints covered by helpers:
 * A free-text Caldus accept → flag + journal
 * B mid-adventure reload after vault_unlocked → real UI travel to Goblin Market
 * C bandit skill/social/combat evidence → resolved engine flags
 * D Bell Warden combat UI → victory journal + chapter_one_complete
 * E Caldus Warden report → refuse/IOU path echo in journal + caldus_warden_victory_reported
 * F Mara corridor coda → shrine bells quiet / Caldus knows Warden fell
 * G final reload → flags/inventory/HP/journal continuity including report flag
 *
 * Vault captive: falling stones → leave clarification → free prisoner (UI only, like spine).
 */
test.describe.configure({ mode: 'serial' });
/** Local usually ~50–90s; CI Windows/Linux narration+combat needs extra headroom. */
test.setTimeout(300_000);

test('UI journey: fresh character to chapter_one_complete', async ({ page, request }, testInfo) => {
  const marks: Record<string, number> = {};
  const phase = (label: string) => {
    marks[label] = Date.now();
  };
  const dump = (reason: string) => {
    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.error(`[chapter-one-complete-ui] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.chapterOneComplete + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeWizardFighter(page, 'Chapter Complete UI');
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.location).toMatch(/Whispering Cellar|Šeptající/i);
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

    // Prove the first travel through the visible map graph at real phone widths.
    await page.setViewportSize({ width: 390, height: 844 });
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
    await mapTravelHandlingCombat(
      page,
      request,
      token,
      characterId!,
      /Sunken Corridor|Potopen/i,
      { viaMapGraph: true },
    );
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

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    // Mid-adventure resume: reload after vault unlock, then continue with real UI travel.
    const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
    token = mid.token;
    phase('mid_reload_continue');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);
    expect(/Goblin Market|Gobliní trh/i.test(state.location ?? '')).toBeTruthy();

    await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
    phase('bandit_moral');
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
    phase('caldus_ledger');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_briefed_bandits).toBe(true);

    // Optional prep skipped on purpose — Caldus briefing alone is enough continuity.
    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);

    await freeVaultCaptiveViaUi(page, request, token, characterId!);
    phase('captive_free');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.mc_freed_prisoner).toBe(true);
    expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('boss');

    state = await fetchCharacterState(request, token, characterId!);
    expect(
      state.quest_flags?.chapter_one_complete,
      bossLoopSnapshot(state, 0, 'pre_report'),
    ).toBe(true);
    expect(state.quest_flags?.mc_freed_prisoner).toBeTruthy();

    await assertWardenDefeatEchoAfterBellChorusBeat(page, request, token, characterId!);

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBe(true);
    expect(state.quest_flags?.mc_bandit_refuse_iou_collected).toBe(true);

    await assertCaldusWardenReportJournalEcho(page, request, token, characterId!);

    await talkMaraChapterCodaViaUi(page, request, token, characterId!);
    phase('mara_coda');
    await assertMaraChapterCodaJournalEcho(page);
    const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    // Victory/coda prose lives in the journal; compact scene card shows corridor echo only.
    await expect(journal).toContainText(
      /shrine bells quiet|Caldus was told the Warden|Caldus knows the Bell Warden|Warden fell/i,
      { timeout: 15_000 },
    );
    state = await fetchCharacterState(request, token, characterId!);
    expect(/Sunken Corridor|Potopen/i.test(state.location ?? '')).toBeTruthy();
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);

    const sameId = characterId!;
    await reloadAndAssertChapterComplete(page, request, initData, sameId, {
      pathFlags: [
        'mc_refused_bandit',
        'mc_bandit_refuse_iou_collected',
        'mc_freed_prisoner',
        'caldus_warden_victory_reported',
      ],
    });
    phase('reload');
    const journalAfterReload = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journalAfterReload).toContainText(
      /shrine bells quiet|Caldus was told the Warden|Caldus knows the Bell Warden|Warden fell/i,
      { timeout: 15_000 },
    );

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[chapter-one-complete-ui] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    if (characterId) {
      try {
        const token = await apiTelegramToken(request, initData);
        const snap = await fetchCharacterState(request, token, characterId);
        console.error(`[chapter-one-complete-ui] ${bossLoopSnapshot(snap, 0, 'fail')}`);
      } catch (diagErr) {
        console.error(`[chapter-one-complete-ui] state dump failed: ${diagErr}`);
      }
    }
    throw error;
  }
});
