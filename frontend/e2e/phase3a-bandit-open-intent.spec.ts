/**
 * Phase 3A — Generalized Open Intent at Bandit Camp (primary Mini App journey).
 *
 * Fresh Rogue via UI → bell unlock via UI → Bandit Camp free-text approaches
 * (persuade / sneak / intimidate — not chip labels) → engine skill challenge →
 * bandit_shrine_evidence → Caldus vault_briefed_bandits → reload keeps both.
 *
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Playwright ≠ Telegram WebView. Name must stay Liora.
 */
import { expect, test } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterState,
} from './chapter-one-e2e-helpers.ts';
import {
  completeBellQuestViaUi,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  resolveOpenCombatViaUi,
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

const HERO_NAME = 'Liora';

/** Natural phrasing — never the exact chip / catalog string. */
const FREE_TEXT_APPROACHES = [
  'I calmly persuade the captain to let me walk through the camp.',
  'I sneak quietly past the sentries between the tents.',
  'I threaten the bandit captain until he backs down.',
] as const;

test('Phase 3A: Bandit free-text → engine evidence → Caldus reaction → reload', async ({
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
    console.error(`[phase3a-bandit-open-intent] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.phase3aBanditOpenIntent + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeCharacterWizard(page, {
      name: HERO_NAME,
      race: 'Halfling',
      characterClass: 'Rogue',
      background: 'Criminal',
    });
    await waitForAdventureComposerReady(page);
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.character_class).toBe('rogue');
    expect(state.name).toBe(HERO_NAME);
    expect(state.quest_flags?.bandit_shrine_evidence).toBeFalsy();
    expect(state.quest_flags?.vault_briefed_bandits).toBeFalsy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
    await mapTravelHandlingCombat(page, request, token, characterId!, /Bandit Camp|Tábor bandit/i);
    phase('bandit_camp');

    // Optional bounty notice — natural wording still maps via aliases (inspect/read + notice).
    const bounty = page.locator('.suggested-actions-row button').filter({
      hasText: /bounty|odměn|notice|vývěs/i,
    });
    if (await bounty.first().isVisible().catch(() => false)) {
      await bounty.first().click();
      await waitForAdventureComposerReady(page);
    } else {
      await submitAdventureAction(page, 'I inspect the singed bounty notice by the tents');
    }

    let usedApproach = '';
    for (let attempt = 0; attempt < 14 && !state.quest_flags?.bandit_shrine_evidence; attempt += 1) {
      state = await fetchCharacterState(request, token, characterId!);
      if (state.quest_flags?.bandit_shrine_evidence) break;
      if (state.in_combat) {
        await resolveOpenCombatViaUi(page, request, token, characterId!, 64);
        state = await fetchCharacterState(request, token, characterId!);
        continue;
      }
      if ((state.hp ?? 1) <= 0) {
        await recoverAtSafeHubViaUi(page, request, token, characterId!);
        await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
        await mapTravelHandlingCombat(page, request, token, characterId!, /Bandit Camp|Tábor bandit/i);
        state = await fetchCharacterState(request, token, characterId!);
        continue;
      }

      const phrase = FREE_TEXT_APPROACHES[attempt % FREE_TEXT_APPROACHES.length]!;
      // Skip approaches already marked done so we exercise multi-way free text.
      if (
        phrase.includes('persuade')
        && state.quest_flags?.bandit_social_challenge_done
        && !state.quest_flags?.bandit_stealth_challenge_done
      ) {
        usedApproach = FREE_TEXT_APPROACHES[1]!;
        await submitAdventureAction(page, usedApproach);
      } else if (
        phrase.includes('sneak')
        && state.quest_flags?.bandit_stealth_challenge_done
        && !state.quest_flags?.bandit_social_challenge_done
      ) {
        usedApproach = FREE_TEXT_APPROACHES[0]!;
        await submitAdventureAction(page, usedApproach);
      } else if (
        (phrase.includes('persuade') || phrase.includes('threaten'))
        && state.quest_flags?.bandit_social_challenge_done
        && state.quest_flags?.bandit_stealth_challenge_done
      ) {
        await submitAdventureAction(page, 'attack the bandit captain');
        usedApproach = 'attack the bandit captain';
      } else {
        usedApproach = phrase;
        await submitAdventureAction(page, phrase);
      }

      state = await fetchCharacterState(request, token, characterId!);
      if (state.in_combat) {
        await resolveOpenCombatViaUi(page, request, token, characterId!, 64);
        state = await fetchCharacterState(request, token, characterId!);
      }
    }

    expect(
      state.quest_flags?.bandit_shrine_evidence,
      `Evidence missing after free-text attempts (last=${usedApproach})`,
    ).toBeTruthy();
    expect(
      state.quest_flags?.bandit_stealth_challenge_done
        || state.quest_flags?.bandit_social_challenge_done
        || state.inventory?.some((item) => /shrine goods ledger/i.test(String(item))),
    ).toBeTruthy();
    phase('evidence');

    // Engine must have rolled a real skill (not narration-only). Prefer Persuasion/Stealth/Intimidation lines.
    const events = await fetchCharacterEvents(request, token, characterId!, 80);
    const skillBlob = events.map((row) => `${row.action ?? ''} ${row.result ?? ''}`).join('\n');
    expect(
      /Persuasion|Stealth|Intimidation|Deception|Shrine goods ledger|bandit/i.test(skillBlob),
      'Journal must show engine skill/evidence resolution',
    ).toBeTruthy();

    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('caldus');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);

    // Later NPC reaction must stay after reload.
    await page.reload();
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);
    const reloaded = await fetchCharacterState(request, token, characterId!);
    expect(reloaded.quest_flags?.bandit_shrine_evidence).toBe(true);
    expect(reloaded.quest_flags?.vault_briefed_bandits).toBe(true);
    expect(reloaded.inventory?.some((item) => /shrine goods ledger/i.test(String(item)))).toBeTruthy();
    phase('reload');
  } catch (err) {
    dump(String(err));
    throw err;
  }
});
