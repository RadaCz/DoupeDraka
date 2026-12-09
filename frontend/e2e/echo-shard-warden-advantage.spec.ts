/**
 * Optional Echo-shard vault spend → first Bell Warden attack advantage.
 *
 * Edda: Fighter → Chapter One spine via UI → crypt Echo shard → spend on vault
 * bells → Bell Warden under existing gates → structured attack beat shows
 * advantage + advantage_sources=bell_weakness → chapter_one_complete → reload.
 *
 * Primary paths leave the shard unspent; this proves the optional prep path.
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Playwright ≠ Telegram WebView. Name must stay Edda.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
} from './chapter-one-e2e-helpers.ts';
import {
  claimCryptRelicViaUi,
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
  spendEchoShardOnVaultBellsViaUi,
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

const FIGHTER_NAME = 'Edda';

function firstBellWeaknessAttack(
  events: Array<{ resolution?: Record<string, unknown> | null }>,
): Record<string, unknown> | null {
  for (const event of events) {
    const resolution = (event.resolution ?? {}) as Record<string, unknown>;
    const beats = Array.isArray(resolution.beats)
      ? (resolution.beats as Record<string, unknown>[])
      : [];
    for (const beat of beats) {
      if (beat.kind !== 'attack' || beat.actor === 'enemy') continue;
      const sources = Array.isArray(beat.advantage_sources)
        ? (beat.advantage_sources as string[])
        : [];
      if (!sources.includes('bell_weakness')) continue;
      const roll = (beat.attack_roll ?? {}) as Record<string, unknown>;
      if (roll.advantage === true) return beat;
    }
  }
  return null;
}

test('Echo shard vault spend shows Warden first-attack advantage in beats', async ({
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
    console.error(`[echo-shard-warden-advantage] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.echoShardWardenAdvantage + testInfo.workerIndex;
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
    expect(state.name).toBe(FIGHTER_NAME);
    expect(state.character_class).toBe('fighter');
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    await claimCryptRelicViaUi(page, request, token, characterId!);
    phase('crypt_relic');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.crypt_relic_claimed).toBe(true);
    expect((state.inventory ?? []).some((item) => /echo shard/i.test(String(item)))).toBeTruthy();

    const mid = await reloadMidAdventureAndContinueToMarket(page, request, initData, characterId!);
    token = mid.token;
    phase('mid_reload');
    state = await fetchCharacterState(request, token, characterId!);
    expect((state.inventory ?? []).some((item) => /echo shard/i.test(String(item)))).toBeTruthy();

    await completeBanditEvidenceAndRefuseViaUi(page, request, token, characterId!);
    phase('bandit');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);

    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('ledger');

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect((state.inventory ?? []).some((item) => /echo shard/i.test(String(item)))).toBeTruthy();

    await spendEchoShardOnVaultBellsViaUi(page, request, token, characterId!);
    phase('echo_spend');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.warden_bell_weakness).toBe(true);
    expect(state.quest_flags?.warden_bell_weakness_spent).toBeFalsy();
    expect((state.inventory ?? []).some((item) => /echo shard/i.test(String(item)))).toBeFalsy();

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    await page.reload();
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.warden_bell_weakness).toBe(true);

    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('warden');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.chapter_one_complete).toBe(true);
    expect(state.quest_flags?.warden_bell_weakness_spent).toBe(true);

    const events = await fetchCharacterEvents(request, token, characterId!, 200);
    const weaknessBeat = firstBellWeaknessAttack(events);
    expect(
      weaknessBeat,
      'First Echo-prep Warden attack must record advantage + advantage_sources=bell_weakness',
    ).toBeTruthy();
    const roll = (weaknessBeat!.attack_roll ?? {}) as Record<string, unknown>;
    expect(roll.advantage).toBe(true);
    expect(typeof roll.second_d20 === 'number' || roll.second_d20 == null).toBeTruthy();

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus');
    await reloadAndAssertChapterComplete(page, request, initData, characterId!);
    phase('reload');
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.chapter_one_complete).toBe(true);
    expect(state.quest_flags?.warden_bell_weakness_spent).toBe(true);
  } catch (err) {
    dump(err instanceof Error ? err.message : String(err));
    throw err;
  }
});
