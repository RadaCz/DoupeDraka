/**
 * Phase 2 Cleric Vertical Finish — primary Mini App journey.
 *
 * Heloise: fresh Human Cleric → Chapter One spine via UI → natural level 2+
 * unlocks Channel Divinity → Forgotten Crypt skeleton → Turn Undead + Sacred Flame
 * → Bell Warden under existing gates with Bless concentration still on the Chorus
 * → engine `chapter_one_complete` → Caldus Warden report (refuse/IOU echo) →
 * reload keeps report residue.
 *
 * Auth + read-only state only. No API story/inventory/XP/flag seeds.
 * Playwright ≠ Telegram WebView. Name must stay Heloise.
 */
import { expect, test, type Page } from '@playwright/test';
import {
  fetchCharacterEvents,
  fetchCharacterJournalText,
  fetchCharacterState,
  syncPlayScreen,
} from './chapter-one-e2e-helpers.ts';
import {
  completeBanditEvidenceAndRefuseViaUi,
  completeBellQuestViaUi,
  completeVaultDescentViaUi,
  defeatBellWardenViaUiOnly,
  dismissTurnMomentIfPresent,
  mapTravelHandlingCombat,
  presentLedgerToCaldusViaUi,
  recoverAtSafeHubViaUi,
  reloadAndAssertChapterComplete,
  reloadMidAdventureAndContinueToMarket,
  reportWardenVictoryToCaldusViaUi,
  resolveOpenCombatViaUi,
  resumeAdventureAfterReload,
  submitAdventureAction,
  tryClickOverviewResume
} from './chapter-one-complete-ui-helpers.ts';
import {
  apiTelegramToken,
  completeWizardCleric,
  mockTelegramWebApp,
  mockTelegramWebAppReturning,
  playStreamResponse,
  signedTelegramInitData,
  waitForAdventureComposerReady,
} from './telegram.ts';
import { E2E_TELEGRAM_ID } from './test-config.ts';

test.describe.configure({ mode: 'serial' });
test.setTimeout(300_000);

const CLERIC_NAME = 'Heloise';

async function journalBlob(
  request: Parameters<typeof fetchCharacterJournalText>[0],
  token: string,
  characterId: string,
) {
  const events = await fetchCharacterEvents(request, token, characterId, 160);
  const fromEvents = events.map((row) => row.result ?? '').join('\n');
  const fromText = await fetchCharacterJournalText(request, token, characterId, 160);
  return `${fromEvents}\n${fromText}`;
}

async function clickCombatId(page: Page, actionId: string) {
  const screen = page.locator('section.combat-screen, section.game-screen').first();
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 90_000 });
  const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  await expect(deck).toBeVisible({ timeout: 20_000 });
  const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
  await expect(button).toBeVisible({ timeout: 15_000 });
  await expect(button).toBeEnabled({ timeout: 15_000 });
  await dismissTurnMomentIfPresent(page);
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 30_000 });
  const seen: string[] = [];
  const onReq = (req: { url: () => string; method: () => string }) => {
    if (req.method() === 'POST' && req.url().includes('/actions')) seen.push(req.url());
  };
  page.on('request', onReq);
  try {
    await button.scrollIntoViewIfNeeded();
    const responsePromise = page.waitForResponse(
      (response) => response.url().includes('/actions/stream') && response.request().method() === 'POST',
      { timeout: 120_000 },
    );
    await button.click({ trial: false }).catch(async () => {
      await button.evaluate((el: HTMLButtonElement) => el.click());
    });
    const response = await responsePromise;
    if (!response.ok()) {
      throw new Error(`combat stream HTTP ${response.status()} for ${actionId}`);
    }
  } catch (error) {
    throw new Error(
      `clickCombatId(${actionId}) failed; actionPosts=${seen.length} urls=${seen.join('|') || 'none'} `
      + `detail=${error instanceof Error ? error.message : String(error)}`,
    );
  } finally {
    page.off('request', onReq);
  }
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
}

test('Cleric primary: Channel Turn Undead + Sacred Flame through chapter_one_complete', async ({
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
    console.error(`[cleric-channel-finish] FAIL ${reason} | ${timings.join(' ')}`);
  };

  const telegramId = E2E_TELEGRAM_ID.clericChannelFinish + testInfo.workerIndex;
  const initData = signedTelegramInitData(telegramId);
  phase('start');

  try {
    await mockTelegramWebApp(page, initData);
    await page.goto('/');
    await completeWizardCleric(page, CLERIC_NAME);
    await waitForAdventureComposerReady(page);
    phase('wizard');

    const characterId = await page.evaluate(() => localStorage.getItem('active_character_id'));
    expect(characterId).toBeTruthy();
    let token = await apiTelegramToken(request, initData);

    let state = await fetchCharacterState(request, token, characterId!);
    expect(state.character_class).toBe('cleric');
    expect(state.name).toBe(CLERIC_NAME);
    expect(state.divine_domain || 'life').toMatch(/life/i);
    expect(state.level).toBe(1);
    expect(state.quest_flags?.chapter_one_complete).toBeFalsy();
    const kit = [...(state.known_spells ?? []), ...(state.prepared_spells ?? [])];
    expect(kit.some((name) => name.toLowerCase() === 'sacred flame')).toBeTruthy();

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
    await completeVaultDescentViaUi(page, request, token, characterId!);
    phase('vault_descent');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.level).toBeGreaterThanOrEqual(3);
    expect(state.channel_divinity_available, 'Channel Divinity unlocks by natural level 2+').toBe(true);

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    if (!state.channel_divinity_available) {
      await submitAdventureAction(page, 'rest');
      token = await apiTelegramToken(request, initData);
      state = await fetchCharacterState(request, token, characterId!);
    }
    expect(state.channel_divinity_available).toBe(true);

    // Fresh Mini App session before the undead proof fight (same pattern as Fighter→Warden).
    await mockTelegramWebAppReturning(page, initData);
    await page.reload();
    await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.channel_divinity_available).toBe(true);

    await mapTravelHandlingCombat(
      page,
      request,
      token,
      characterId!,
      /Forgotten Crypt|Zapomenut/i,
    );
    phase('crypt');
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')).toBeTruthy();
    expect(state.in_combat).toBeFalsy();
    expect(state.channel_divinity_available).toBe(true);

    await submitAdventureAction(page, 'attack the skeleton');
    await syncPlayScreen(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.in_combat, 'Named crypt skeleton must open combat').toBe(true);
    expect(state.combatant?.name ?? '').toMatch(/skeleton/i);

    // "attack the skeleton" also spends the opening action — advance until Channel is usable.
    async function endTurnIfNeeded(): Promise<void> {
      const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
      // Footer End turn is a plain button (no data-combat-action-id).
      const endTurn = deck.getByRole('button', { name: /^End turn\b|^Konec tahu\b/i });
      if (await endTurn.isVisible().catch(() => false) && await endTurn.isEnabled().catch(() => false)) {
        await dismissTurnMomentIfPresent(page);
        const stream = playStreamResponse(page);
        await endTurn.scrollIntoViewIfNeeded();
        await endTurn.click({ force: true });
        await stream;
        await dismissTurnMomentIfPresent(page);
        await syncPlayScreen(page);
      }
    }

    async function awaitActionReady(actionId: string): Promise<void> {
      const deck = page.getByRole('group', { name: /combat actions|bojové akce/i });
      for (let guard = 0; guard < 6; guard += 1) {
        token = await apiTelegramToken(request, initData);
        state = await fetchCharacterState(request, token, characterId!);
        if (!state.in_combat) return;
        // takeAction silently no-ops at 0 HP — never wait on a fallen hero.
        if ((state.hp ?? 0) <= 0) {
          const revive = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
          if (await revive.isVisible().catch(() => false)) {
            await revive.click();
            await syncPlayScreen(page);
          }
          return;
        }
        await syncPlayScreen(page);
        const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
        if (await button.isVisible().catch(() => false) && await button.isEnabled().catch(() => false)) {
          return;
        }
        await endTurnIfNeeded();
      }
      await expect(
        deck.locator(`[data-combat-action-id="${actionId}"]`).first(),
        `${actionId} must become enabled on a fresh player action`,
      ).toBeEnabled({ timeout: 5_000 });
    }

    await awaitActionReady('turn_undead');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.in_combat, 'must still be fighting the skeleton for Channel').toBe(true);
    expect(state.channel_divinity_available).toBe(true);
    expect(state.hp ?? 0, 'fallen heroes cannot fire Channel (App.takeAction no-ops)').toBeGreaterThan(0);

    // Mid-combat reload refreshes Mini App Bearer (401 on class-power POSTs otherwise).
    // Do this only once Turn Undead is already enabled so we can click immediately after resume.
    await page.reload();
  await tryClickOverviewResume(page);
    await syncPlayScreen(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.in_combat).toBe(true);
    expect(state.channel_divinity_available).toBe(true);
    expect(state.hp ?? 0).toBeGreaterThan(0);
    // Sacred Flame cantrip floor first (same fresh action window), then Channel next turn.
    const castSpell = page.locator('[data-combat-action-id="abilities"]');
    await expect(castSpell).toBeVisible({ timeout: 15_000 });
    if ((await castSpell.getAttribute('aria-expanded')) !== 'true') {
      await castSpell.click();
    }
    await clickCombatId(page, 'spell-Sacred Flame');
    phase('sacred_flame');
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);

    // Channel needs a live undead fight with a fresh action. Re-open skeleton if SF ended it.
    if (!state.in_combat) {
      await submitAdventureAction(page, 'attack the skeleton');
      await syncPlayScreen(page);
      token = await apiTelegramToken(request, initData);
    }
    await awaitActionReady('turn_undead');
    // Refresh combat UI before Channel — preserve Telegram session across reload.
    await mockTelegramWebAppReturning(page, initData);
    await page.reload();
    await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
    await tryClickOverviewResume(page);
    await syncPlayScreen(page);
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    if (!state.in_combat) {
      await submitAdventureAction(page, 'attack the skeleton');
      await syncPlayScreen(page);
      token = await apiTelegramToken(request, initData);
      await awaitActionReady('turn_undead');
      await mockTelegramWebAppReturning(page, initData);
      await page.reload();
      await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
      await tryClickOverviewResume(page);
      await syncPlayScreen(page);
      token = await apiTelegramToken(request, initData);
    }
    expect(state.channel_divinity_available ?? (await fetchCharacterState(request, token, characterId!)).channel_divinity_available).toBe(true);
    await expect(page.locator('[data-combat-action-id="turn_undead"]').first()).toBeEnabled({
      timeout: 20_000,
    });
    await clickCombatId(page, 'turn_undead');
    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.channel_divinity_available).toBe(false);
    phase('turn_undead');

    token = await apiTelegramToken(request, initData);
    state = await fetchCharacterState(request, token, characterId!);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId!);
    }
    phase('skeleton_cleared');

    const afterChannelJournal = await journalBlob(request, token, characterId!);
    expect(
      afterChannelJournal,
      'Turn Undead must resolve through the engine on this playthrough',
    ).toMatch(/Channel Divinity: Turn Undead/);
    expect(
      afterChannelJournal,
      'Sacred Flame must appear as an engine combat cast on this playthrough',
    ).toMatch(/Sacred Flame/i);

    // Fresh Mini App session before hub recover / pit — preserve character id across reload.
    await mockTelegramWebAppReturning(page, initData);
    await page.reload();
    await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);

    await recoverAtSafeHubViaUi(page, request, token, characterId!);
    token = await apiTelegramToken(request, initData);

    await mockTelegramWebAppReturning(page, initData);
    await page.reload();
    await page.evaluate((id) => localStorage.setItem('active_character_id', id), characterId!);
    await resumeAdventureAfterReload(page);
    token = await apiTelegramToken(request, initData);

    const beforeWardenEvents = await fetchCharacterEvents(request, token, characterId!, 100);
    const beforeWardenEventIds = new Set(beforeWardenEvents.map((event) => event.id));

    token = await defeatBellWardenViaUiOnly(page, request, token, characterId!, initData);
    phase('boss');

    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.chapter_one_complete).toBe(true);
    expect(state.character_class).toBe('cleric');
    expect(state.in_combat).toBeFalsy();

    // Life Domain Bless is SRD-shaped concentration: cast on the approach or the
    // opening Warden turn, then still active when Bell Chorus resolves.
    const afterWardenEvents = await fetchCharacterEvents(request, token, characterId!, 160);
    const wardenEvents = afterWardenEvents.filter((event) => !beforeWardenEventIds.has(event.id));
    const wardenBeats = wardenEvents.flatMap((event) => {
      const resolution = (event.resolution ?? {}) as Record<string, unknown>;
      const beats = Array.isArray(resolution.beats) ? resolution.beats as Record<string, unknown>[] : [];
      return beats;
    });
    const pitJournal = wardenEvents.map((event) => event.result ?? '').join('\n');
    const blessEffect = wardenBeats.find((beat) =>
      beat.kind === 'spell_effect'
      && String(beat.spell_name || '').toLowerCase() === 'bless'
      && beat.concentration_effect === 'bless'
      && Number(beat.bonus) > 0);
    const chorusSave = wardenBeats.find((beat) =>
      beat.kind === 'saving_throw'
      && beat.source_id === 'bell_warden_bell_chorus');
    expect(chorusSave, 'Bell Chorus Wisdom save must fire on the Warden fight').toBeTruthy();
    const chorusRoll = chorusSave?.roll as Record<string, unknown> | undefined;
    expect(chorusRoll, 'Chorus save must carry the resolver roll').toBeTruthy();
    const chorusBreakdown = Array.isArray(chorusRoll!.modifier_breakdown)
      ? chorusRoll!.modifier_breakdown as Array<{ source?: string; value?: number }>
      : [];
    expect(
      chorusBreakdown.some((part) => part.source === 'bless' && Number(part.value) > 0),
      'Bless concentration must still be active when Bell Chorus resolves',
    ).toBe(true);
    // Approach-fight Bless (kobold en route) or opening-turn Bless both count when
    // the cast is in this pit window or the Chorus breakdown already proved it.
    expect(
      Boolean(blessEffect)
        || /Bless: \+\d+ to attacks and saving throws/.test(pitJournal)
        || chorusBreakdown.some((part) => part.source === 'bless'),
      'Warden path must record Bless cast text/beat or Chorus bless bonus',
    ).toBeTruthy();

    await reportWardenVictoryToCaldusViaUi(page, request, token, characterId!);
    phase('caldus_report');
    state = await fetchCharacterState(request, token, characterId!);
    expect(state.quest_flags?.caldus_warden_victory_reported).toBe(true);
    expect(state.quest_flags?.mc_refused_bandit).toBe(true);
    const reportJournal = await journalBlob(request, token, characterId!);
    expect(reportJournal).toMatch(/hush gold|IOU|paper trail|hard justice|refused the wounded/i);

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
    expect(kept.character_class).toBe('cleric');
    expect(kept.name).toBe(CLERIC_NAME);
    expect(kept.level).toBeGreaterThanOrEqual(3);
    const keptHp = kept.hp ?? 0;
    const keptMax = kept.max_hp ?? keptHp;
    expect(keptHp).toBeGreaterThan(0);
    expect(keptHp).toBeLessThanOrEqual(keptMax);
    expect(await page.evaluate(() => localStorage.getItem('active_character_id'))).toBe(characterId);

    const order = Object.keys(marks);
    const timings = order.map((key, index) => {
      const end = index + 1 < order.length ? marks[order[index + 1]!]! : Date.now();
      return `${key}=${((end - marks[key]!) / 1000).toFixed(1)}s`;
    });
    console.info(`[cleric-channel-finish] ${timings.join(' ')}`);
  } catch (error) {
    dump(error instanceof Error ? error.message : String(error));
    throw error;
  }
});
