/**
 * Phase 2 Wizard Vertical Finish — primary Mini App journey.
 *
 * Aldric: fresh Elf Wizard → Chapter One spine via UI → Fire Bolt cantrip floor
 * in real combat → Mage Armor when the kit allows → Bell Warden under existing
 * gates → engine `chapter_one_complete` → Caldus Warden report (refuse/IOU echo) →
 * reload keeps known cantrips, flags, and report residue.
 *
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Playwright ≠ Telegram WebView. Name must stay Aldric.
 */
import { expect, test } from '@playwright/test';
import {
  assertMapNodesDoNotOverlap,
  ENEMY_ATTACK_VS_AC_BEAT_MATCH,
  FIRE_BOLT_BEAT_MATCH,
  backToAdventure,
  fetchCharacterEvents,
  fetchCharacterState,
  flattenResolutionBeats,
  journalHasResolutionBeat,
  openMap,
} from './chapter-one-e2e-helpers.ts';
import {
  assertCaldusWardenReportJournalEcho,
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reloadMidAdventureAndContinueToMarket,
  reportWardenVictoryToCaldusViaUi,
  resumeAdventureAfterReload,
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeCharacterWizard,
  mockTelegramWebApp,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const WIZARD_NAME = 'Aldric';

test('Wizard primary: Fire Bolt cantrip floor through chapter_one_complete', async ({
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
    console.error(`[wizard-cantrip-finish] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.wizardCantripFinish + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeCharacterWizard(page, {
      name: WIZARD_NAME,
      race: 'Elf',
      characterClass: 'Wizard',
      background: 'Sage',
    });
    await waitForAdventureComposerReady(page);
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.character_class).toBe('wizard');
    expect(state.name).toBe(WIZARD_NAME);
    expect(state.level).toBe(1);
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();
    const kit = [...(state.known_spells ?? []), ...(state.prepared_spells ?? [])];
    expect(kit.some((name) => name.toLowerCase() === 'fire bolt')).toBeTruthy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
    token = mid.token;
    phase('mid_reload');

    await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
    phase('bandit');
    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('ledger');

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    const beforeVaultDescent = await fetchCharacterState(request, token, characterId!);
    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(
      state.pending_ability_score_improvement,
      'A level-up choice must be completed through the player UI before the adventure continues',
    ).toBeFalsy();
    if (beforeVaultDescent.level < 4 && state.level >= 4) {
      const beforeScores = beforeVaultDescent.abilities ?? {};
      const afterScores = state.abilities ?? {};
      const scoreGain = Object.keys(beforeScores).reduce(
        (total, ability) => total + (afterScores[ability] ?? 0) - (beforeScores[ability] ?? 0),
        0,
      );
      expect(
        scoreGain,
        'The mandatory level-four ability choice must change the authoritative ability scores by two points',
      ).toBe(2);
    }

    await openMap(page);
    const campaignMap = page.getByTestId('map-fantasy-screen');
    await expect(campaignMap.getByRole('button', { name: /Bell Warden.*Pit|Jáma/i })).toBeVisible();
    for (const width of [320, 375, 390, 430]) {
      await page.setViewportSize({ width, height: 844 });
      await assertMapNodesDoNotOverlap(page);
      await page.screenshot({ path: testInfo.outputPath(`vault-${width}.png`), scale: 'css' });
    }
    await backToAdventure(page);

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await apiTelegramToken(request, initData);
    const beforeProgressionReload = await fetchCharacterState(request, token, characterId!);
    expect(beforeProgressionReload.pending_ability_score_improvement).toBeFalsy();

    await page.reload();
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);
    const afterProgressionReload = await fetchCharacterState(request, token, characterId!);
    expect(afterProgressionReload.pending_ability_score_improvement).toBeFalsy();
    expect(afterProgressionReload.abilities).toEqual(beforeProgressionReload.abilities);

    const beforeWardenEvents = await fetchCharacterEvents(request, token, characterId!, 100);
    const beforeWardenEventIds = new Set(beforeWardenEvents.map((event) => event.id));
    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('boss');

    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.chapter_one_complete).toBe(true);
    expect(state.character_class).toBe('wizard');
    expect(state.in_combat).toBeFalsy();
    expect(
      state.mage_armor_active,
      'Mage Armor prep must still be active after the Warden fight',
    ).toBe(true);
    const mageArmorAc = state.armor_class ?? 0;
    expect(mageArmorAc, 'Mage Armor AC is 13 + DEX').toBeGreaterThanOrEqual(13);

    const afterWardenEvents = await fetchCharacterEvents(request, token, characterId!, 160);
    const wardenEvents = afterWardenEvents.filter((event) => !beforeWardenEventIds.has(event.id));
    const wardenBeats = flattenResolutionBeats(wardenEvents);

    const wardenEnemyAttacks = wardenBeats.filter(ENEMY_ATTACK_VS_AC_BEAT_MATCH);
    expect(wardenEnemyAttacks.length, 'Warden must swing at the hero').toBeGreaterThan(0);
    expect(
      wardenEnemyAttacks.some((beat) => Number(beat.target_ac) === mageArmorAc)
        || wardenEnemyAttacks.some((beat) => Number(beat.target_ac) >= mageArmorAc),
      'A Warden attack must roll against Mage Armor AC (or Shield on top of it)',
    ).toBe(true);

    await expect.poll(async () => {
      const rows = await fetchCharacterEvents(request, token, characterId!, 200);
      return journalHasResolutionBeat(rows, FIRE_BOLT_BEAT_MATCH);
    }, {
      timeout: 60_000,
      intervals: [500, 1000, 2000],
      message: 'Fire Bolt must appear as a persisted resolution beat on this playthrough',
    }).toBe(true);

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBe(true);
    await assertCaldusWardenReportJournalEcho(page, request, token, characterId!);

    await reloadAndAssertChapterComplete(page, request, initData, characterId!, {
      pathFlags: [
        'mc_refused_bandit',
        'mc_bandit_refuse_iou_collected',
        'caldus_warden_victory_reported',
      ],
    });
    phase('reload');

    token = await apiTelegramToken(request, initData);
    const kept = await fetchCharacterState(request, token, characterId!);
    expect(kept.quest_flags?.chapter_one_complete).toBe(true);
    expect(kept.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(kept.character_class).toBe('wizard');
    expect(kept.name).toBe(WIZARD_NAME);
    expect(kept.level).toBeGreaterThanOrEqual(3);
    const keptHp = kept.hp ?? 0;
    const keptMax = kept.max_hp ?? keptHp;
    expect(keptHp).toBeGreaterThan(0);
    expect(keptHp).toBeLessThanOrEqual(keptMax);
    const keptKit = [...(kept.known_spells ?? []), ...(kept.prepared_spells ?? [])];
    expect(keptKit.some((name) => name.toLowerCase() === 'fire bolt')).toBeTruthy();
    expect(kept.mage_armor_active, 'Reload must keep Mage Armor after the Warden path').toBe(true);
    expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[wizard-cantrip-finish] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    throw error;
  }
});
