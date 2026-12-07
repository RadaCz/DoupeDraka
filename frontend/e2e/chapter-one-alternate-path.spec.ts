import { expect, test } from '@playwright/test';
import {
  apiTelegramToken,
  bossLoopSnapshot,
  fetchCharacterState,
} from './chapter-one-e2e-helpers.ts';
import {
  abandonVaultCaptiveViaUi,
  buyHealingPotionAtMarketViaUi,
  claimBanditMercyRunnerCacheViaUi,
  claimCryptRelicViaUi,
  completeBanditEvidenceViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  helpWoundedBanditViaUi,
  presentLedgerToCaldusViaUi,
  readBanditBountyViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reportWardenVictoryToCaldusViaUi,
  takeAltarOfferingViaUi,
} from './chapter-one-complete-ui-helpers.ts';
import { completeWizardFighter, mockTelegramWebApp, signedTelegramInitData } from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Alternate Chapter One playthrough — the replay that should feel different.
 *
 * Primary (refuse bandit + free captive) stays in chapter-one-complete-ui / rogue craft.
 * This path: altar greed → crypt relic gold → potion → help wounded *before* evidence →
 * runner green-hand → camp talk with brand leverage → abandon captive (guilt tremor) →
 * Warden → Caldus names mercy + guilt + empty bowl → reload.
 *
 * Mercy is a tactic here, not a post-evidence checkbox: green-hand lore softens the captain DC.
 *
 * UI path only. Read-only API for auth + flag/inventory/journal verify.
 * No __e2e seeds, no postGameAction progression.
 */
test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const HERO_NAME = 'Kara';
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

test('UI alternate: help bandit + abandon captive through chapter_one_complete', async ({
  page,
  request,
}, testInfo) => {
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
    console.error(`[chapter-one-alternate-path] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.chapterOneAlternatePath + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeWizardFighter(page, HERO_NAME);
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.name).toBe(HERO_NAME);
    expect(state.location).toMatch(/Whispering Cellar|Šeptající/i);
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    await takeAltarOfferingViaUi(page, request, token, characterId!);
    phase('altar_take');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.mc_took_altar_gold).toBe(true);
    expect(state.quest_flags?.mc_respected_altar).toBeFalsy();

    // Altar heat raises the potion to 50 gp — crypt relic tops the shop budget without seeding gold.
    await claimCryptRelicViaUi(page, request, token, characterId!);
    phase('crypt_relic');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.crypt_relic_claimed).toBe(true);
    expect((state.gold ?? 0) >= 50).toBeTruthy();

    await buyHealingPotionAtMarketViaUi(page, request, token, characterId!);
    phase('potion');
    state = await fetchCharacterState(request, token, characterId!);
    expect((state.inventory ?? []).some(item => /potion/i.test(item))).toBeTruthy();

    await readBanditBountyViaUi(page, request, token, characterId!);
    phase('bandit_bounty');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.bandit_bounty_read).toBe(true);
    expect(state.quest_flags?.bandit_shrine_evidence).toBeFalsy();

    await helpWoundedBanditViaUi(page, request, token, characterId!);
    phase('bandit_help');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.mc_helped_bandit).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBeFalsy();

    await claimBanditMercyRunnerCacheViaUi(page, request, token, characterId!);
    phase('runner_cache');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.mc_bandit_slip_pressed).toBe(true);
    expect(state.quest_flags?.green_hand_lore).toBe(true);

    // Evidence after mercy so the green-hand brand actually softens the captain talk.
    await completeBanditEvidenceViaUi(page, request, token, characterId!);
    phase('bandit_evidence');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
    // Prefer-social with green-hand lore marks the mercy as camp leverage, not a side beat.
    expect(state.quest_flags?.bandit_social_challenge_done).toBe(true);
    expect(state.quest_flags?.green_hand_lore).toBe(true);

    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_ledger');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_briefed_bandits).toBe(true);

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    await abandonVaultCaptiveViaUi(page, request, token, characterId!);
    phase('captive_abandon');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.mc_abandoned_prisoner).toBe(true);
    expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
    expect(state.quest_flags?.vault_guilt_stones_triggered).toBe(true);
    const journalEarly = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journalEarly).toContainText(
      /Guilt for the chained prisoner|save DC increased|answering.*stone|guilt-timed/i,
      { timeout: 20_000 },
    );

    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);
    // Abandon's DC+2 lands as a post-choice guilt tremor during later vault explores.
    expect(state.quest_flags?.vault_guilt_stones_triggered).toBe(true);

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('boss');
    state = await fetchCharacterState(request, token, characterId!);
    expect(
      state.quest_flags?.chapter_one_complete,
      bossLoopSnapshot(state, 0, 'pre_report'),
    ).toBe(true);

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_helped_bandit).toBe(true);
    expect(state.quest_flags?.mc_abandoned_prisoner).toBe(true);
    expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
    expect(state.quest_flags?.mc_refused_bandit).toBeFalsy();

    const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journal).toContainText(
      /spared a wounded|green-hand proof|mercy with teeth|mercy that still ripples|wounded bandit|wounded runner/i,
      { timeout: 20_000 },
    );
    await expect(journal).toContainText(
      /leaving the chained prisoner|guilt.*vault|stains the vault|abandoned|left the chained/i,
      { timeout: 20_000 },
    );
    await expect(journal).toContainText(
      /empty offering bowl|coldness there still troubles|altar offering|pilgrim/i,
      { timeout: 20_000 },
    );

    const sameId = characterId!;
    const reload = await reloadAndAssertChapterComplete(page, request, initData, sameId, {
      pathFlags: [
        'mc_helped_bandit',
        'mc_abandoned_prisoner',
        'mc_took_altar_gold',
        'mc_bandit_slip_pressed',
        'caldus_warden_victory_reported',
      ],
    });
    phase('reload');

    const kept = reload.state;
    expect(kept.name).toBe(HERO_NAME);
    expect(kept.quest_flags?.chapter_one_complete).toBe(true);
    expect(kept.quest_flags?.mc_freed_prisoner).toBeFalsy();
    expect(kept.quest_flags?.mc_refused_bandit).toBeFalsy();

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[chapter-one-alternate-path] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    if (characterId) {
      try {
        const token = await apiTelegramToken(request, initData);
        const snap = await fetchCharacterState(request, token, characterId);
        console.error(`[chapter-one-alternate-path] ${bossLoopSnapshot(snap, 0, 'fail')}`);
      } catch (diagErr) {
        console.error(`[chapter-one-alternate-path] state dump failed: ${diagErr}`);
      }
    }
    throw error;
  }
});
