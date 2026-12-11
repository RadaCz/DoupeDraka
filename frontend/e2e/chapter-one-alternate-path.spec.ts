import { expect, test, type APIRequestContext, type Page } from '@playwright/test';
import {
  apiTelegramToken,
  bossLoopSnapshot,
  BANDIT_CAMP_SOCIAL_BEAT_MATCH,
  fetchCharacterEvents,
  fetchCharacterState,
  journalHasResolutionBeat,
} from './chapter-one-e2e-helpers.ts';
import {
  abandonVaultCaptiveViaUi,
  assertAbandonedPitDivergenceViaUi,
  assertWardenDefeatEchoAfterBellChorusBeat,
  buyHealingPotionAtMarketViaUi,
  claimBanditMercyRunnerCacheViaUi,
  claimCryptRelicViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  GreenHandSocialMissError,
  helpWoundedBanditViaUi,
  presentLedgerToCaldusViaUi,
  readBanditBountyViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reportWardenVictoryToCaldusViaUi,
  secureBanditEvidenceViaGreenHandSocialViaUi,
  takeAltarOfferingViaUi,
  type GreenHandSocialEvidenceProof,
} from './chapter-one-complete-ui-helpers.ts';
import {
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

/**
 * Alternate Chapter One — strict mercy→social proof.
 *
 * Causal chain (no captain combat fallback):
 * help wounded → runner cache → green_hand_lore → one Intimidation check
 * → challenge_id=bandit_camp_social, success, DC 12 → bandit_shrine_evidence.
 *
 * Soldier Fighter: Intimidation proficiency for a fair natural roll (never forced).
 * Social misses restart the journey (natural dice) instead of attacking the captain.
 *
 * UI path only. Auth + read-only verify. No __e2e seeds / postGameAction progression.
 */
test.describe.configure({ mode: 'serial' });
/** Natural social misses may restart the journey a few times. */
test.setTimeout(600_000);

const HERO_NAME = 'Kara';
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;
const MAX_SOCIAL_JOURNEY_ATTEMPTS = 5;

async function runAlternateThroughSocial(
  page: Page,
  request: APIRequestContext,
  initData: string,
  phase: (label: string) => void,
): Promise<{
  characterId: string;
  token: string;
  socialProof: GreenHandSocialEvidenceProof;
}> {
  await completeCharacterWizard(page, {
    name: HERO_NAME,
    race: 'Human',
    characterClass: 'Fighter',
    background: 'Soldier',
  });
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
  expect(state.quest_flags?.bandit_shrine_evidence).toBeFalsy();

  await claimBanditMercyRunnerCacheViaUi(page, request, token, characterId!);
  phase('runner_cache');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.mc_bandit_slip_pressed).toBe(true);
  expect(state.quest_flags?.green_hand_lore).toBe(true);
  expect(state.quest_flags?.bandit_shrine_evidence).toBeFalsy();
  expect(state.quest_flags?.bandit_social_challenge_done).toBeFalsy();
  expect(state.quest_flags?.bandit_camp_alerted).toBeFalsy();

  const socialProof = await secureBanditEvidenceViaGreenHandSocialViaUi(
    page,
    request,
    token,
    characterId!,
  );
  phase('bandit_social_evidence');
  state = await fetchCharacterState(request, token, characterId!);
  expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
  expect(state.in_combat).toBeFalsy();
  expect(socialProof.challengeId).toBe('bandit_camp_social');
  expect(socialProof.success).toBe(true);
  expect(socialProof.dc).toBe(12);
  const socialEvents = await fetchCharacterEvents(request, token, characterId!, 80);
  expect(journalHasResolutionBeat(socialEvents, BANDIT_CAMP_SOCIAL_BEAT_MATCH)).toBe(true);
  console.info(
    `[chapter-one-alternate-path] social proof skill=${socialProof.skill} total=${socialProof.total} vs DC ${socialProof.dc}`,
  );

  return { characterId: characterId!, token, socialProof };
}

test('UI alternate: mercy green-hand social success through chapter_one_complete', async ({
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

  let initData = '';
  let socialProof: GreenHandSocialEvidenceProof | null = null;
  let characterId = '';
  let token = '';

  try {
    phase('start');
    let journey: Awaited<ReturnType<typeof runAlternateThroughSocial>> | null = null;
    let lastMiss: GreenHandSocialMissError | null = null;

    for (let attempt = 0; attempt < MAX_SOCIAL_JOURNEY_ATTEMPTS; attempt += 1) {
      const telegramId = E2E_TELEGRAM_ID.chapterOneAlternatePath
        + testInfo.workerIndex
        + attempt * 17;
      initData = signedTelegramInitData(telegramId);
      await mockTelegramWebApp(page, initData);
      await page.goto('/');
      try {
        journey = await runAlternateThroughSocial(page, request, initData, phase);
        break;
      } catch (error) {
        if (error instanceof GreenHandSocialMissError && attempt + 1 < MAX_SOCIAL_JOURNEY_ATTEMPTS) {
          lastMiss = error;
          console.warn(
            `[chapter-one-alternate-path] social miss attempt ${attempt + 1}/${MAX_SOCIAL_JOURNEY_ATTEMPTS}: ${error.message}`,
          );
          continue;
        }
        throw error;
      }
    }

    if (!journey) {
      throw lastMiss ?? new Error('Mercy→social journey failed without a social proof');
    }

    characterId = journey.characterId;
    token = journey.token;
    socialProof = journey.socialProof;

    await presentLedgerToCaldusViaUi(page, request, token, characterId);
    phase('caldus_ledger');
    let state = await fetchCharacterState(request, token, characterId);
    expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);

    await recoverAtSafeHubViaUi(page, request, token, characterId);
    await abandonVaultCaptiveViaUi(page, request, token, characterId);
    phase('captive_abandon');
    state = await fetchCharacterState(request, token, characterId);
    expect(state.quest_flags?.mc_abandoned_prisoner).toBe(true);
    expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
    expect(state.quest_flags?.vault_guilt_stones_triggered).toBe(true);

    await completeVaultDescentViaUi(page, request, token, characterId);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.quest_flags?.vault_first_descent_story_awarded).toBe(true);

    await recoverAtSafeHubViaUi(page, request, token, characterId);
    await assertAbandonedPitDivergenceViaUi(page, request, token, characterId);
    phase('pit_abandon_residue');
    token = await defeatBellWardenViaUiOnly(page, request, token, characterId, initData);
    phase('boss');
    state = await fetchCharacterState(request, token, characterId);
    expect(
      state.quest_flags?.chapter_one_complete,
      bossLoopSnapshot(state, 0, 'pre_report'),
    ).toBe(true);

    await assertWardenDefeatEchoAfterBellChorusBeat(page, request, token, characterId);

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_helped_bandit).toBe(true);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
    expect(state.quest_flags?.green_hand_lore).toBe(true);

    const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journal).toContainText(
      /spared a wounded|green-hand proof|mercy with teeth|mercy that still ripples|wounded bandit|wounded runner/i,
      { timeout: 20_000 },
    );

    const reload = await reloadAndAssertChapterComplete(page, request, initData, characterId, {
      pathFlags: [
        'mc_helped_bandit',
        'mc_abandoned_prisoner',
        'mc_took_altar_gold',
        'mc_bandit_slip_pressed',
        'bandit_shrine_evidence',
        'green_hand_lore',
        'caldus_warden_victory_reported',
      ],
    });
    phase('reload');

    const kept = reload.state;
    expect(kept.name).toBe(HERO_NAME);
    expect(kept.quest_flags?.bandit_shrine_evidence).toBe(true);
    expect(kept.quest_flags?.green_hand_lore).toBe(true);
    expect(kept.quest_flags?.mc_helped_bandit).toBe(true);
    expect(kept.quest_flags?.mc_freed_prisoner).toBeFalsy();
    expect(kept.quest_flags?.mc_refused_bandit).toBeFalsy();
    expect(socialProof?.challengeId).toBe('bandit_camp_social');
    expect(socialProof?.dc).toBe(12);
    expect(socialProof?.success).toBe(true);

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[chapter-one-alternate-path] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    if (characterId) {
      try {
        const dumpToken = await apiTelegramToken(request, initData);
        const snap = await fetchCharacterState(request, dumpToken, characterId);
        console.error(`[chapter-one-alternate-path] ${bossLoopSnapshot(snap, 0, 'fail')}`);
      } catch (diagErr) {
        console.error(`[chapter-one-alternate-path] state dump failed: ${diagErr}`);
      }
    }
    throw error;
  }
});
