/**
 * Phase 3A — Generalized Open Intent at Bandit Camp (primary Mini App journey).
 *
 * Fresh Rogue via UI → bell unlock via UI → Bandit Camp free-text approaches
 * (persuade / sneak — not chip labels) → engine skill challenge →
 * bandit_shrine_evidence → Caldus vault_briefed_bandits (visible) → Corridor Mara
 * Chorus-tip chip → reload keeps both.
 *
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Playwright ≠ Telegram WebView. Name must stay Liora.
 */
import { expect, test } from '@playwright/test';
import {
  BANDIT_SOCIAL_SKILL_SUCCESS_BEAT,
  fetchCharacterEvents,
  fetchCharacterState,
  journalHasResolutionBeat,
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
  reloadAndSyncTelegramToken,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const HERO_NAME = 'Liora';
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

/** Natural phrasing — never the exact chip / catalog string. Explicit skills only. */
const FREE_TEXT_APPROACHES = [
  'I calmly persuade the captain to let me walk through the camp.',
  'I sneak quietly past the sentries between the tents.',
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

    await expect.poll(() => page.evaluate(() => localStorage.getItem('app_locale'))).toBe('en');
    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.character_class).toBe('rogue');
    expect(state.name).toBe(HERO_NAME);
    expect(state.narration_language).toBe('en');
    expect(state.quest_flags?.bandit_shrine_evidence).toBeFalsy();
    expect(state.quest_flags?.vault_briefed_bandits).toBeFalsy();

    await completeBellQuestViaUi(page, request, token, characterId!);
    phase('vault_unlocked');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_unlocked).toBe(true);

    await mapTravelHandlingCombat(page, request, token, characterId!, /Goblin Market|Gobliní trh/i);
    await mapTravelHandlingCombat(page, request, token, characterId!, /Bandit Camp|Tábor bandit/i);
    phase('bandit_camp');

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
    for (let attempt = 0; attempt < 10 && !state.quest_flags?.bandit_shrine_evidence; attempt += 1) {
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

      if (
        !state.quest_flags?.bandit_social_challenge_done
      ) {
        usedApproach = FREE_TEXT_APPROACHES[0]!;
        await submitAdventureAction(page, usedApproach);
      } else if (!state.quest_flags?.bandit_stealth_challenge_done) {
        usedApproach = FREE_TEXT_APPROACHES[1]!;
        await submitAdventureAction(page, usedApproach);
      } else {
        // Both free-text skill routes spent without evidence — last resort combat.
        usedApproach = 'attack the bandit captain';
        await submitAdventureAction(page, usedApproach);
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
    phase('evidence');

    const events = await fetchCharacterEvents(request, token, characterId!, 100);
    const skillSuccess = journalHasResolutionBeat(events, BANDIT_SOCIAL_SKILL_SUCCESS_BEAT);
    expect(
      skillSuccess,
      'Evidence must come from an authoritative free-text skill success, not only killing the captain',
    ).toBeTruthy();
    const resolvedAction = events.find(event => event.action.trim() === usedApproach);
    expect(resolvedAction, 'the English free-text action must be stored as an API event').toBeTruthy();
    expect(
      `${resolvedAction?.action ?? ''}\n${resolvedAction?.result ?? ''}`,
      'English API event must not fall back to Czech-only text',
    ).not.toMatch(/[áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]/u);
    expect(
      usedApproach === FREE_TEXT_APPROACHES[0] || usedApproach === FREE_TEXT_APPROACHES[1] || skillSuccess,
      `Last approach should be free-text when skill succeeded (last=${usedApproach})`,
    ).toBeTruthy();

    await presentLedgerToCaldusViaUi(page, request, token, characterId!);
    phase('caldus');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.vault_briefed_bandits).toBe(true);
    expect(state.quest_flags?.bandit_shrine_evidence).toBe(true);

    const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journal).toContainText(/Caldus|bandit|ledger|doklad|fence|shrine goods/i, {
      timeout: 45_000,
    });
    // Cross-location: Caldus briefing changes Corridor options + Mara talk.
    await mapTravelHandlingCombat(page, request, token, characterId!, /Sunken Corridor|Potopen|Chodb/i);
    token = await apiTelegramToken(request, initData);
    await expect(page.locator('[data-interaction-id="corridor.press_vault_chorus_tip"]')).toBeVisible({
      timeout: 20_000,
    });
    await submitAdventureAction(page, 'talk to Mara');
    await expect(journal).toContainText(/chorus|wisdom|vault|Caldus/i, { timeout: 45_000 });
    phase('corridor-chorus');

    token = await reloadAndSyncTelegramToken(page, initData);
    await resumeAdventureAfterReload(page);
    const reloaded = await fetchCharacterState(request, token, characterId!);
    expect(reloaded.quest_flags?.bandit_shrine_evidence).toBe(true);
    expect(reloaded.quest_flags?.vault_briefed_bandits).toBe(true);
    expect(reloaded.inventory?.some((item) => /shrine goods ledger/i.test(String(item)))).toBeTruthy();
    await expect(page.locator('[data-interaction-id="corridor.press_vault_chorus_tip"]')).toBeVisible({
      timeout: 20_000,
    });

    const journalAfter = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    await expect(journalAfter).toContainText(/Caldus|bandit|ledger|doklad|fence|shrine goods|chorus|wisdom/i, {
      timeout: 45_000,
    });
    const reloadEvents = await fetchCharacterEvents(request, token, characterId!, 100);
    expect(journalHasResolutionBeat(reloadEvents, BANDIT_SOCIAL_SKILL_SUCCESS_BEAT)).toBeTruthy();
    phase('reload');
  } catch (err) {
    dump(String(err));
    throw err;
  }
});
