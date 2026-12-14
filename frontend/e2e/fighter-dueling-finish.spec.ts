/**
 * Phase 2 Fighter Vertical Finish — primary Mini App journey.
 *
 * Gareth: fresh Human Fighter (Dueling default) → Chapter One spine via UI →
 * Dueling hits land in real combat → Second Wind heals under pressure →
 * Action Surge once level allows → Bell Warden under existing gates →
 * engine `chapter_one_complete` → Caldus Warden report (refuse/IOU echo) →
 * reload keeps fighting style, kit, flags, and report residue.
 *
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Helpers audited: chapter-one-complete-ui-helpers are UI-only.
 * Playwright ≠ Telegram WebView. Name must stay Gareth.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterJournalText,
  fetchCharacterState,
  SECOND_WIND_HEALING_BEAT_MATCH,
  waitForJournalResolutionBeat,
} from './chapter-one-e2e-helpers.ts';
import {
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reloadMidAdventureAndContinueToMarket,
  reportWardenVictoryToCaldusViaUi,
  resumeAdventureAfterReload,
  submitAdventureAction,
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

const FIGHTER_NAME = 'Gareth';

async function journalBlob(
  request: Parameters<typeof fetchCharacterJournalText>[0],
  token: string,
  characterId: string,
) {
  const events = await fetchCharacterEvents(request, token, characterId, 120);
  const fromEvents = events.map((row) => row.result ?? '').join('\n');
  const fromText = await fetchCharacterJournalText(request, token, characterId, 120);
  return `${fromEvents}\n${fromText}`;
}

test('Fighter primary: Dueling, Second Wind, Action Surge through chapter_one_complete', async ({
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
    console.error(`[fighter-dueling-finish] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.fighterDuelingFinish + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeCharacterWizard(page, {
      name: FIGHTER_NAME,
      race: 'Human',
      characterClass: 'Fighter',
      background: 'Folk Hero',
    });
    await waitForAdventureComposerReady(page);
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.character_class).toBe('fighter');
    expect(state.name).toBe(FIGHTER_NAME);
    expect(state.fighting_style).toBe('dueling');
    expect(state.second_wind_available).toBe(true);
    expect(state.level).toBe(1);
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();
    const inv = (state.inventory ?? []).map((item) => String(item).toLowerCase());
    expect(inv.some((item) => item.includes('shortsword'))).toBeTruthy();
    expect(inv.some((item) => item.includes('shield'))).toBeTruthy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);
    expect(state.fighting_style).toBe('dueling');

    const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
    token = mid.token;
    phase('mid_reload');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.fighting_style).toBe('dueling');
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
    phase('bandit');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBe(true);

    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('ledger');

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.fighting_style).toBe('dueling');

    // Descent fights can already spend Action Surge (natural L2+). Treat spent-or-ready as unlock proof.
    let journal = await journalBlob(request, token, characterId!);
    const surgedDuringDescent = /Action Surge!/.test(journal);
    expect(
      state.action_surge_available || surgedDuringDescent,
      'Action Surge must unlock by natural level 2+ and be ready or already used in a real fight',
    ).toBeTruthy();

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    // Full-HP recover skips rest chips — take a real long rest at a safe hub so
    // spent Action Surge / Second Wind return before the Warden (SRD rest recovery).
    if (!state.action_surge_available || !state.second_wind_available) {
      const safe = /Whispering Cellar|Shrine of the Forgotten|Goblin Market|Šeptající|Svatyn|Goblin/i;
      if (!safe.test(state.location ?? '')) {
        await mapTravelHandlingCombat(
          page,
          request,
          token,
          characterId!,
          /Whispering Cellar|Šeptající/i,
        );
        token = await apiTelegramToken(request, initData);
      }
      await submitAdventureAction(page, 'rest');
      token = await apiTelegramToken(request, initData);
      state = await fetchCharacterState(request, token, characterId!);
    }
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.action_surge_available, 'Long/short rest must restore Action Surge').toBe(true);
    expect(state.second_wind_available, 'Long/short rest must restore Second Wind').toBe(true);
    expect(state.fighting_style).toBe('dueling');

    // Fresh Mini App session before the pit — avoids stale Bearer 401 on class-power POSTs.
    await page.reload();
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.action_surge_available).toBe(true);
    expect(state.fighting_style).toBe('dueling');

    const beforeBossJournal = await journalBlob(request, token, characterId!);

    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('boss');

    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.chapter_one_complete).toBe(true);
    expect(state.fighting_style).toBe('dueling');
    expect(state.in_combat).toBeFalsy();

    await waitForJournalResolutionBeat(
      request,
      token,
      characterId!,
      SECOND_WIND_HEALING_BEAT_MATCH,
      60_000,
    );

    const afterBossJournal = await journalBlob(request, token, characterId!);
    expect(
      afterBossJournal,
      'Dueling must appear as an engine journal event on a real hit',
    ).toMatch(/Dueling \(\+2 damage\)/);
    expect(
      afterBossJournal,
      'Second Wind must restore HP through the engine on this playthrough',
    ).toMatch(/Second Wind restores \d+ HP/);

    // The Fighter path must use the same persisted resolution stream as Rogue
    // damage and the Warden save: source, actual healing, roll, resource state,
    // and the HP snapshot must agree with the engine result the player saw.
    const afterBossEvents = await fetchCharacterEvents(request, token, characterId!, 160);
    const secondWindHealings = afterBossEvents.flatMap((event) => {
      const beats = event.resolution?.beats;
      return Array.isArray(beats)
        ? beats
            .filter((beat): beat is Record<string, unknown> => typeof beat === 'object' && beat !== null)
            .filter((beat) => beat.kind === 'healing' && beat.source === 'second_wind')
            .map((beat) => ({ event, beat }))
        : [];
    });
    expect(secondWindHealings.length, 'Second Wind must be a persisted shared healing beat').toBeGreaterThanOrEqual(1);
    const bossSliceJournal = afterBossJournal.slice(beforeBossJournal.length);
    expect(
      bossSliceJournal,
      'Bell Warden fight must spend Second Wind under pressure on this playthrough',
    ).toMatch(/Second Wind restores \d+ HP/);
    const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    await nav.getByRole('button', { name: /More|Více/i }).click();
    await page.getByRole('button', { name: /Journal|Deník/i }).click();
    await expect(page.getByRole('heading', { name: /Journal|Deník/i })).toBeVisible();
    await expect(
      page.locator('.journal-mechanic').filter({
        hasText: /(?:Second Wind: \+\d+ HP.*spent|Druhý dech: \+\d+ ŽP.*vyčerpáno)/,
      }),
    ).toHaveCount(secondWindHealings.length);
    const secondWindEntry = secondWindHealings[secondWindHealings.length - 1]!;
    const secondWindBeat = secondWindEntry!.beat;
    expect(secondWindBeat.healing).toBeGreaterThan(0);
    expect(secondWindBeat.roll).toMatchObject({ dice: '1d10' });
    expect(secondWindBeat.resource_id).toBe('second_wind');
    expect(secondWindBeat.resource_available_after).toBe(false);
    expect((secondWindBeat.hero as Record<string, unknown>)?.hp_current).toBeGreaterThan(0);
    expect(secondWindEntry!.event.result).toContain(`Second Wind restores ${secondWindBeat.healing} HP`);

    await nav.getByRole('button', { name: /Adventure|Hra|Dobrodružství/i }).click();
    await expect(page.getByRole('log', { name: /Adventure journal|Deník dobrodružství/i })).toBeVisible();

    expect(
      afterBossJournal,
      'Action Surge must fire as an extra action in a real combat',
    ).toMatch(/Action Surge!/);

    // Boss path starts with Surge ready after short rest — expect another use or prior descent use.
    const bossSlice = bossSliceJournal;
    expect(
      /Action Surge!/.test(bossSlice) || surgedDuringDescent,
      'Action Surge must resolve in a real combat on this playthrough',
    ).toBeTruthy();

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBe(true);
    const reportJournal = await journalBlob(request, token, characterId!);
    expect(reportJournal).toMatch(/hush gold|IOU|paper trail|hard justice|refused the wounded/i);

    const beforeReloadState = await fetchCharacterState(request, token, characterId!);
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
    expect(kept.fighting_style).toBe('dueling');
    expect(kept.character_class).toBe('fighter');
    expect(kept.name).toBe(FIGHTER_NAME);
    expect(kept.level).toBeGreaterThanOrEqual(3);
    expect(kept.second_wind_available).toBe(beforeReloadState.second_wind_available);
    const keptHp = kept.hp ?? 0;
    const keptMax = kept.max_hp ?? keptHp;
    expect(keptHp).toBeGreaterThan(0);
    expect(keptHp).toBeLessThanOrEqual(keptMax);
    const keptInv = (kept.inventory ?? []).map((item) => String(item).toLowerCase());
    expect(keptInv.some((item) => item.includes('shortsword'))).toBeTruthy();
    expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);
    const eventsAfterReload = await fetchCharacterEvents(request, token, characterId!, 160);
    const keptSecondWindEvent = eventsAfterReload.find((event) => event.id === secondWindEntry!.event.id);
    expect(keptSecondWindEvent, 'Reload must preserve the engine event that spent Second Wind').toBeDefined();
    expect(keptSecondWindEvent!.resolution?.beats).toContainEqual(secondWindBeat);

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[fighter-dueling-finish] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    throw error;
  }
});
