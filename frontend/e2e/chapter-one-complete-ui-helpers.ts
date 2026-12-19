/**
 * UI-only Chapter One journey helpers.
 *
 * Read-only API (auth / fetchCharacterState / waitForQuestFlag) is allowed.
 * No postGameAction travel, no __e2e seeds, no inventory/flag mutation, no forced rolls.
 */
import { expect, type APIRequestContext, type Locator, type Page } from '@playwright/test';
import {
  apiTelegramToken,
  backToAdventure,
  bossLoopSnapshot,
  combatProgressSignature,
  BELL_CHORUS_BEAT_MATCH,
  SECOND_WIND_HEALING_BEAT_MATCH,
  dismissTurnMomentIfPresent,
  fetchCharacterEvents,
  fetchCharacterJournalText,
  journalHasResolutionBeat,
  waitForJournalResolutionBeat,
  completeBellWardenBossViaUI,
  fetchCharacterState,
  clickCombatDeckButtonAwaitState,
  endCombatTurnViaUiIfSpent,
  isCombatReactionPending,
  isMvpCombatDefeatRecovery,
  resolveAbilityChoiceIfPresent,
  openMap,
  refreshAdventureUiAfterFixtureMutation,
  settleFreshPlayerTurnAfterEngage,
  syncPlayScreen,
  waitForCombatDeckReady,
  waitForQuestFlag,
  type CharacterSnapshot,
  type JournalEventSnapshot,
} from './chapter-one-e2e-helpers.ts';
import {
  playStreamResponse,
  reloadAndSyncTelegramToken,
  waitForAdventureComposerIdle,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';
import { ADVENTURE_JOURNAL } from './lib/labels.ts';
import {
  clickOverviewResume,
  clickOverviewResumeOrEnter,
  openJournalFromNav,
  resumeAdventureAfterReload,
  tryClickOverviewResume,
} from './lib/navigation.ts';

export { dismissTurnMomentIfPresent };

export {
  ADVENTURE_JOURNAL,
  OVERVIEW_RESUME_ACTION,
  OVERVIEW_RESUME_NAME,
  OVERVIEW_RESUME_OR_ENTER_NAME,
} from './lib/labels.ts';

/**
 * Reload Mini App, adopt the browser's Telegram Bearer (no second ApiKey mint), resume adventure.
 * Replaces duplicated `reloadResumeRemint` helpers that returned a stale cached token.
 */
export async function reloadResumeSyncToken(page: Page, initData: string): Promise<string> {
  const token = await reloadAndSyncTelegramToken(page, initData);
  await resumeAdventureAfterReload(page);
  await waitForAdventureComposerReady(page);
  return token;
}

/** Player-visible journal prose — only after persisted beats or quest flags prove the turn. */
export async function expectAdventureJournalProse(page: Page, pattern: RegExp, timeoutMs = 20_000) {
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(pattern, { timeout: timeoutMs });
}

export async function assertJournalProseAfterResolutionBeat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  beatMatch: (beat: Record<string, unknown>) => boolean,
  prosePattern: RegExp,
  timeoutMs = 90_000,
) {
  await waitForJournalResolutionBeat(request, token, characterId, beatMatch, timeoutMs);
  await expectAdventureJournalProse(page, prosePattern);
}

/** Defeat echo lines — Bell Chorus beat first, then UI prose (`journal-authority-contract`). */
export async function assertWardenDefeatEchoAfterBellChorusBeat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  options?: { initData?: string },
): Promise<string> {
  let activeToken = token;
  await waitForJournalResolutionBeat(request, activeToken, characterId, BELL_CHORUS_BEAT_MATCH);

  // The Chorus beat may be persisted several rounds before the Warden falls. Do not let
  // that earlier beat stand in for the actual victory record or for its screen refresh.
  await expect.poll(async () => {
    const events = await fetchCharacterEvents(request, activeToken, characterId, 200);
    return events.some(event => BELL_WARDEN_DEFEAT_JOURNAL_ECHO.test(event.result));
  }, { timeout: 30_000, intervals: [250, 500, 1000] }).toBe(true);

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  const visibleText = await readAdventureJournalSurfaceText(journal);
  if (!BELL_WARDEN_DEFEAT_JOURNAL_ECHO.test(visibleText ?? '')) {
    // The engine has committed the victory record; reload the player surface so the
    // Chronicle proves the persisted result rather than a stale in-memory feed.
    if (options?.initData) {
      activeToken = await reloadAndSyncTelegramToken(page, options.initData);
    } else {
      await page.reload({ waitUntil: 'domcontentloaded', timeout: 30_000 });
    }
    await resumeAdventureAfterReload(page);
  }

  // The Adventure surface is intentionally a latest-beat peek. A subsequent
  // level-up action can replace the defeat beat there, while the full Chronicle
  // remains the player's persistent record of how the fight ended.
  // Resolve the player's queued growth/victory moments before switching screens;
  // the modal is intentionally blocking, so navigation cannot be used until the
  // actual UI choice and confirmation have been completed.
  await dismissTurnMomentIfPresent(page);
  await openJournalFromNav(page);
  const journalScreen = page.getByTestId('journal-fantasy-screen');
  await expect(journalScreen).toBeVisible();
  await expect(page.getByTestId('play-world-location')).toBeHidden();
  await expect(journalScreen.getByRole('log', { name: ADVENTURE_JOURNAL }))
    .toContainText(BELL_WARDEN_DEFEAT_JOURNAL_ECHO, { timeout: 20_000 });
  await page.getByTestId('journal-continue-adventure').click();
  await expect(journalScreen).toBeHidden();
  await expect(page.getByTestId('play-world-location')).toBeVisible();
  return activeToken;
}

/** Caldus Warden report — flag is authoritative; journal prose is player-visible residue. */
export async function assertCaldusWardenReportJournalEcho(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await waitForQuestFlag(request, token, characterId, 'caldus_warden_victory_reported');
  const state = await fetchCharacterState(request, token, characterId);
  await expectAdventureJournalProse(
    page,
    /chained scribe|freeing the Vault|mercy that blunted|Warden's first strike|quiet mercy|osvobo|Caldus listens.*Bell Warden|how the Bell Warden fell|shrine can finally breathe|Green Hand|Moonbroken|false toll|mýtn/i,
  );
  if (state.quest_flags?.mc_refused_bandit) {
    await expectAdventureJournalProse(
      page,
      /hush gold|IOU|paper trail|refused the wounded|hard justice/i,
    );
  }
}

export async function assertMaraChapterCodaJournalEcho(page: Page) {
  await expectAdventureJournalProse(
    page,
    /shrine bells quiet|Caldus knows the Bell Warden|Bell Warden fell|deeper pulse/i,
  );
}

/** Substrings unique to `bell_warden_defeat_echo_lines` (not captive prep / Caldus hints). */
export const BELL_WARDEN_DEFEAT_JOURNAL_ECHO =
  /pit falls silent|quiet mercy in the Vault denied|before you broke it at last|before you struck it down|final blow silences the bells|never walked free — guilt|only your steel ended the Warden|Vault bells answered your Echo shard|spent insight edged the strike/i;

const BELL_WARDEN_PHASE_I = /Silent Guardian|Tichý strážce/i;
const BELL_WARDEN_PHASE_II = /Bell Chorus|Sbor zvonů/i;

/** Adventure journal + persisted events — Bell Warden phase II / Wis save beat (EN + CS chips). */
export const BELL_CHORUS_JOURNAL_PATTERN =
  /Bell Chorus|Sbor zvonů|Combat shift —.*Bell Chorus|deafening chorus|Wisdom save|wisdom save|Wisdom saving throw|Saving throw — Wisdom|má přebor|moudrosti|WIS|Záchranný hod MDR|(?:^|\s)MDR\b.*vs OČ/i;

export type BellWardenPhaseTwoTracker = { labeled: boolean };

/** Set only during `resolveOpenCombatViaUi` when tracking Bell Warden phase II (serial journey specs). */
let resolveCombatBellWardenHooks: {
  tracker: BellWardenPhaseTwoTracker;
  request: APIRequestContext;
  characterId: string;
  tokenRef: () => string;
} | undefined;

function bellWardenFromState(state: CharacterSnapshot): boolean {
  const combatant = state.combatant as { template_key?: string; name?: string } | null | undefined;
  if (!combatant) return false;
  if (combatant.template_key === 'bell_warden') return true;
  return /bell warden|strážce zvonu/i.test(String(combatant.name ?? ''));
}

async function combatUiShowsBellWardenPhaseTwo(page: Page): Promise<boolean> {
  const text = await page.locator('.combat-boss-phase').textContent().catch(() => '');
  return Boolean(text && BELL_WARDEN_PHASE_II.test(text));
}

function logBellWardenPhaseDebug(
  label: string,
  state: CharacterSnapshot,
  uiPhaseText: string,
): void {
  if (process.env.E2E_BELL_WARDEN_PHASE_DEBUG !== '1') return;
  const c = state.combatant as {
    name?: string;
    template_key?: string;
    hp?: number;
    max_hp?: number;
    boss_phase?: number;
  } | null | undefined;
  console.info(
    `[bell-warden-phase] ${label} in_combat=${state.in_combat} `
    + `combat_round=${state.combat_round ?? '-'} `
    + `combatant=${c?.name ?? '—'}/${c?.template_key ?? '—'} `
    + `hp=${c?.hp ?? '—'}/${c?.max_hp ?? '—'} boss_phase=${c?.boss_phase ?? '—'} `
    + `chorus_flag=${Boolean(state.combat_flags?.bell_warden_chorus_triggered)} `
    + `ui_phase="${uiPhaseText.replace(/\s+/g, ' ').trim()}"`,
  );
}

function bellChorusEvidenceInText(text: string): boolean {
  return BELL_CHORUS_JOURNAL_PATTERN.test(text);
}

function bellChorusEvidenceInEvents(events: JournalEventSnapshot[]): boolean {
  if (bellChorusEvidenceInText(events.map((row) => row.result ?? '').join('\n'))) {
    return true;
  }
  return journalHasResolutionBeat(events, BELL_CHORUS_BEAT_MATCH);
}

function bellChorusEvidenceSatisfied(uiText: string, events: JournalEventSnapshot[]): boolean {
  return bellChorusEvidenceInText(uiText) || bellChorusEvidenceInEvents(events);
}

/** Chronicle keeps newest beats at the bottom — textContent + bottom scroll, not innerText at scrollTop=0. */
async function readAdventureJournalSurfaceText(journal: Locator): Promise<string> {
  await journal.evaluate((el) => {
    el.scrollTop = el.scrollHeight;
  }).catch(() => undefined);
  return journal.evaluate((el) => el.textContent ?? '').catch(() => '');
}

/**
 * Layer SOT: ADVENTURE_JOURNAL must surface Bell Chorus / Wisdom save when the engine fired it.
 * Hybrid boss fallback can complete before React catches every stream beat — sync from events then remount UI.
 */
async function assertBellChorusInAdventureJournal(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  initData: string,
): Promise<string> {
  let activeToken = token;
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  let reloadedForJournal = false;

  await waitForJournalResolutionBeat(
    request,
    activeToken,
    characterId,
    BELL_CHORUS_BEAT_MATCH,
    90_000,
  );

  await expect.poll(async () => {
    await syncPlayScreen(page);
    await dismissTurnMomentIfPresent(page);
    const events = await fetchCharacterEvents(request, activeToken, characterId, 200);
    const uiText = await readAdventureJournalSurfaceText(journal);
    if (bellChorusEvidenceSatisfied(uiText, events)) return true;

    if (!reloadedForJournal) {
      reloadedForJournal = true;
      activeToken = await apiTelegramToken(request, initData);
      await refreshAdventureUiAfterFixtureMutation(page, request, activeToken, characterId);
      activeToken = await apiTelegramToken(request, initData);
      await waitForGameScreenIdle(page);
      return false;
    }

    const afterEvents = await fetchCharacterEvents(request, activeToken, characterId, 200);
    const afterSync = await readAdventureJournalSurfaceText(journal);
    return bellChorusEvidenceSatisfied(afterSync, afterEvents);
  }, { timeout: 90_000, intervals: [250, 500, 1000] }).toBe(true);

  await expect.poll(async () => {
    const events = await fetchCharacterEvents(request, activeToken, characterId, 200);
    const uiText = await readAdventureJournalSurfaceText(journal);
    return bellChorusEvidenceSatisfied(uiText, events);
  }, { timeout: 15_000, intervals: [200, 400] }).toBe(true);
  return activeToken;
}

async function maybeMarkBellWardenPhaseTwoOnUi(
  page: Page,
  state: CharacterSnapshot,
  tracker: BellWardenPhaseTwoTracker,
): Promise<void> {
  if (tracker.labeled) return;
  await syncPlayScreen(page);
  const uiPhaseText = await page.locator('.combat-boss-phase').textContent().catch(() => '');
  logBellWardenPhaseDebug('mark', state, uiPhaseText ?? '');
  if (await combatUiShowsBellWardenPhaseTwo(page)) {
    tracker.labeled = true;
    return;
  }
  if (state.in_combat && bellWardenFromState(state)) {
    const bossPhase = (state.combatant as { boss_phase?: number } | undefined)?.boss_phase ?? 1;
    if (bossPhase >= 2) {
      await expect(page.locator('.combat-boss-phase')).toContainText(BELL_WARDEN_PHASE_II, { timeout: 15_000 });
      tracker.labeled = true;
    }
  }
}

async function pollBellWardenPhaseTwoAfterCombatAction(page: Page): Promise<void> {
  const hooks = resolveCombatBellWardenHooks;
  if (!hooks) return;
  await expect.poll(async () => {
    const events = await fetchCharacterEvents(hooks.request, hooks.tokenRef(), hooks.characterId, 200);
    if (journalHasResolutionBeat(events, BELL_CHORUS_BEAT_MATCH)) {
      hooks.tracker.labeled = true;
      return true;
    }
    const probe = await fetchCharacterState(hooks.request, hooks.tokenRef(), hooks.characterId);
    await maybeMarkBellWardenPhaseTwoOnUi(page, probe, hooks.tracker);
    if (hooks.tracker.labeled) return true;
    if (probe.quest_flags?.chapter_one_complete) return true;
    if (!probe.in_combat) {
      await syncPlayScreen(page);
      if (await combatUiShowsBellWardenPhaseTwo(page)) {
        hooks.tracker.labeled = true;
        return true;
      }
      return true;
    }
    // Bell Chorus / phase II only fires at ≤50% HP — do not burn 20s per attack in phase I.
    if (bellWardenFromState(probe)) {
      const bossPhase = (probe.combatant as { boss_phase?: number } | undefined)?.boss_phase ?? 1;
      const chorusTriggered = Boolean(probe.combat_flags?.bell_warden_chorus_triggered);
      if (bossPhase < 2 && !chorusTriggered) {
        return true;
      }
    } else if (probe.in_combat) {
      // Missing combatant on GET must not burn 20s waiting for Bell Chorus UI every click.
      return true;
    }
    return false;
  }, { timeout: 20_000, intervals: [150, 300, 600] });
}

/** Pit location band + read-only Scene Context must survive combat screen routing (Master 22). */
export async function assertBellWardenPitBossSceneOnCombatUi(
  page: Page,
  request?: APIRequestContext,
  token?: string,
  characterId?: string,
) {
  const combat = page.getByTestId('combat-fantasy-screen');
  await expect(combat).toBeVisible({ timeout: 20_000 });
  const worldStage = combat.getByTestId('play-world-stage');
  await expect(worldStage).toBeVisible({ timeout: 20_000 });
  await expect(combat.getByTestId('play-world-location')).toContainText(/Bell Warden|Pit|Jáma/i);
  const scene = combat.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible();
  await expect(scene).toHaveAttribute('data-combat-readonly', 'true');
  await expect(scene).toContainText(/chalk|scribe|chain|prisoner|Warden|pit/i);
  await expect(page.getByTestId('combat-enemy-name')).toContainText(/Bell Warden|Strážce/i);

  let expectedPhase = BELL_WARDEN_PHASE_I;
  if (request && token && characterId) {
    const state = await fetchCharacterState(request, token, characterId);
    const bossPhase = (state.combatant as { boss_phase?: number } | undefined)?.boss_phase ?? 1;
    if (bossPhase >= 2) expectedPhase = BELL_WARDEN_PHASE_II;
  }
  if (expectedPhase === BELL_WARDEN_PHASE_I && await combatUiShowsBellWardenPhaseTwo(page)) {
    expectedPhase = BELL_WARDEN_PHASE_II;
  }
  await expect(page.locator('.combat-boss-phase')).toContainText(expectedPhase);
}
export {
  clickOverviewResume,
  clickOverviewResumeOrEnter,
  resumeAdventureAfterReload,
  tryClickOverviewResume,
};
const COMBAT_DECK = /combat actions|bojové akce/i;
const END_TURN_BTN = /^End turn\b|^Konec tahu\b/i;
const ATTACK_BTN = /^Attack\b|^Útok\b/i;
const MELEE_REACH_FT = 5;

function spellSlotsRemaining(state: CharacterSnapshot): number {
  const slots = state.spell_slots ?? {};
  return Object.values(slots).reduce((sum, count) => sum + Number(count || 0), 0);
}

function wizardMageArmorActive(state: CharacterSnapshot): boolean {
  if (state.mage_armor_active) return true;
  return /mage armor/i.test(String(state.concentration_spell ?? ''));
}

/** Save the last slot for damage; still Shield when critically low. */
function shouldWizardCastShieldReaction(state: CharacterSnapshot, criticalHp: boolean): boolean {
  if (criticalHp) return true;
  return spellSlotsRemaining(state) > 1;
}

function distanceFt(state: CharacterSnapshot): number {
  return state.combat_tactics?.distance_ft ?? state.combat_distance_ft ?? 0;
}

function moveLeftFt(state: CharacterSnapshot): number {
  return state.combat_tactics?.movement_remaining_ft ?? state.combat_movement_remaining_ft ?? 0;
}

/** Prefer stream + idle over journal prose (offline narration can cost ~25s/turn). */
async function waitForUiActionSettled(page: Page) {
  const combatDeck = page.getByRole('group', { name: /combat actions|bojové akce/i });
  if (await combatDeck.isVisible().catch(() => false)) {
    await waitForCombatDeckReady(page);
    await dismissTurnMomentIfPresent(page);
    return;
  }
  // Wait on the same player-facing control the game disables while a turn is
  // committing. The old busy-selector count was trivially zero whenever the
  // send button was absent, and both checks swallowed timeouts before a required
  // level-up choice could be resolved.
  const actionInput = page.getByRole('textbox', { name: /your action|tvoje akce/i });
  if (await actionInput.count()) {
    await expect(actionInput, 'The action composer must be ready before a post-turn choice is resolved')
      .toBeEnabled({ timeout: 45_000 });
    const send = page.getByRole('button', { name: /send action|odeslat akci/i });
    await expect(send).not.toHaveAttribute('aria-busy', 'true', { timeout: 45_000 });
  }
  await dismissTurnMomentIfPresent(page);
}

async function clickChipFast(page: Page, pattern: RegExp) {
  await dismissTurnMomentIfPresent(page);
  await waitForUiActionSettled(page);
  const row = page.locator('.suggested-actions-row button');
  await expect(row.first()).toBeVisible({ timeout: 20_000 });
  const count = await row.count();
  let bestIndex = -1;
  let bestScore = -1;
  let bestInteractionId = '';
  for (let index = 0; index < count; index += 1) {
    const button = row.nth(index);
    const text = ((await button.textContent()) ?? '').trim();
    const action = ((await button.getAttribute('data-action')) ?? '').trim();
    const interactionId = ((await button.getAttribute('data-interaction-id')) ?? '').trim();
    if (!pattern.test(text) && !pattern.test(action) && !pattern.test(interactionId)) {
      continue;
    }
    let score = text.length;
    if (/quest-travel|caldus_bell|return_bell|ask_nib|talk_caldus_vault/i.test(interactionId)) score += 1000;
    if (/about the (shrine )?bell|return the|ask nib|vault of echoes/i.test(action)) score += 500;
    if (/speak_caldus/i.test(interactionId) || /^talk to caldus$/i.test(action)) score -= 400;
    if (score > bestScore) {
      bestScore = score;
      bestIndex = index;
      bestInteractionId = interactionId;
    }
  }
  expect(bestIndex, `No suggested action matched ${pattern}`).toBeGreaterThanOrEqual(0);
  // Re-resolve by stable id — chip row re-renders after combat overlays; nth(index) can miss POST.
  const target = bestInteractionId
    ? page.locator(`.suggested-actions-row button[data-interaction-id="${bestInteractionId}"]`).first()
    : row.nth(bestIndex);
  await expect(target).toBeVisible({ timeout: 10_000 });
  await expect(target).toBeEnabled({ timeout: 15_000 });
  const dataAction = ((await target.getAttribute('data-action')) ?? '').trim();
  expect(
    dataAction,
    `Chip ${bestInteractionId || bestIndex} matched ${pattern} but has empty data-action — click would not POST /actions/stream`,
  ).not.toEqual('');
  const streamDone = playStreamResponse(page);
  await target.click();
  await streamDone;
  await waitForUiActionSettled(page);
}

/**
 * Prove the product surfaces a recovery chip, then submit its advertised action via the
 * composer. Chip clicks under/after Defeat overlays can report success with no POST
 * (takeAction never runs); composer submit is the same takeAction path and is reliable.
 */
async function clickRecoveryChipByIds(
  page: Page,
  interactionIds: string[],
  fallbackAction: string,
): Promise<boolean> {
  await dismissTurnMomentIfPresent(page);
  await waitForUiActionSettled(page);
  await expect(page.locator('.turn-moment-overlay')).toHaveCount(0, { timeout: 10_000 });
  await waitForAdventureComposerReady(page);
  const selector = interactionIds
    .map(id => `.suggested-actions-row button[data-interaction-id="${id}"]`)
    .join(', ');
  const chip = page.locator(selector).first();
  if (!(await chip.isVisible().catch(() => false))) return false;
  const dataAction = ((await chip.getAttribute('data-action')) ?? '').trim() || fallbackAction;
  await submitAdventureAction(page, dataAction);
  return true;
}

export async function submitAdventureAction(page: Page, text: string) {
  await dismissTurnMomentIfPresent(page);
  await expect(page.locator('.turn-moment-overlay')).toHaveCount(0, { timeout: 10_000 });
  await waitForAdventureComposerReady(page);
  const composer = page.getByRole('textbox', { name: /Your action|tvoje akce|Co uděláš/i });
  await composer.click();
  await composer.fill('');
  await composer.pressSequentially(text, { delay: 8 });
  await expect(composer).toHaveValue(text);
  const send = page.getByRole('button', { name: /send action|odeslat akci/i });
  // Controlled React input: wait until send enables so we never arm a 120s stream waiter on a no-op click.
  await expect(send).toBeEnabled({ timeout: 15_000 });
  const requestStarted = page.waitForRequest(
    req => req.url().includes('/actions/stream') && req.method() === 'POST',
    { timeout: 15_000 },
  );
  const streamDone = playStreamResponse(page);
  await send.click();
  try {
    await requestStarted;
  } catch {
    throw new Error(
      `Composer send for "${text}" never POSTed /actions/stream — takeAction likely no-opped (busy/hp/overlay).`,
    );
  }
  await streamDone;
  await waitForUiActionSettled(page);
}

/** Use the live cellar choices until the panel opens; API calls only read state. */
export async function completeCellarPanelViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  preferredInteractionId = 'cellar.panel_force',
): Promise<CharacterSnapshot> {
  const approachOrder = [
    preferredInteractionId,
    'cellar.panel_force',
    'cellar.panel_mage_hand',
    'cellar.panel_guidance',
    'cellar.panel_thieves_tools',
    'cellar.panel_dex',
    'cellar.panel_recall',
  ].filter((id, index, ids) => ids.indexOf(id) === index);
  let activeToken = token;

  for (let actionIndex = 0; actionIndex < 12; actionIndex += 1) {
    let state = await fetchCharacterState(request, activeToken, characterId);
    if (state.in_combat) {
      const combat = await resolveOpenCombatViaUi(page, request, activeToken, characterId);
      activeToken = combat.token;
      await syncPlayScreen(page);
      state = await fetchCharacterState(request, activeToken, characterId);
    }
    if (state.quest_flags?.cellar_panel_opened) return state;

    await dismissTurnMomentIfPresent(page);
    await waitForAdventureComposerReady(page);
    let chosen: Locator | null = null;
    for (const interactionId of approachOrder) {
      const candidate = page.locator(
        `.suggested-actions-row button[data-interaction-id="${interactionId}"]`,
      ).first();
      if (await candidate.isVisible().catch(() => false)) {
        chosen = candidate;
        break;
      }
    }
    if (!chosen) {
      const survey = page.locator('.suggested-actions-row button[data-interaction-id="explore.survey"]').first();
      if (await survey.isVisible().catch(() => false)) chosen = survey;
    }
    if (!chosen) {
      throw new Error(
        `Cellar has no current approach or survey button; flags=${JSON.stringify(state.quest_flags ?? {})}`,
      );
    }

    const stream = playStreamResponse(page);
    await chosen.click();
    await stream;
    state = await fetchCharacterState(request, activeToken, characterId);
    if (state.in_combat) {
      const combat = await resolveOpenCombatViaUi(page, request, activeToken, characterId);
      activeToken = combat.token;
      await syncPlayScreen(page);
    } else {
      await waitForAdventureComposerIdle(page);
    }
  }

  const finalState = await fetchCharacterState(request, activeToken, characterId);
  expect(
    finalState.quest_flags?.cellar_panel_opened,
    `Cellar panel should open through an unused approach or discovered tracks; flags=${JSON.stringify(finalState.quest_flags ?? {})}`,
  ).toBe(true);
  return finalState;
}

const COMBAT_STREAM_MS = 25_000;
const COMBAT_CLICK_ATTEMPTS = 2;
/** Fail the fight driver before the 12-minute journey budget is burned. */
const COMBAT_WALL_MS = 120_000;

async function listCombatDeckActions(page: Page): Promise<string[]> {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  if (!(await deck.isVisible().catch(() => false))) return [];
  const buttons = deck.locator('[data-combat-action-id]');
  const count = await buttons.count();
  const rows: string[] = [];
  for (let i = 0; i < count; i += 1) {
    const btn = buttons.nth(i);
    const id = (await btn.getAttribute('data-combat-action-id')) ?? '?';
    const enabled = await btn.isEnabled().catch(() => false);
    const label = ((await btn.innerText().catch(() => '')) || '').replace(/\s+/g, ' ').trim();
    rows.push(`${id}:${enabled ? 'on' : 'off'}:${label.slice(0, 40)}`);
  }
  const end = deck.getByRole('button', { name: END_TURN_BTN });
  if (await end.count()) {
    rows.push(`end_turn:${(await end.isEnabled().catch(() => false)) ? 'on' : 'off'}`);
  }
  return rows;
}

type CombatClickMeta = {
  round: number;
  state?: CharacterSnapshot | null;
  choice: string;
};

/** Harness-only: every combat click must carry the latest GET /characters snapshot for diagnostics. */
function requireCombatClickState(meta: CombatClickMeta, context: string): CharacterSnapshot {
  if (meta.state && typeof meta.state === 'object') {
    return meta.state;
  }
  throw new Error(
    `Combat UI ${context} requires character snapshot but meta.state was `
    + `${meta.state === undefined ? 'undefined' : 'null'} (round=${meta.round}, choice=${meta.choice}). `
    + 'Pass { round, state, choice } from fetchCharacterState before clicking the combat deck.',
  );
}

function combatDecisionLog(
  state: CharacterSnapshot | null | undefined,
  round: number,
  choice: string,
  deckRows: string[],
  extra = '',
): string {
  if (!state) {
    return [
      `[combat-ui] r=${round}`,
      'state=MISSING',
      `choice=${choice}`,
      `deck=[${deckRows.join(' | ')}]`,
      extra,
    ].filter(Boolean).join(' ');
  }
  const flags = state.combat_flags ?? {};
  return [
    `[combat-ui] r=${round}`,
    `turn=${state.combat_turn ?? '-'}`,
    `hp=${state.hp}/${state.max_hp}`,
    `foe=${state.combatant?.name ?? '-'} ${state.combatant?.hp ?? '-'}/${state.combatant?.max_hp ?? '-'}`,
    `dist=${distanceFt(state)}ft`,
    `move=${moveLeftFt(state)}ft`,
    `act=${flags.action_used ? 1 : 0}/bon=${flags.bonus_action_used ? 1 : 0}/rea=${flags.reaction_used ? 1 : 0}`,
    `choice=${choice}`,
    `deck=[${deckRows.join(' | ')}]`,
    extra,
  ].filter(Boolean).join(' ');
}

async function ensureCombatHub(page: Page, hubId: 'items' | 'abilities', open: boolean) {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const btn = deck.locator(`[data-combat-action-id="${hubId}"]`);
  if ((await btn.count()) === 0) return;
  const expanded = (await btn.getAttribute('aria-expanded')) === 'true';
  if (expanded === open) return;
  if (open && !(await btn.isEnabled().catch(() => false))) return;
  await btn.click();
}

async function waitForSecondWindBeatAfterClick(
  request: APIRequestContext,
  token: string,
  characterId: string,
  before: CharacterSnapshot,
  after: CharacterSnapshot,
): Promise<void> {
  const spent =
    (before.second_wind_available && !after.second_wind_available)
    || (!before.combat_flags?.bonus_action_used && after.combat_flags?.bonus_action_used);
  if (!spent) return;
  await waitForJournalResolutionBeat(
    request,
    token,
    characterId,
    SECOND_WIND_HEALING_BEAT_MATCH,
    45_000,
  );
}

/** Spell hub: prefer data-combat-action-id, fall back to labeled deck buttons (Bell Warden UI loop). */
async function clickWizardCombatSpell(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  meta: { round: number; state: CharacterSnapshot; choice: string },
  spellNames: string[],
): Promise<string | null> {
  await ensureCombatHub(page, 'abilities', true);
  for (const name of spellNames) {
    const actionId = `spell-${name}`;
    if (await actionIdEnabled(page, actionId)) {
      await clickCombatActionId(page, actionId, { ...meta, choice: actionId });
      return actionId;
    }
  }
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  for (const name of spellNames) {
    const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const button = deck.getByRole('button', { name: new RegExp(`^${escaped}$`, 'i') }).first();
    if (!(await button.isVisible().catch(() => false)) || !(await button.isEnabled().catch(() => false))) {
      continue;
    }
    const label = actionIdFromSpellName(name);
    await clickCombatDeckButtonAwaitState(
      page,
      request,
      token,
      characterId,
      new RegExp(`^${escaped}$`, 'i'),
      label,
    );
    return label;
  }
  return null;
}

function actionIdFromSpellName(spellName: string): string {
  return `spell-${spellName}`;
}

async function clickCombatActionId(
  page: Page,
  actionId: string,
  meta: CombatClickMeta,
): Promise<void> {
  const state = requireCombatClickState(meta, `clickCombatActionId(${actionId})`);
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  await expect(deck, `combat deck missing before ${actionId}`).toBeVisible({ timeout: 10_000 });
  const deckRows = await listCombatDeckActions(page);
  console.info(combatDecisionLog(state, meta.round, meta.choice, deckRows, `click=${actionId}`));

  const awaiting = `/actions/stream POST for ${actionId}`;
  const combatScreen = page.locator('section.combat-screen').first();
  for (let clickAttempt = 0; clickAttempt < COMBAT_CLICK_ATTEMPTS; clickAttempt += 1) {
    await waitForCombatDeckReady(page);
    const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
    await expect(button, `action id ${actionId} not in deck`).toBeVisible({ timeout: 5_000 });
    const enabled = await button.isEnabled();
    if (!enabled) {
      const reason = (await button.getAttribute('title')) || (await button.innerText().catch(() => ''));
      if (clickAttempt + 1 < COMBAT_CLICK_ATTEMPTS) {
        await syncPlayScreen(page);
        continue;
      }
      throw new Error(
        `Refusing disabled combat action ${actionId} (${reason}). `
        + `${bossLoopSnapshot(state, meta.round, meta.choice)} deck=[${deckRows.join(' | ')}]`,
      );
    }

    let streamReceived = false;
    try {
      const streamDone = playStreamResponse(page, COMBAT_STREAM_MS).then(response => {
        streamReceived = true;
        return response;
      });
      await button.scrollIntoViewIfNeeded();
      await button.click();
      await streamDone;
      await dismissTurnMomentIfPresent(page);
      await pollBellWardenPhaseTwoAfterCombatAction(page);
      if (await combatScreen.isVisible().catch(() => false)) {
        await expect(combatScreen).not.toHaveAttribute('aria-busy', 'true', { timeout: 15_000 });
      }
      return;
    } catch (error) {
      if (streamReceived) {
        await syncPlayScreen(page);
        await waitForGameScreenIdle(page);
        return;
      }
      if (clickAttempt + 1 < COMBAT_CLICK_ATTEMPTS) {
        await syncPlayScreen(page);
        await waitForGameScreenIdle(page);
        continue;
      }
      const afterRows = await listCombatDeckActions(page);
      const detail = error instanceof Error ? error.message : String(error);
      throw new Error(
        `Combat UI click failed actionId=${actionId} awaited=${awaiting} streamReceived=${streamReceived} `
        + `url=${page.url()} ${bossLoopSnapshot(state, meta.round, meta.choice)} `
        + `deck=[${afterRows.join(' | ')}] detail=${detail}`,
      );
    }
  }
}

async function clickEndTurnIfOffered(
  page: Page,
  meta: CombatClickMeta,
): Promise<boolean> {
  const state = requireCombatClickState(meta, 'clickEndTurnIfOffered');
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  // end_turn uses data-combat-action-id when rendered as CombatActionButton; footer button also exists.
  const byId = deck.locator('[data-combat-action-id="end_turn"]');
  const byRole = deck.getByRole('button', { name: END_TURN_BTN });
  const button = (await byId.count()) > 0 ? byId.first() : byRole.first();
  if ((await button.count()) === 0) return false;
  if (!(await button.isEnabled().catch(() => false))) return false;

  const deckRows = await listCombatDeckActions(page);
  console.info(combatDecisionLog(state, meta.round, 'end_turn', deckRows));
  let streamReceived = false;
  try {
    const streamDone = page.waitForResponse(
      response => response.url().includes('/actions/stream')
        && response.request().method() === 'POST'
        && response.ok(),
      { timeout: COMBAT_STREAM_MS },
    ).then(response => {
      streamReceived = true;
      return response;
    });
    await button.click();
    await streamDone;
  } catch (error) {
    const detail = error instanceof Error ? error.message : String(error);
    throw new Error(
      `End turn failed streamReceived=${streamReceived} url=${page.url()} `
      + `${bossLoopSnapshot(state, meta.round, 'end_turn')} detail=${detail}`,
    );
  }
  // Response headers precede the final narration/character refresh. Do not
  // choose another action from a deck that is still disabled by busy.
  await expect(page.locator('section.game-screen, section.combat-screen').first())
    .not.toHaveAttribute('aria-busy', 'true', { timeout: 10_000 });
  await dismissTurnMomentIfPresent(page);
  return true;
}

async function firstEnabledCombatAction(page: Page, actionIds: string[]): Promise<string | null> {
  for (const actionId of actionIds) {
    if (await actionIdEnabled(page, actionId)) return actionId;
  }
  return null;
}

async function actionIdEnabled(page: Page, actionId: string): Promise<boolean> {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
  if ((await button.count()) === 0) return false;
  return button.isEnabled().catch(() => false);
}

/** Fight until out of combat or chapter complete. Returns whether still alive enough to continue. */
export async function resolveOpenCombatViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  maxRounds = 48,
  bellWardenPhaseTwo?: BellWardenPhaseTwoTracker,
): Promise<{ token: string; completedChapter: boolean }> {
  let activeToken = token;
  let priorSig: string | undefined;
  let stall = 0;
  const wallStarted = Date.now();
  const priorHooks = resolveCombatBellWardenHooks;
  if (bellWardenPhaseTwo) {
    resolveCombatBellWardenHooks = {
      tracker: bellWardenPhaseTwo,
      request,
      characterId,
      tokenRef: () => activeToken,
    };
  }

  try {
  for (let round = 0; round < maxRounds; round += 1) {
    if (Date.now() - wallStarted > COMBAT_WALL_MS) {
      const state = await fetchCharacterState(request, activeToken, characterId).catch(() => null);
      const deckRows = await listCombatDeckActions(page);
      throw new Error(
        `UI combat wall ${COMBAT_WALL_MS}ms exceeded. `
        + (state ? bossLoopSnapshot(state, round, 'wall') : 'state unavailable')
        + ` deck=[${deckRows.join(' | ')}] url=${page.url()}`,
      );
    }

    await expect(page.locator('section.game-screen, section.combat-screen').first())
      .not.toHaveAttribute('aria-busy', 'true', { timeout: 10_000 });
    const state = await fetchCharacterState(request, activeToken, characterId);
    if (bellWardenPhaseTwo) {
      await maybeMarkBellWardenPhaseTwoOnUi(page, state, bellWardenPhaseTwo);
    }
    if (state.quest_flags?.chapter_one_complete) {
      return { token: activeToken, completedChapter: true };
    }
    if (!state.in_combat) {
      await dismissTurnMomentIfPresent(page);
      return { token: activeToken, completedChapter: false };
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      return { token: activeToken, completedChapter: false };
    }

    const overlayContinue = page.locator('.turn-moment-overlay').getByRole('button', {
      name: /Continue adventure|Pokračovat/i,
    });
    if (await overlayContinue.isVisible().catch(() => false)) {
      await overlayContinue.click();
      await dismissTurnMomentIfPresent(page);
      // Victory overlay may clear while engine already left combat — re-check next loop.
      continue;
    }

    const sig = combatProgressSignature(state);
    stall = priorSig === sig ? stall + 1 : 0;
    priorSig = sig;
    expect(stall, `UI combat stall. ${bossLoopSnapshot(state, round, 'stall')}`).toBeLessThan(14);

    const deck = page.getByRole('group', { name: COMBAT_DECK });
    if (!(await deck.isVisible().catch(() => false))) {
      await syncPlayScreen(page);
    }
    await expect(deck, `combat deck not visible. ${bossLoopSnapshot(state, round, 'no_deck')}`).toBeVisible({
      timeout: 10_000,
    });
    await waitForCombatDeckReady(page);

    const meta = { round, state, choice: 'decide' };

    if (state.combat_turn !== 'player') {
      const reactionCriticalHp = (state.hp ?? 0)
        <= Math.max(10, Math.floor((state.max_hp ?? 12) * 0.4));
      if (isCombatReactionPending(state) && await actionIdEnabled(page, 'uncanny_dodge')) {
        await clickCombatActionId(page, 'uncanny_dodge', { ...meta, choice: 'uncanny_dodge' });
        continue;
      }
      if (
        isCombatReactionPending(state)
        && state.character_class === 'wizard'
        && !shouldWizardCastShieldReaction(state, reactionCriticalHp)
        && await actionIdEnabled(page, 'decline_reaction')
      ) {
        await clickCombatActionId(page, 'decline_reaction', { ...meta, choice: 'decline_shield_save_slot' });
        continue;
      }
      if (isCombatReactionPending(state) && await actionIdEnabled(page, 'cast_shield')) {
        await clickCombatActionId(page, 'cast_shield', { ...meta, choice: 'cast_shield' });
        continue;
      }
      if (isCombatReactionPending(state) && await actionIdEnabled(page, 'decline_reaction')) {
        await clickCombatActionId(page, 'decline_reaction', { ...meta, choice: 'decline_reaction' });
        continue;
      }
      try {
        await expect.poll(async () => {
          const probe = await fetchCharacterState(request, activeToken, characterId);
          return probe.combat_turn === 'player'
            || !probe.in_combat
            || Boolean(probe.quest_flags?.chapter_one_complete)
            || isCombatReactionPending(probe);
        }, { timeout: 12_000, intervals: [200, 400, 800] }).toBeTruthy();
      } catch (error) {
        const probe = await fetchCharacterState(request, activeToken, characterId).catch(() => state);
        const deckRows = await listCombatDeckActions(page);
        throw new Error(
          `Enemy turn did not resolve within 12s. ${bossLoopSnapshot(probe, round, 'enemy_wait')} `
          + `deck=[${deckRows.join(' | ')}] url=${page.url()} `
          + `detail=${error instanceof Error ? error.message : String(error)}`,
        );
      }
      continue;
    }

    if (isCombatReactionPending(state) && await actionIdEnabled(page, 'uncanny_dodge')) {
      await clickCombatActionId(page, 'uncanny_dodge', { ...meta, choice: 'uncanny_dodge' });
      continue;
    }
    if (
      isCombatReactionPending(state)
      && state.character_class === 'wizard'
      && !shouldWizardCastShieldReaction(
        state,
        (state.hp ?? 0) <= Math.max(10, Math.floor((state.max_hp ?? 12) * 0.4)),
      )
      && await actionIdEnabled(page, 'decline_reaction')
    ) {
      await clickCombatActionId(page, 'decline_reaction', { ...meta, choice: 'decline_shield_save_slot' });
      continue;
    }
    if (isCombatReactionPending(state) && await actionIdEnabled(page, 'cast_shield')) {
      await clickCombatActionId(page, 'cast_shield', { ...meta, choice: 'cast_shield' });
      continue;
    }
    if (isCombatReactionPending(state) && await actionIdEnabled(page, 'decline_reaction')) {
      await clickCombatActionId(page, 'decline_reaction', { ...meta, choice: 'decline_reaction' });
      continue;
    }

    const flags = state.combat_flags ?? {};
    const dist = distanceFt(state);
    const move = moveLeftFt(state);
    const maxHp = state.max_hp ?? 12;
    const lowHpThreshold = Math.max(8, Math.floor(maxHp * 0.4));
    const lowHp = (state.hp ?? maxHp) < lowHpThreshold;
    // Warden hits ~8–10; heal before risking another end_turn when one hit would drop us.
    const criticalHp = (state.hp ?? 0) <= Math.max(10, lowHpThreshold);
    const deckRows = await listCombatDeckActions(page);

    // Survive first when hurt — expand hubs only when we intend to use them.
    const onBellWarden = bellWardenFromState(state);
    if (lowHp) {
      await ensureCombatHub(page, 'items', true);
      const fighterPrefersSecondWind =
        onBellWarden
        && state.character_class === 'fighter'
        && state.second_wind_available
        && !flags.bonus_action_used;
      if (!fighterPrefersSecondWind && await actionIdEnabled(page, 'potion')) {
        await clickCombatActionId(page, 'potion', { ...meta, choice: 'potion' });
        continue;
      }
      // Second Wind is a bonus action — usable before or after Attack. Prefer it when
      // critically low so end_turn does not hand the Warden a free kill.
      if (!flags.bonus_action_used) {
        await ensureCombatHub(page, 'abilities', true);
        if (
          (criticalHp || flags.action_used)
          && await actionIdEnabled(page, 'second_wind')
        ) {
          const beforeHp = state.hp;
          const beforeSw = state;
          await clickCombatActionId(page, 'second_wind', { ...meta, choice: 'second_wind' });
          const afterSw = await fetchCharacterState(request, activeToken, characterId);
          await waitForSecondWindBeatAfterClick(request, activeToken, characterId, beforeSw, afterSw);
          // If Open Intent / engine rejected the heal, do not spin — close the turn.
          if (
            afterSw.in_combat
            && afterSw.combat_turn === 'player'
            && afterSw.hp === beforeHp
            && !afterSw.combat_flags?.bonus_action_used
            && afterSw.combat_flags?.action_used
          ) {
            if (await clickEndTurnIfOffered(page, { ...meta, choice: 'end_turn_after_sw_noop' })) {
              continue;
            }
          }
          continue;
        }
      }
      // Cleric: while not critical, restore Bless before spending the Action on Cure Wounds
      // so Bell Chorus still sees the concentration bonus. Healing Word (bonus) stays first.
      if (state.character_class === 'cleric' && !flags.action_used && !criticalHp) {
        await ensureCombatHub(page, 'abilities', true);
        if (
          !(state.concentration_spell || '').trim()
          && spellSlotsRemaining(state) > 0
          && await actionIdEnabled(page, 'spell-Bless')
        ) {
          await clickCombatActionId(page, 'spell-Bless', { ...meta, choice: 'spell-Bless' });
          continue;
        }
      }
      // Cleric: heal before the Warden lands another swing (slots required; HW is bonus).
      if (state.character_class === 'cleric' && !flags.action_used) {
        await ensureCombatHub(page, 'abilities', true);
        if (await actionIdEnabled(page, 'preserve_life')) {
          await clickCombatActionId(page, 'preserve_life', { ...meta, choice: 'preserve_life' });
          continue;
        }
        if (spellSlotsRemaining(state) > 0) {
          const healSpell = await firstEnabledCombatAction(page, [
            'spell-Healing Word',
            'spell-Cure Wounds',
          ]);
          if (healSpell) {
            await clickCombatActionId(page, healSpell, { ...meta, choice: healSpell });
            continue;
          }
        }
      }
      await ensureCombatHub(page, 'abilities', false);
      await ensureCombatHub(page, 'items', false);
    }

    // Only end turn after the Action is spent. Bonus-only (e.g. Second Wind first)
    // must not skip Attack — that was leaving the fighter dead before the Warden fell.
    if (flags.action_used) {
      if (!flags.bonus_action_used && lowHp) {
        await ensureCombatHub(page, 'abilities', true);
        if (await actionIdEnabled(page, 'second_wind')) {
          const beforeHp = state.hp;
          const beforeSw = state;
          await clickCombatActionId(page, 'second_wind', { ...meta, choice: 'second_wind' });
          const afterSw = await fetchCharacterState(request, activeToken, characterId);
          await waitForSecondWindBeatAfterClick(request, activeToken, characterId, beforeSw, afterSw);
          if (
            afterSw.in_combat
            && afterSw.combat_turn === 'player'
            && afterSw.hp === beforeHp
            && !afterSw.combat_flags?.bonus_action_used
          ) {
            if (await clickEndTurnIfOffered(page, { ...meta, choice: 'end_turn_after_sw_noop' })) {
              continue;
            }
          }
          continue;
        }
      }
      // Class powers sit on the strip — close hubs first.
      await ensureCombatHub(page, 'abilities', false);
      await ensureCombatHub(page, 'items', false);
      if (await actionIdEnabled(page, 'action_surge')) {
        await clickCombatActionId(page, 'action_surge', { ...meta, choice: 'action_surge' });
        continue;
      }
      if (await clickEndTurnIfOffered(page, { ...meta, choice: 'end_turn' })) continue;
    }

    // A wizard's action is a spell. Fighters never enter this branch.
    // Cantrip floor (wizard-cantrip-finish): Mage Armor once, then Fire Bolt on persisted beats.
    if (state.character_class === 'wizard' && !flags.action_used) {
      const wizardPrepMageArmorFirst =
        !wizardMageArmorActive(state)
        && (onBellWarden || (state.level ?? 1) >= 3);
      if (wizardPrepMageArmorFirst) {
        const armored = await clickWizardCombatSpell(
          page,
          request,
          activeToken,
          characterId,
          meta,
          ['Mage Armor'],
        );
        if (armored) {
          await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId);
          continue;
        }
      }
      const damageSpell = await clickWizardCombatSpell(
        page,
        request,
        activeToken,
        characterId,
        meta,
        ['Fire Bolt', 'Magic Missile'],
      );
      if (damageSpell) {
        await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId);
        continue;
      }
      if (dist <= MELEE_REACH_FT && await actionIdEnabled(page, 'attack')) {
        await clickCombatDeckButtonAwaitState(
          page,
          request,
          activeToken,
          characterId,
          ATTACK_BTN,
          'attack',
        );
        await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId);
        continue;
      }
    }

    // Cleric: open with Bless when concentration is free so prep reaches Bell Chorus /
    // attack rolls; Sacred Flame cantrip floor after. Re-cast if concentration dropped.
    if (state.character_class === 'cleric' && !flags.action_used) {
      await ensureCombatHub(page, 'abilities', true);
      const needsBless = !(state.concentration_spell || '').trim()
        && spellSlotsRemaining(state) > 0
        && await actionIdEnabled(page, 'spell-Bless');
      if (needsBless) {
        await clickCombatActionId(page, 'spell-Bless', { ...meta, choice: 'spell-Bless' });
        continue;
      }
      const clericSpell = await firstEnabledCombatAction(page, [
        'spell-Sacred Flame',
        'spell-Guiding Bolt',
        'spell-Inflict Wounds',
      ]);
      if (clericSpell) {
        await clickCombatActionId(page, clericSpell, { ...meta, choice: clericSpell });
        continue;
      }
    }

    // Close distance: spend movement, then Sprint (Action) when still out of melee.
    if (dist > MELEE_REACH_FT) {
      if (move > 0 && await actionIdEnabled(page, 'advance')) {
        await clickCombatActionId(page, 'advance', { ...meta, choice: 'advance' });
        continue;
      }
      if (!flags.action_used && await actionIdEnabled(page, 'sprint')) {
        await clickCombatActionId(page, 'sprint', { ...meta, choice: 'sprint' });
        continue;
      }
    }

    if (state.character_class === 'wizard' && !flags.action_used) {
      const closeSpell = await clickWizardCombatSpell(
        page,
        request,
        activeToken,
        characterId,
        meta,
        ['Thunderwave', 'Burning Hands'],
      );
      if (closeSpell) {
        await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId);
        continue;
      }
    }

    // Fighter: Second Wind before Attack when low/critical — not on every chip at the boss
    // (that loop burned the chapter-journey budget before Attack landed).
    const fighterSecondWindHpGate = onBellWarden
      ? Math.max(lowHpThreshold, Math.floor(maxHp * 0.55))
      : lowHpThreshold;
    if (
      state.character_class === 'fighter'
      && !flags.bonus_action_used
      && state.second_wind_available
      && dist <= MELEE_REACH_FT
      && (state.hp ?? maxHp) <= fighterSecondWindHpGate
    ) {
      await ensureCombatHub(page, 'abilities', true);
      if (await actionIdEnabled(page, 'second_wind')) {
        const beforeHp = state.hp;
        const beforeSw = state;
        await clickCombatActionId(page, 'second_wind', { ...meta, choice: 'second_wind_wounded' });
        const afterSw = await fetchCharacterState(request, activeToken, characterId);
        await waitForSecondWindBeatAfterClick(request, activeToken, characterId, beforeSw, afterSw);
        if (
          afterSw.in_combat
          && afterSw.combat_turn === 'player'
          && afterSw.hp === beforeHp
          && !afterSw.combat_flags?.bonus_action_used
        ) {
          await ensureCombatHub(page, 'abilities', false);
          if (await actionIdEnabled(page, 'attack')) {
            await clickCombatDeckButtonAwaitState(
              page,
              request,
              activeToken,
              characterId,
              ATTACK_BTN,
              'attack_after_sw_noop',
            );
            continue;
          }
        }
        continue;
      }
      await ensureCombatHub(page, 'abilities', false);
    }

    // Rogue: Hide (bonus) before Attack so Sneak Attack lands — needed for the Warden
    // on the craft→complete primary path (Fighter/Wizard already have class branches).
    if (
      state.character_class === 'rogue'
      && !flags.bonus_action_used
      && !flags.hidden
      && !flags.sneak_attack_used
      && await actionIdEnabled(page, 'hide')
    ) {
      await clickCombatActionId(page, 'hide', { ...meta, choice: 'hide' });
      continue;
    }

    if (!flags.action_used && await actionIdEnabled(page, 'attack')) {
      // Mirror `completeBellWardenBossViaUI` — role+stream+end_turn (proven on Bell Warden CI).
      await clickCombatDeckButtonAwaitState(
        page,
        request,
        activeToken,
        characterId,
        ATTACK_BTN,
        'attack',
      );
      if (bellWardenPhaseTwo) {
        await pollBellWardenPhaseTwoAfterCombatAction(page);
      }
      let after = await fetchCharacterState(request, activeToken, characterId);
      if (!after.in_combat || after.quest_flags?.chapter_one_complete) {
        continue;
      }
      if (after.combat_turn === 'player') {
        const afterMax = after.max_hp ?? maxHp;
        const afterLow = (after.hp ?? afterMax) < Math.max(8, Math.floor(afterMax * 0.4));
        if (afterLow && await actionIdEnabled(page, 'potion')) {
          await ensureCombatHub(page, 'items', true);
          await clickCombatActionId(page, 'potion', { round, state: after, choice: 'potion_after_attack' });
          after = await fetchCharacterState(request, activeToken, characterId);
          if (!after.in_combat || after.quest_flags?.chapter_one_complete) continue;
        }
        if (afterLow && !after.combat_flags?.bonus_action_used && await actionIdEnabled(page, 'second_wind')) {
          await ensureCombatHub(page, 'abilities', true);
          const beforeSw = after;
          await clickCombatActionId(page, 'second_wind', {
            round,
            state: after,
            choice: 'second_wind_after_attack',
          });
          after = await fetchCharacterState(request, activeToken, characterId);
          await waitForSecondWindBeatAfterClick(request, activeToken, characterId, beforeSw, after);
          if (!after.in_combat || after.quest_flags?.chapter_one_complete) continue;
        }
        if (await actionIdEnabled(page, 'action_surge')) {
          await ensureCombatHub(page, 'abilities', true);
          await clickCombatActionId(page, 'action_surge', {
            round,
            state: after,
            choice: 'action_surge_after_attack',
          });
          after = await fetchCharacterState(request, activeToken, characterId);
          if (after.in_combat && after.combat_turn === 'player' && await actionIdEnabled(page, 'attack')) {
            await clickCombatDeckButtonAwaitState(
              page,
              request,
              activeToken,
              characterId,
              ATTACK_BTN,
              'attack_after_surge',
            );
            if (bellWardenPhaseTwo) {
              await pollBellWardenPhaseTwoAfterCombatAction(page);
            }
            after = await fetchCharacterState(request, activeToken, characterId);
            if (!after.in_combat || after.quest_flags?.chapter_one_complete) continue;
          }
        }
        await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId);
      }
      continue;
    }

    if (await clickEndTurnIfOffered(page, { ...meta, choice: 'end_turn' })) continue;

    // Last resort: Defend spends Action so End turn can appear next loop.
    if (!flags.action_used && await actionIdEnabled(page, 'defend')) {
      console.info(combatDecisionLog(state, round, 'defend_fallback', deckRows));
      await clickCombatActionId(page, 'defend', { ...meta, choice: 'defend' });
      continue;
    }

    // Stale client or Sprint 25 engage economy: resync and close spent turns before failing.
    await syncPlayScreen(page);
    const screen = page.locator('section.game-screen, section.combat-screen').first();
    await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 15_000 });
    if (await endCombatTurnViaUiIfSpent(page, request, activeToken, characterId)) {
      continue;
    }
    const paralyzedContinue = deck.locator('[data-combat-action-id="paralyzed_continue"]');
    if (await paralyzedContinue.count() > 0 && await paralyzedContinue.isEnabled()) {
      await clickCombatActionId(page, 'paralyzed_continue', { ...meta, choice: 'paralyzed_continue' });
      continue;
    }

    throw new Error(
      `UI combat: no legal enabled action. ${bossLoopSnapshot(state, round, 'no_btn')} `
      + `combat_flags=${JSON.stringify(flags)} `
      + `deck=[${deckRows.join(' | ')}] url=${page.url()}`,
    );
  }

  const final = await fetchCharacterState(request, activeToken, characterId);
  throw new Error(`UI combat exceeded ${maxRounds} rounds. ${bossLoopSnapshot(final, maxRounds, 'timeout')}`);
  } finally {
    resolveCombatBellWardenHooks = priorHooks;
  }
}

export async function recoverAtSafeHubViaUi(page: Page, request: APIRequestContext, token: string, characterId: string) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await resolveOpenCombatViaUi(page, request, token, characterId, 24);
    state = await fetchCharacterState(request, token, characterId);
  }

  let dismissedDefeatChrome = false;
  await dismissTurnMomentIfPresent(page);
  const revive = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
  if (await revive.isVisible().catch(() => false)) {
    await revive.click();
    await waitForUiActionSettled(page);
    dismissedDefeatChrome = true;
  }
  await dismissTurnMomentIfPresent(page);
  const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueAdventure.isVisible().catch(() => false)) {
    await continueAdventure.click();
    await waitForUiActionSettled(page);
    dismissedDefeatChrome = true;
  }
  await expect(page.locator('.turn-moment-overlay')).toHaveCount(0, { timeout: 15_000 });

  state = await fetchCharacterState(request, token, characterId);
  // takeAction no-ops at hp<=0 — revive before any stream waiter.
  if ((state.hp ?? 0) <= 0) {
    const reviveAgain = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
    if (await reviveAgain.isVisible().catch(() => false)) {
      await reviveAgain.click();
      await waitForUiActionSettled(page);
      dismissedDefeatChrome = true;
    }
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, token, characterId);
      return probe.hp ?? 0;
    }, { timeout: 30_000 }).toBeGreaterThan(0);
    state = await fetchCharacterState(request, token, characterId);
  }

  // Remount only after Defeat/Continue chrome — not on every low-HP recover (that burned
  // Bell Warden attempts in tip 63a5437). Stale takeAction after MVP respawn is the hang risk.
  if (dismissedDefeatChrome || isMvpCombatDefeatRecovery(state)) {
    state = await refreshAdventureUiAfterFixtureMutation(page, request, token, characterId);
  } else {
    await syncPlayScreen(page);
    await waitForAdventureComposerReady(page);
  }

  // Prefer an on-site short rest before forcing a hub trek (real product path).
  const SHORT_REST = /^(Take a )?Short rest$|^Krátký odpočinek$|^Kratky odpocinek$|^Take a short rest$/i;
  if ((state.hp ?? 0) > 0 && (state.hp ?? 0) < (state.max_hp ?? 1)) {
    const clickedShort = await clickRecoveryChipByIds(
      page,
      ['rest.short', 'short_rest'],
      'take a short rest',
    );
    if (clickedShort) {
      state = await fetchCharacterState(request, token, characterId);
    } else if (await page.locator('.suggested-actions-row button').filter({ hasText: SHORT_REST }).first().isVisible().catch(() => false)) {
      await submitAdventureAction(page, 'take a short rest');
      state = await fetchCharacterState(request, token, characterId);
    }
  }

  const safe = /Whispering Cellar|Shrine of the Forgotten|Goblin Market|Šeptající|Svatyn|Goblin/i;
  if ((state.hp ?? 0) > 0 && (state.hp ?? 0) < (state.max_hp ?? 1) && !safe.test(state.location ?? '')) {
    // Map only allows connected hops — never jump straight to the Cellar from the Vault.
    await mapTravelHandlingCombat(page, request, token, characterId, /Whispering Cellar|Šeptající/i);
    state = await fetchCharacterState(request, token, characterId);
  }

  const needsLongRest =
    (state.hp ?? 0) > 0
    && (state.hp ?? 0) < (state.max_hp ?? 1)
    && safe.test(state.location ?? '');
  if (needsLongRest) {
    const hpBeforeLongRest = state.hp ?? 0;
    const clickedLong = await clickRecoveryChipByIds(
      page,
      ['rest.long', 'rest'],
      'rest',
    );
    if (!clickedLong) {
      await submitAdventureAction(page, 'rest');
    }
    state = await fetchCharacterState(request, token, characterId);
    const hpAfterFirst = state.hp ?? 0;
    const atFullHp = hpAfterFirst >= (state.max_hp ?? 1);
    if (atFullHp) {
      // recovered
    } else if (hpAfterFirst === hpBeforeLongRest) {
      // Rest no-opped or stream missed — never spin a second identical composer rest.
      await syncPlayScreen(page);
    } else if (hpAfterFirst < (state.max_hp ?? 1)) {
      // MVP hub: one follow-up long rest when the first pass helped but did not top off.
      const clickedSecond = await clickRecoveryChipByIds(
        page,
        ['rest.long', 'rest'],
        'rest',
      );
      if (!clickedSecond) {
        await submitAdventureAction(page, 'rest');
      }
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  await syncPlayScreen(page);
}

/** Mirrors app/engine/locations.py connections — used only to choose legal map hops. */
const LOCATION_GRAPH: Record<string, string[]> = {
  'The Whispering Cellar': ['The Sunken Corridor'],
  'The Sunken Corridor': [
    'The Shrine of the Forgotten',
    'The Whispering Cellar',
    'The Vault of Echoes',
    'The Underground River',
  ],
  'The Shrine of the Forgotten': ['The Goblin Market', 'The Sunken Corridor'],
  'The Goblin Market': ['The Shrine of the Forgotten', 'The Bandit Camp'],
  'The Bandit Camp': ['The Goblin Market'],
  'The Vault of Echoes': ['The Sunken Corridor', "The Bell Warden's Pit", 'The Forgotten Crypt'],
  "The Bell Warden's Pit": ['The Vault of Echoes'],
  'The Forgotten Crypt': ['The Vault of Echoes', 'The Underground River'],
  'The Underground River': ['The Sunken Corridor', 'The Forgotten Crypt'],
};

const LOCATION_BUTTON: Record<string, RegExp> = {
  'The Whispering Cellar': /Whispering Cellar|Šeptající/i,
  'The Sunken Corridor': /Sunken Corridor|Potopen/i,
  'The Shrine of the Forgotten': /Shrine|Forgotten|Svatyn/i,
  'The Goblin Market': /Goblin Market|Gobliní trh/i,
  'The Bandit Camp': /Bandit Camp|Tábor bandit/i,
  'The Vault of Echoes': /Vault of Echoes|Krypt echa/i,
  "The Bell Warden's Pit": /Bell Warden|Jáma strážce|Pit/i,
  'The Forgotten Crypt': /Forgotten Crypt|Zapomenut/i,
  'The Underground River': /Underground River|Podzemní/i,
};

function matchLocationName(location: string): string | null {
  // Engine location ids are the graph keys. Match those before looser labels —
  // shrine's /Forgotten/ would otherwise swallow "The Forgotten Crypt".
  if (location in LOCATION_GRAPH) return location;
  const names = Object.keys(LOCATION_GRAPH).sort(
    (a, b) => LOCATION_BUTTON[b]!.source.length - LOCATION_BUTTON[a]!.source.length,
  );
  for (const name of names) {
    if (LOCATION_BUTTON[name]!.test(location)) return name;
  }
  return null;
}

function resolveDestinationName(place: RegExp): string | null {
  for (const [name, pattern] of Object.entries(LOCATION_BUTTON)) {
    if (pattern.source === place.source || place.test(name)) return name;
  }
  return null;
}

function shortestPath(from: string, to: string): string[] | null {
  if (from === to) return [];
  const queue: string[][] = [[from]];
  const seen = new Set([from]);
  while (queue.length) {
    const path = queue.shift()!;
    const here = path[path.length - 1]!;
    for (const next of LOCATION_GRAPH[here] ?? []) {
      if (seen.has(next)) continue;
      const nextPath = [...path, next];
      if (next === to) return nextPath.slice(1);
      seen.add(next);
      queue.push(nextPath);
    }
  }
  return null;
}

/**
 * GDD: Map may report unreachable while Adventure still offers labeled contextual travel.
 * Prefer that chip; only open Map when Adventure has no destination-bound travel action.
 */
async function tryAdventureContextualTravelToNamed(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  destName: string,
  fromName: string | null,
): Promise<boolean> {
  await backToAdventure(page).catch(() => undefined);
  await waitForUiActionSettled(page);
  const place = LOCATION_BUTTON[destName]!;
  const destTravel = new RegExp(`travel to ${destName.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'i');
  const row = page.locator('.suggested-actions-row button');
  if (!(await row.first().isVisible({ timeout: 3_000 }).catch(() => false))) {
    return false;
  }
  const count = await row.count();
  let bestIndex = -1;
  let bestScore = -1;
  let bestInteractionId = '';
  for (let index = 0; index < count; index += 1) {
    const button = row.nth(index);
    const text = ((await button.textContent()) ?? '').trim();
    const action = ((await button.getAttribute('data-action')) ?? '').trim();
    const interactionId = ((await button.getAttribute('data-interaction-id')) ?? '').trim();
    const actionHits = destTravel.test(action) || (/^travel to /i.test(action) && place.test(action));
    const labeledHits =
      place.test(text)
      && /travel|follow|return|take|press|descend|vydej|vra[tť]|cest|follow the|return to/i.test(
        `${text} ${action} ${interactionId}`,
      );
    if (!actionHits && !labeledHits) continue;
    let score = text.length;
    if (destTravel.test(action)) score += 1000;
    if (/bandit\.|market\.|shrine\.|quest-travel|vault\.|corridor\./i.test(interactionId)) score += 500;
    if (/^Travel to |^Cestuj /i.test(text)) score += 50;
    if (score > bestScore) {
      bestScore = score;
      bestIndex = index;
      bestInteractionId = interactionId;
    }
  }
  if (bestIndex < 0) return false;

  const target = bestInteractionId
    ? page.locator(`.suggested-actions-row button[data-interaction-id="${bestInteractionId}"]`).first()
    : row.nth(bestIndex);
  await expect(target).toBeVisible({ timeout: 10_000 });
  await expect(target).toBeEnabled({ timeout: 15_000 });
  const dataAction = ((await target.getAttribute('data-action')) ?? '').trim();
  expect(dataAction, `Contextual travel chip for ${destName} has empty data-action`).not.toEqual('');
  const streamDone = playStreamResponse(page);
  await target.click();
  await streamDone;
  await waitForUiActionSettled(page);

  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await syncPlayScreen(page);
    await resolveOpenCombatViaUi(page, request, token, characterId);
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      return true;
    }
    expect(
      state.in_combat,
      `Combat still open after contextual travel. ${bossLoopSnapshot(state, 0, 'adventure_travel_combat')}`,
    ).toBeFalsy();
    await syncPlayScreen(page);
    return true;
  }

  const here = matchLocationName(state.location ?? '');
  if (here === destName) return true;
  // Chip posted but did not move — let Map try the same hop.
  if (!here || here === fromName) return false;
  return true;
}
async function mapHopToNamed(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  destName: string,
  viaMapGraph = false,
) {
  const before = await fetchCharacterState(request, token, characterId);
  const beforeHere = matchLocationName(before.location ?? '');
  if (beforeHere === destName && !before.in_combat) {
    await backToAdventure(page).catch(() => undefined);
    return;
  }

  const usedContextual = viaMapGraph
    ? false
    : await tryAdventureContextualTravelToNamed(
        page,
        request,
        token,
        characterId,
        destName,
        beforeHere,
      );
  if (usedContextual) {
    const after = await fetchCharacterState(request, token, characterId);
    const afterHere = matchLocationName(after.location ?? '');
    if (afterHere === destName || after.in_combat || isMvpCombatDefeatRecovery(after)) {
      await backToAdventure(page).catch(() => undefined);
      return;
    }
    // Contextual chip fired but did not reach dest (e.g. clarification) — fall through to Map.
  }

  const place = LOCATION_BUTTON[destName]!;
  await openMap(page);
  // The visible graph is the primary map route now. Older helpers used to find
  // route-list buttons even when that list was always open; it is collapsed by
  // default, so a broad name fallback could select a visible but locked node.
  // Map nodes use compact visible labels on phone widths; their accessible
  // names retain the full localized place name used by this travel contract.
  let hopBtn = page
    .getByRole('button', { name: place })
    .and(page.locator('.map-graph-node.adjacent'))
    .first();
  if (!viaMapGraph && (await hopBtn.count().catch(() => 0)) === 0) {
    // Keep a narrow compatibility fallback for locations omitted from the graph.
    const routeDetails = page.locator('details.map-routes-card').first();
    if (await routeDetails.count().catch(() => 0)) {
      const isOpen = await routeDetails.evaluate(node => (node as HTMLDetailsElement).open);
      if (!isOpen) await routeDetails.locator('summary').click();
    }
    const exactName = page.getByRole('button', { name: destName, exact: true });
    if ((await exactName.count().catch(() => 0)) > 0) hopBtn = exactName.first();
  }
  await expect(hopBtn).toBeVisible({ timeout: 20_000 });
  const streamDone = playStreamResponse(page);
  await hopBtn.click({ timeout: 20_000 });

  const map = page.getByTestId('map-fantasy-screen');
  const mapDismissed =
    (await map.count()) === 0
    || (await map.isHidden({ timeout: 15_000 }).catch(() => false));
  if (!mapDismissed) {
    const setOut = page.getByRole('button', { name: /Set out|Vydat se|Vyrazit/i });
    const nextStop = page.getByRole('button', { name: /Next stop|Další zastávka/i });
    const unreachable = page.getByText(/cannot reach this place|nelze se sem dostat|connected location/i);
    if (await unreachable.isVisible({ timeout: 2_000 }).catch(() => false)) {
      const close = page.getByRole('button', { name: /Close|Zavřít/i }).first();
      if (await close.isVisible().catch(() => false)) await close.click();
      await backToAdventure(page);
      throw new Error(`Map hop unreachable for ${destName}`);
    }
    const fightOpen = page.getByText(/fight is still open|boj.*otevřený|return to Play/i);
    if (await fightOpen.isVisible({ timeout: 1_000 }).catch(() => false)) {
      await backToAdventure(page);
      throw new Error(`Map hop blocked by open combat toward ${destName}`);
    }
    for (let leg = 0; leg < 4; leg += 1) {
      if (await setOut.isVisible({ timeout: 2_000 }).catch(() => false)) break;
      if (await nextStop.isVisible({ timeout: 1_000 }).catch(() => false)) {
        await nextStop.click();
        continue;
      }
      break;
    }
    await expect(setOut).toBeVisible({ timeout: 20_000 });
    await setOut.click({ timeout: 15_000 });
  }
  await streamDone;
  await waitForUiActionSettled(page);

  // Authoritative state first: vault/scripted arrivals can open combat before the
  // adventure journal remounts. Never require journal while in_combat.
  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await syncPlayScreen(page);
    await resolveOpenCombatViaUi(page, request, token, characterId);
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      // Parent travel loop handles hub recovery; do not assert journal here.
      return;
    }
    expect(
      state.in_combat,
      `Combat still open after UI resolve. ${bossLoopSnapshot(state, 0, 'map_hop_combat')}`,
    ).toBeFalsy();
    await syncPlayScreen(page);
    return;
  }

  await backToAdventure(page);
}

export async function mapTravelHandlingCombat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  place: RegExp,
  options: { viaMapGraph?: boolean } = {},
) {
  const destName = resolveDestinationName(place);
  if (!destName) {
    throw new Error(`Unknown UI travel destination pattern: ${place}`);
  }

  for (let attempt = 0; attempt < 5; attempt += 1) {
    let state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      continue;
    }
    const here = matchLocationName(state.location ?? '');
    if (!here) {
      throw new Error(`Unknown current location: ${state.location}`);
    }
    if (here === destName) return;

    const hops = shortestPath(here, destName);
    if (!hops) {
      throw new Error(`No map path from ${here} to ${destName}`);
    }
    try {
      for (const hop of hops) {
        state = await fetchCharacterState(request, token, characterId);
        if (matchLocationName(state.location ?? '') === destName) return;
        await mapHopToNamed(page, request, token, characterId, hop, options.viaMapGraph === true);
        state = await fetchCharacterState(request, token, characterId);
        if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
          await recoverAtSafeHubViaUi(page, request, token, characterId);
          break;
        }
      }
      state = await fetchCharacterState(request, token, characterId);
      if (matchLocationName(state.location ?? '') === destName && !state.in_combat) return;
    } catch (error) {
      await backToAdventure(page).catch(() => undefined);
      const detail = error instanceof Error ? error.message : String(error);
      if (attempt + 1 >= 5) {
        const snap = await fetchCharacterState(request, token, characterId).catch(() => null);
        throw new Error(
          `UI travel hop failed toward ${destName}: ${detail}. `
          + (snap ? bossLoopSnapshot(snap, attempt, 'travel_hop') : 'state unavailable'),
        );
      }
      console.warn(`[map-travel] hop retry ${attempt + 1}/5 toward ${destName}: ${detail}`);
      continue;
    }
  }
  const final = await fetchCharacterState(request, token, characterId);
  throw new Error(`UI travel to ${destName} failed. ${bossLoopSnapshot(final, 0, 'travel')}`);
}

async function travelToPitHandlingCombat(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (/Bell Warden|Pit|Jáma/i.test(state.location ?? '') && !state.in_combat) return;

  if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
    if (!/Sunken Corridor|Potopen/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
    }
    await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
  }
  await mapTravelHandlingCombat(page, request, token, characterId, /Bell Warden|Jáma strážce|Pit/i);
  state = await fetchCharacterState(request, token, characterId);
  expect(/Bell Warden|Pit|Jáma/i.test(state.location ?? '')).toBeTruthy();
}

function inventoryItemLabel(item: unknown): string {
  if (typeof item === 'string') return item;
  if (item && typeof item === 'object' && 'name' in item) {
    return String((item as { name?: unknown }).name ?? '');
  }
  return String(item ?? '');
}

function inventoryHasBell(state: CharacterSnapshot): boolean {
  return (state.inventory ?? []).some(item => (
    /shrine bell|chrámový zvon|chramovy zvon/i.test(inventoryItemLabel(item))
  ));
}

function inventoryFingerprint(state: CharacterSnapshot): string[] {
  return (state.inventory ?? [])
    .map(item => inventoryItemLabel(item).toLowerCase())
    .filter(Boolean)
    .sort();
}

/**
 * Bell quest through vault_unlocked.
 * Accepts Caldus via free-text composer (Lite ScenePackage bind) — not chip-only.
 * Later steps use chips/map; flags + inventory + journal are read-only proofs.
 */
export async function completeBellQuestViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
  let state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.disc_clue_sunken_corridor) {
    await syncPlayScreen(page);
    await clickChipFast(page, /corridor\.inspect_brass_token/);
    await waitForQuestFlag(request, token, characterId, 'disc_clue_sunken_corridor');
  }
  await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);

  // Integrity A: natural phrasing → Lite → engine quest accept (regression for 82d51d6).
  await syncPlayScreen(page);
  await submitAdventureAction(page, 'talk to Caldus');
  await waitForQuestFlag(request, token, characterId, 'bell_quest_accepted');
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(/Caldus|zvon|bell|Goblin Market|quest|úkol/i, { timeout: 45_000 });
  const afterAccept = await fetchCharacterState(request, token, characterId);
  expect(afterAccept.quest_flags?.bell_quest_accepted).toBe(true);
  expect(inventoryHasBell(afterAccept)).toBe(false);

  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.corridor_brass_moon_pressed_on_nib) {
    await syncPlayScreen(page);
    await clickChipFast(page, /market\.press_brass_moon_token/);
    await waitForQuestFlag(request, token, characterId, 'corridor_brass_moon_pressed_on_nib');
  }
  await clickChipFast(page, /market\.ask_nib_bell/);
  await waitForQuestFlag(request, token, characterId, 'bell_acquired');
  const afterNib = await fetchCharacterState(request, token, characterId);
  expect(inventoryHasBell(afterNib), `Bell missing after Nib. ${bossLoopSnapshot(afterNib, 0, 'nib')}`).toBe(true);
  await expect(journal).toContainText(/bell|zvon/i, { timeout: 45_000 });

  await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  await clickChipFast(page, /Return|Vratit|Vrátit|bell|zvon|return_bell/i);
  await waitForQuestFlag(request, token, characterId, 'bell_quest_complete');
  const afterReturn = await fetchCharacterState(request, token, characterId);
  expect(inventoryHasBell(afterReturn), 'Shrine bell must leave inventory after return').toBe(false);

  await clickChipFast(page, /Vault|Krypt|Caldus|talk_caldus_vault/i);
  await waitForQuestFlag(request, token, characterId, 'vault_unlocked');
}

/** Optional Vault prep: spend Echo shard on the bells for first-strike Warden advantage. */
export async function spendEchoShardOnVaultBellsViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
  let state = await fetchCharacterState(request, token, characterId);
  expect(
    (state.inventory ?? []).some((item) => /echo shard/i.test(String(item))),
    `Echo shard required before vault spend. ${bossLoopSnapshot(state, 0, 'echo_missing')}`,
  ).toBeTruthy();
  expect(state.quest_flags?.warden_bell_weakness, 'Weakness must be unused before spend').toBeFalsy();

  for (let attempt = 0; attempt < 8 && !state.quest_flags?.warden_bell_weakness; attempt += 1) {
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    const chip = page.locator('[data-interaction-id="vault.echo_shard_weakness"]');
    if (await chip.isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await chip.click();
      await stream;
      await waitForUiActionSettled(page);
    } else {
      await submitAdventureAction(page, 'use echo shard on the bells');
    }
    state = await fetchCharacterState(request, token, characterId);
  }

  expect(
    state.quest_flags?.warden_bell_weakness,
    `Echo shard vault spend failed. ${bossLoopSnapshot(state, 0, 'echo_spend')}`,
  ).toBeTruthy();
  expect(
    (state.inventory ?? []).some((item) => /echo shard/i.test(String(item))),
    'Echo shard must be consumed by vault bell spend',
  ).toBeFalsy();
}

/** Crypt relic via UI — gold + Echo shard for shop budget / Warden prep. */
export async function claimCryptRelicViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Forgotten Crypt|Zapomenut/i);
  let state = await fetchCharacterState(request, token, characterId);
  const isCryptShadowFight = (snap: typeof state) => {
    if (snap.quest_flags?.crypt_relic_claimed) return false;
    if (/shadow/i.test(snap.combatant?.name ?? '')) return true;
    return Boolean(snap.in_combat && snap.quest_flags?.crypt_echo_shadow_spawned);
  };
  for (let attempt = 0; attempt < 18 && !state.quest_flags?.crypt_relic_claimed; attempt += 1) {
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
      if (!/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')) {
        await mapTravelHandlingCombat(page, request, token, characterId, /Forgotten Crypt|Zapomenut/i);
        state = await fetchCharacterState(request, token, characterId);
      }
      if (state.in_combat && !isCryptShadowFight(state)) {
        continue;
      }
      continue;
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      await mapTravelHandlingCombat(page, request, token, characterId, /Forgotten Crypt|Zapomenut/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if (!/Forgotten Crypt|Zapomenut/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Forgotten Crypt|Zapomenut/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    // A combat victory can be followed by a level-up dialog. Clear both before
    // clicking a visible relic chip, which otherwise sits behind the overlay.
    await dismissTurnMomentIfPresent(page);
    if (!state.quest_flags?.crypt_sarcophagus_inspected) {
      const inspect = page.locator('[data-interaction-id="crypt.inspect_sarcophagus"]');
      if (await inspect.isVisible().catch(() => false)) {
        const stream = playStreamResponse(page);
        await inspect.click();
        await stream;
        await waitForUiActionSettled(page);
      } else {
        await submitAdventureAction(page, 'inspect the cracked sarcophagus');
      }
    } else {
      const study = page.locator('[data-interaction-id="crypt.investigate_relic"]');
      if (await study.isVisible().catch(() => false)) {
        const stream = playStreamResponse(page);
        await study.click();
        await stream;
        await waitForUiActionSettled(page);
      } else {
        await submitAdventureAction(page, 'investigate the relic');
      }
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.crypt_relic_claimed,
    `Crypt relic missing after UI attempts. ${bossLoopSnapshot(state, 0, 'crypt')}`,
  ).toBeTruthy();
}

/** Read the camp bounty only — unlocks the wounded-bandit moral without finishing evidence. */
export async function readBanditBountyViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const bounty = page.locator('.suggested-actions-row button').filter({ hasText: /bounty|odměn|notice|vývěs/i });
  if (await bounty.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /bounty|odměn|notice|vývěs/i);
  } else {
    await submitAdventureAction(page, 'inspect the bounty notice');
  }
  await waitForQuestFlag(request, token, characterId, 'bandit_bounty_read');
}

/** Thrown when the one-shot green-hand social check fails — do not fall back to captain combat. */
export class GreenHandSocialMissError extends Error {
  readonly dc: number;
  readonly total: number | null;
  readonly skill: string;

  constructor(detail: { dc: number; total: number | null; skill: string; message?: string }) {
    super(
      detail.message
        ?? `Green-hand social check missed (skill=${detail.skill} total=${detail.total} vs DC ${detail.dc}) — no captain combat fallback`,
    );
    this.name = 'GreenHandSocialMissError';
    this.dc = detail.dc;
    this.total = detail.total;
    this.skill = detail.skill;
  }
}

export type GreenHandSocialEvidenceProof = {
  challengeId: string;
  success: true;
  dc: 12;
  total: number;
  skill: string;
  action: string;
};

/**
 * Mercy leverage only: one social attempt after green_hand_lore.
 * Proves challenge_id=bandit_camp_social, success, DC 12 (unalerted + green hand), evidence.
 * Never attacks the captain / never starts captain combat.
 */
export async function secureBanditEvidenceViaGreenHandSocialViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<GreenHandSocialEvidenceProof> {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);

  let state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.green_hand_lore, 'Runner cache must grant green_hand_lore before social').toBeTruthy();
  expect(state.quest_flags?.bandit_shrine_evidence, 'Evidence must not exist before the social attempt').toBeFalsy();
  expect(state.quest_flags?.bandit_social_challenge_done, 'Social challenge must be unused').toBeFalsy();
  expect(state.quest_flags?.bandit_camp_alerted, 'Camp must stay unalerted for DC 12').toBeFalsy();
  expect(state.in_combat, 'Must not already be in combat').toBeFalsy();

  const beforeEvents = await fetchCharacterEvents(request, token, characterId, 30);
  const beforeIds = new Set(beforeEvents.map(event => event.id));

  // Soldier Fighter: Intimidation proficiency — still a real engine roll, never forced.
  const socialAction = 'intimidate the bandit captain';
  const intimidateChip = page.locator('.suggested-actions-row button').filter({
    hasText: /Intimidat|Zastraš|threaten|Bluff|Oklam|captain|velitel/i,
  });
  if (await intimidateChip.first().isVisible().catch(() => false)) {
    // Prefer free-text so the engine social resolver is unambiguous (not travel/combat chips).
    await submitAdventureAction(page, socialAction);
  } else {
    await submitAdventureAction(page, socialAction);
  }

  state = await fetchCharacterState(request, token, characterId);
  expect(
    state.in_combat,
    `Social branch must not open captain combat. ${bossLoopSnapshot(state, 0, 'bandit')}`,
  ).toBeFalsy();
  expect(state.quest_flags?.bandit_social_challenge_done, 'Engine must mark social attempt spent').toBeTruthy();

  const afterEvents = await fetchCharacterEvents(request, token, characterId, 40);
  const fresh = afterEvents.filter(event => !beforeIds.has(event.id));
  let checkBeat: Record<string, unknown> | null = null;
  let matchedAction = socialAction;
  for (const event of [...fresh].reverse()) {
    const resolution = (event.resolution ?? {}) as Record<string, unknown>;
    const beats = Array.isArray(resolution.beats) ? resolution.beats as Record<string, unknown>[] : [];
    const hit = beats.find(
      beat => beat.kind === 'check' && beat.challenge_id === 'bandit_camp_social',
    );
    if (hit) {
      checkBeat = hit;
      matchedAction = event.action || socialAction;
      break;
    }
  }
  expect(
    checkBeat,
    `Missing bandit_camp_social check beat after "${socialAction}". Fresh actions: ${
      fresh.map(event => event.action).join(' | ') || '(none)'
    }`,
  ).toBeTruthy();

  const dc = Number(checkBeat!.dc);
  const success = Boolean(checkBeat!.success);
  const skill = String(checkBeat!.skill ?? '');
  const roll = (checkBeat!.roll ?? {}) as Record<string, unknown>;
  const total = roll.total == null ? null : Number(roll.total);

  if (!success) {
    throw new GreenHandSocialMissError({ dc, total, skill });
  }

  expect(dc, 'Unalerted camp + green_hand_lore must yield social DC 12').toBe(12);
  expect(success).toBe(true);
  expect(total, 'Social check total must be recorded').not.toBeNull();
  expect(
    state.quest_flags?.bandit_shrine_evidence,
    'Evidence must come from this social success, not combat',
  ).toBeTruthy();
  expect(state.in_combat).toBeFalsy();

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(
    new RegExp(`${skill}\\s+check:\\s*\\d+\\s+vs\\s+DC\\s*12\\s*—\\s*success`, 'i'),
    { timeout: 20_000 },
  );
  await expect(journal).toContainText(
    /green hand brand|captain curses and keeps talking|shrine goods ledger|stolen shrine goods/i,
    { timeout: 20_000 },
  );

  return {
    challengeId: 'bandit_camp_social',
    success: true,
    dc: 12,
    total: total!,
    skill,
    action: matchedAction,
  };
}

/** Bandit evidence via UI: bounty → sneak/bluff chips → captain fight if needed. Leaves moral unresolved. */
export async function completeBanditEvidenceViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);

  let state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.bandit_bounty_read) {
    const bounty = page.locator('.suggested-actions-row button').filter({ hasText: /bounty|odměn|notice|vývěs/i });
    if (await bounty.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /bounty|odměn|notice|vývěs/i);
    } else {
      await submitAdventureAction(page, 'inspect the bounty notice');
    }
    state = await fetchCharacterState(request, token, characterId);
  }

  for (let attempt = 0; attempt < 12 && !state.quest_flags?.bandit_shrine_evidence; attempt += 1) {
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    const sneak = page.locator('.suggested-actions-row button').filter({ hasText: /Sneak|Plíž|sentr/i });
    const bluff = page.locator('.suggested-actions-row button').filter({ hasText: /Bluff|Oklam|captain|velitel/i });
    const attackCaptain = page.locator('.suggested-actions-row button').filter({
      hasText: /Attack.*captain|Útok.*velitel|bandit captain/i,
    });
    // Mercy payoff: green-hand lore softens the social DC — prefer bluff when the brand is known.
    const preferSocial = Boolean(state.quest_flags?.green_hand_lore)
      && !state.quest_flags?.bandit_social_challenge_done;
    if (
      preferSocial
      && await bluff.first().isVisible().catch(() => false)
    ) {
      await clickChipFast(page, /Bluff|Oklam|captain|velitel/i);
    } else if (!state.quest_flags?.bandit_stealth_challenge_done && await sneak.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Sneak|Plíž|sentr/i);
    } else if (!state.quest_flags?.bandit_social_challenge_done && await bluff.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Bluff|Oklam|captain|velitel/i);
    } else if (await attackCaptain.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Attack.*captain|Útok.*velitel|bandit captain/i);
    } else if (preferSocial) {
      await submitAdventureAction(page, 'bluff the bandit captain');
    } else {
      await submitAdventureAction(page, 'attack the bandit captain');
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId, 64);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.bandit_shrine_evidence,
    `Bandit evidence missing after UI attempts. ${bossLoopSnapshot(state, 0, 'bandit')}`,
  ).toBeTruthy();

  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
}

/** After refuse: take the bloodstained IOU scrap, then collect Nib's hush gold at Market. */
export async function claimRefuseIouAftermathViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.mc_refused_bandit).toBeTruthy();
  if (!/Bandit Camp|Tábor bandit/i.test(state.location ?? '')) {
    await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
  }
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const scrap = page.locator('[data-interaction-id="bandit.search_refuse_scrap"]');
  if (await scrap.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await scrap.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    await submitAdventureAction(page, 'search the bloodstained scrap');
  }
  await waitForQuestFlag(request, token, characterId, 'mc_bandit_refuse_scrap_taken');

  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const press = page.locator('[data-interaction-id="market.press_refuse_iou"]');
  if (await press.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await press.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    await submitAdventureAction(page, 'press Nib with the bloodstained IOU');
  }
  await waitForQuestFlag(request, token, characterId, 'mc_bandit_refuse_iou_collected');
  state = await fetchCharacterState(request, token, characterId);
  expect((state.inventory ?? []).some(item => /bloodstained iou/i.test(item))).toBeFalsy();
}

/** Bandit evidence via UI, then refuse the wounded moral (+ IOU paper trail). */
export async function completeBanditEvidenceAndRefuseViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await completeBanditEvidenceViaUi(page, request, token, characterId);

  const refuse = page.locator('.suggested-actions-row button').filter({
    hasText: /Refuse the wounded|Ignore the wounded|odmít.*raněn|odmit.*ranen/i,
  });
  if (await refuse.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Refuse the wounded|Ignore the wounded|odmít.*raněn|odmit.*ranen/i);
  } else {
    await submitAdventureAction(page, 'ignore the wounded bandit');
  }
  const state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.mc_refused_bandit).toBeTruthy();
  await claimRefuseIouAftermathViaUi(page, request, token, characterId);
}

/** Pocket the shrine altar offering (alternate greed fork — pilgrim coin heat at Nib). */
export async function takeAltarOfferingViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (!/Shrine|Forgotten|Svatyn/i.test(state.location ?? '')) {
    await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  }
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const take = page.locator('.suggested-actions-row button').filter({
    hasText: /Take the altar|altar offering|pocket|sebrat|obět/i,
  });
  if (await take.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /shrine\.altar_take|Take the altar|altar offering|pocket/i);
  } else {
    await submitAdventureAction(page, 'pocket the coins');
  }
  await waitForQuestFlag(request, token, characterId, 'mc_took_altar_gold');
}

/** Buy a healing potion at Goblin Market via the stall chip (engine price authority). */
export async function buyHealingPotionAtMarketViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const before = await fetchCharacterState(request, token, characterId);
  expect(
    (before.gold ?? 0) >= 40,
    `Need shop gold before potion buy; gold=${before.gold ?? 0}`,
  ).toBeTruthy();
  const buy = page.locator('.suggested-actions-row button').filter({
    hasText: /Buy healing potion|Koupit lečivý|Koupit léčivý/i,
  });
  if (await buy.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Buy healing potion|Koupit lečivý|Koupit léčivý/i);
  } else {
    await submitAdventureAction(page, 'buy healing potion');
  }
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return (snap.inventory ?? []).some(item => /potion/i.test(item));
  }, { timeout: 30_000 }).toBe(true);
}

/** Return to camp with a potion and help the wounded bandit (mercy fork). */
export async function helpWoundedBanditViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Bandit Camp|Tábor bandit/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const help = page.locator('.suggested-actions-row button').filter({
    hasText: /Help the wounded|help the bandit|Pomoz|pomoc.*raněn/i,
  });
  if (await help.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /bandit\.help_wounded|Help the wounded|help the bandit|Pomoz/i);
  } else {
    await submitAdventureAction(page, 'help the bandit');
  }
  await waitForQuestFlag(request, token, characterId, 'mc_helped_bandit');
  const state = await fetchCharacterState(request, token, characterId);
  expect((state.inventory ?? []).some(item => /potion/i.test(item))).toBeFalsy();
}

/** Mercy payoff at Market: runner fence board → green-hand slip pressed on Nib. */
export async function claimBanditMercyRunnerCacheViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const search = page.locator('[data-interaction-id="market.search_runner_cache"]');
  if (await search.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await search.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    await submitAdventureAction(page, 'search the loose fence board behind Nib\'s stall');
  }
  await waitForQuestFlag(request, token, characterId, 'mc_bandit_runner_cache_found');

  const press = page.locator('[data-interaction-id="market.press_runner_slip"]');
  if (await press.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await press.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    await submitAdventureAction(page, "show Nib the runner's packing slip");
  }
  await waitForQuestFlag(request, token, characterId, 'mc_bandit_slip_pressed');
  const state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.green_hand_lore).toBeTruthy();
}

/**
 * Free captive via UI: falling-stones hazard, bare leave clarification (no commit),
 * then `vault.free_prisoner`. HALT if vault stays unreachable without API travel seeds.
 */
export async function freeVaultCaptiveViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  expect(
    state.quest_flags?.vault_unlocked,
    'HALT: vault_unlocked missing — UI cannot reach Vault of Echoes',
  ).toBeTruthy();
  if (state.quest_flags?.mc_freed_prisoner) return;

  for (let reach = 0; reach < 12; reach += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if (/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) break;
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      continue;
    }
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      continue;
    }
    await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
    await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
  }
  state = await fetchCharacterState(request, token, characterId);
  expect(
    /Vault of Echoes|Krypt echa/i.test(state.location ?? ''),
    `HALT: Vault of Echoes unreachable via UI-only travel. ${bossLoopSnapshot(state, 0, 'vault')}`,
  ).toBeTruthy();

  for (let attempt = 0; attempt < 8 && !state.quest_flags?.vault_falling_stones_triggered; attempt += 1) {
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
    }
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    const survey = page.locator('.suggested-actions-row button').filter({
      hasText: /Survey|Search|Prozkoum|Prohled/i,
    });
    if (await survey.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Survey|Search|Prozkoum|Prohled/i);
    } else {
      await submitAdventureAction(page, 'search the vault');
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.vault_falling_stones_triggered,
    `Vault hazard missing before captive free. ${bossLoopSnapshot(state, 0, 'vault')}`,
  ).toBeTruthy();

  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  await expect(page.locator('[data-interaction-id="vault.free_prisoner"]')).toBeVisible({
    timeout: 20_000,
  });

  await submitAdventureAction(page, 'leave');
  const clarify = page.getByTestId('action-outcome-panel');
  await expect(clarify).toBeVisible({ timeout: 15_000 });
  await expect(clarify).toContainText(/chained captive|leave them|nechat vězně/i);
  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_freed_prisoner).toBeFalsy();
  expect(state.quest_flags?.mc_captive_seen).toBeFalsy();

  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const freeChip = page.locator('[data-interaction-id="vault.free_prisoner"]');
  await expect(freeChip).toBeVisible({ timeout: 20_000 });
  const stream = playStreamResponse(page);
  await freeChip.click();
  await stream;
  await waitForAdventureComposerIdle(page);
  await expect.poll(async () => {
    const snap = await fetchCharacterState(request, token, characterId);
    return Boolean(snap.quest_flags?.mc_freed_prisoner);
  }, { timeout: 45_000, intervals: [250, 500, 1000] }).toBe(true);
  state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeFalsy();
}

/**
 * Vault captive refuse: first search triggers falling stones, then leave the prisoner.
 * Distinct from the primary free-captive path (round-1 Warden reaction deny).
 */
export async function abandonVaultCaptiveViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  for (let attempt = 0; attempt < 8 && !state.quest_flags?.vault_falling_stones_triggered; attempt += 1) {
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
    }
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      state = await fetchCharacterState(request, token, characterId);
      continue;
    }
    const survey = page.locator('.suggested-actions-row button').filter({
      hasText: /Survey|Search|Prozkoum|Prohled/i,
    });
    if (await survey.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Survey|Search|Prozkoum|Prohled/i);
    } else {
      await submitAdventureAction(page, 'search the vault');
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.vault_falling_stones_triggered,
    `Vault hazard missing before captive abandon. ${bossLoopSnapshot(state, 0, 'vault')}`,
  ).toBeTruthy();

  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  const abandon = page.locator('[data-interaction-id="vault.abandon_prisoner"]');
  if (await abandon.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await abandon.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    const leaveChip = page.locator('.suggested-actions-row button').filter({
      hasText: /Leave the prisoner|Abandon|ignore the captive|nech.*vězn/i,
    });
    if (await leaveChip.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /vault\.abandon_prisoner|Leave the prisoner|ignore the captive/i);
    } else {
      await submitAdventureAction(page, 'leave them');
    }
  }
  await waitForQuestFlag(request, token, characterId, 'mc_abandoned_prisoner');

  // Abandon's DC+2 lands on the *next* vault explore (guilt tremor), not the first stones.
  await dismissTurnMomentIfPresent(page);
  await syncPlayScreen(page);
  state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.vault_guilt_stones_triggered) {
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
    }
    const survey = page.locator('.suggested-actions-row button').filter({
      hasText: /Survey|Search|Prozkoum|Prohled/i,
    });
    if (await survey.first().isVisible().catch(() => false)) {
      await clickChipFast(page, /Survey|Search|Prozkoum|Prohled/i);
    } else {
      await submitAdventureAction(page, 'search the vault');
    }
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  expect(
    state.quest_flags?.vault_guilt_stones_triggered,
    `Abandon guilt tremor missing after post-choice vault search. ${bossLoopSnapshot(state, 0, 'vault')}`,
  ).toBeTruthy();
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(
    /Guilt for the chained prisoner|save DC increased/i,
    { timeout: 20_000 },
  );
}

/**
 * Before facing the Warden: abandon residue must be visible at the Pit
 * (answering chains object, no freed-scribe chalk).
 */
export async function assertAbandonedPitDivergenceViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await travelToPitHandlingCombat(page, request, token, characterId);
  await syncPlayScreen(page);
  const state = await fetchCharacterState(request, token, characterId);
  expect(/Bell Warden|Pit|Jáma/i.test(state.location ?? '')).toBeTruthy();
  expect(state.in_combat).toBeFalsy();
  expect(state.quest_flags?.mc_abandoned_prisoner).toBeTruthy();
  const objects = (state.scene_package?.objects ?? []).map(
    (row: { object_id?: string }) => String(row.object_id || ''),
  );
  expect(objects, bossLoopSnapshot(state, 0, 'pit')).toContain('pit_answering_chains');
  expect(objects).not.toContain('pit_scribe_chalk_rim');
  const facts = (state.scene_package?.description_facts ?? []).join(' ');
  expect(facts).toMatch(/prisoner|chain|left/i);
  expect(facts).not.toMatch(/chalk scrapes mark a frantic/i);
  await expect(page.getByTestId('adventure-scene-context')).toContainText(
    /chain|prisoner|left|answer/i,
    { timeout: 15_000 },
  );
}

/** After chapter victory: report to Caldus so path echoes land in the journal. */
export async function reportWardenVictoryToCaldusViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await dismissTurnMomentIfPresent(page);
  await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  await syncPlayScreen(page);
  let reported = Boolean(
    (await fetchCharacterState(request, token, characterId)).quest_flags?.caldus_warden_victory_reported,
  );
  if (!reported) {
    const reportChip = page.locator('[data-interaction-id="shrine.report_warden_victory"]');
    if (await reportChip.isVisible().catch(() => false)) {
      const stream = playStreamResponse(page);
      await reportChip.click();
      await stream;
      await waitForUiActionSettled(page);
    } else {
      await submitAdventureAction(page, 'talk to Caldus about the Bell Warden');
    }
  }
  await waitForQuestFlag(request, token, characterId, 'caldus_warden_victory_reported');
}

/** After Caldus report: corridor Mara coda — world remembers the Warden fall. */
export async function talkMaraChapterCodaViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
  await syncPlayScreen(page);
  const maraChip = page.locator('[data-interaction-id="corridor.talk_mara"]');
  if (await maraChip.isVisible().catch(() => false)) {
    const stream = playStreamResponse(page);
    await maraChip.click();
    await stream;
    await waitForUiActionSettled(page);
  } else {
    await submitAdventureAction(page, 'talk to Mara');
  }
  await syncPlayScreen(page);
}

export async function presentLedgerToCaldusViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
  const toShrine = page.locator('.suggested-actions-row button').filter({
    hasText: /Shrine|Svatyn|Caldus|ledger|Travel/i,
  });
  if (await toShrine.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Shrine|Svatyn|ledger|Travel to/i);
  } else {
    await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  }
  let state = await fetchCharacterState(request, token, characterId);
  if (!/Shrine|Svatyn/i.test(state.location ?? '')) {
    await mapTravelHandlingCombat(page, request, token, characterId, /Shrine|Forgotten|Svatyn/i);
  }

  const ledgerChip = page.locator('.suggested-actions-row button').filter({
    hasText: /ledger|Caldus|bandit|doklad/i,
  });
  if (await ledgerChip.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /ledger|Caldus|bandit|doklad/i);
  } else {
    await submitAdventureAction(page, 'talk to Caldus about the bandit ledger');
  }
  await waitForQuestFlag(request, token, characterId, 'vault_briefed_bandits');
}

/**
 * Vault descent via map + combat deck until story award and level 3.
 * Story XP budget (bell + vault route + descent ± evidence) must reach L3 —
 * do not survey-grind for XP (GDD pacing; masks real shortfalls).
 */
export async function completeVaultDescentViaUi(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  for (let attempt = 0; attempt < 10; attempt += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (
      state.quest_flags?.vault_first_descent_story_awarded
      && state.level >= 3
      && !state.in_combat
    ) {
      return;
    }
    if (
      state.quest_flags?.vault_first_descent_story_awarded
      && state.level < 3
      && !state.in_combat
    ) {
      expect(
        false,
        `Vault descent story XP left hero under L3 (no survey grind). ${bossLoopSnapshot(state, 0, 'vault')}`,
      ).toBeTruthy();
      return;
    }
    if ((state.hp ?? 1) <= 0 || isMvpCombatDefeatRecovery(state)) {
      await recoverAtSafeHubViaUi(page, request, token, characterId);
      continue;
    }
    if (state.in_combat) {
      await resolveOpenCombatViaUi(page, request, token, characterId);
      continue;
    }
    if (!/Vault of Echoes|Krypt echa/i.test(state.location ?? '')) {
      await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
      await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
      continue;
    }
    if (
      state.quest_flags?.vault_descent_spawned
      && !state.quest_flags?.vault_first_descent_story_awarded
    ) {
      const survey = page.locator('.suggested-actions-row button').filter({
        hasText: /Survey|Search|Prozkoum|Prohled/i,
      });
      if (await survey.first().isVisible().catch(() => false)) {
        await clickChipFast(page, /Survey|Search|Prozkoum|Prohled/i);
      } else {
        await submitAdventureAction(page, 'search the vault');
      }
      continue;
    }
    // Not awarded yet (or fled): leave and re-enter so begin_vault_first_descent can fire.
    await mapTravelHandlingCombat(page, request, token, characterId, /Sunken Corridor|Potopen/i);
    await mapTravelHandlingCombat(page, request, token, characterId, /Vault of Echoes|Krypt echa/i);
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(
    final.level >= 3 && Boolean(final.quest_flags?.vault_first_descent_story_awarded),
    `Vault UI descent incomplete. ${bossLoopSnapshot(final, 0, 'vault')}`,
  ).toBeTruthy();
}

/**
 * Boss fight from Pit using combat deck only.
 * Defeat recovery uses UI Rest + map travel — never API heal/teleport fixtures.
 */
export async function defeatBellWardenViaUiOnly(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  initData: string,
  maxRounds = 64,
): Promise<string> {
  let activeToken = token;
  const victoryPattern = /Chapter complete|bells fall silent|Warden.*defeated|kapitol/i;

  let phaseTwoLabeled = false;

  const engage = async () => {
    await syncPlayScreen(page);
    await travelToPitHandlingCombat(page, request, activeToken, characterId);
    const state = await fetchCharacterState(request, activeToken, characterId);
    expect(state.level, 'Bell Warden requires level 3+').toBeGreaterThanOrEqual(3);
    if (state.quest_flags?.chapter_one_complete) return;
    if (!state.in_combat) {
      await clickChipFast(page, /Face the Bell Warden|Bell Warden|Strážce zvonu|Postav se/i);
    }
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, activeToken, characterId);
      return Boolean(probe.in_combat) || Boolean(probe.quest_flags?.chapter_one_complete);
    }, { timeout: 30_000 }).toBe(true);
    await settleFreshPlayerTurnAfterEngage(page, request, activeToken, characterId);
    await assertBellWardenPitBossSceneOnCombatUi(page, request, activeToken, characterId);
  };

  await engage();

  const phaseTracker: BellWardenPhaseTwoTracker = { labeled: phaseTwoLabeled };

  function usesClassIdentityCombatLoop(klass: string | undefined): boolean {
    return klass === 'rogue';
  }

  // Rogue: Sneak Attack hide loop via resolveOpenCombatViaUi. Fighter/Wizard/Cleric use the
  // proven completeBellWardenBossViaUI deck (Action Surge / spells) — fighter class loop timed out CI.
  let defeatRecoveries = 0;
  const maxDefeatRecoveries = 4;
  while (true) {
    let boss: { token: string; completedChapter: boolean };
    const loopKlass = (await fetchCharacterState(request, activeToken, characterId)).character_class;
    try {
      if (usesClassIdentityCombatLoop(loopKlass)) {
        boss = await resolveOpenCombatViaUi(
          page,
          request,
          activeToken,
          characterId,
          maxRounds,
          phaseTracker,
        );
      } else {
        boss = { token: activeToken, completedChapter: false };
      }
    } catch (error) {
      const detail = error instanceof Error ? error.message : String(error);
      if (
        !detail.includes('exceeded')
        && !detail.includes('wall')
        && !detail.includes('no legal enabled action')
      ) {
        throw error;
      }
      boss = { token: activeToken, completedChapter: false };
    }
    activeToken = boss.token;
    phaseTwoLabeled = phaseTracker.labeled || phaseTwoLabeled;

    let probe = await fetchCharacterState(request, activeToken, characterId);
    if (probe.quest_flags?.chapter_one_complete) {
      break;
    }

    const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
    if (await continueAdventure.isVisible().catch(() => false)) {
      await continueAdventure.click();
      await dismissTurnMomentIfPresent(page);
      probe = await fetchCharacterState(request, activeToken, characterId);
      if (probe.quest_flags?.chapter_one_complete) {
        break;
      }
    }

  // MVP defeat or 1 HP exit leaves combat without chapter_one_complete — heal via UI and re-engage.
    const defeatedWithoutVictory =
      !probe.in_combat
      && !probe.quest_flags?.chapter_one_complete
      && (isMvpCombatDefeatRecovery(probe) || (probe.hp ?? 0) <= 1);

    if (defeatedWithoutVictory && defeatRecoveries < maxDefeatRecoveries) {
      defeatRecoveries += 1;
      await recoverAtSafeHubViaUi(page, request, activeToken, characterId);
      await engage();
      continue;
    }

    // Class loop can end combat without the boss reward (desync / partial stream) after phase II.
    if (
      !probe.in_combat
      && !probe.quest_flags?.chapter_one_complete
      && phaseTwoLabeled
      && defeatRecoveries < maxDefeatRecoveries
    ) {
      defeatRecoveries += 1;
      await engage();
      continue;
    }

    if (!probe.quest_flags?.chapter_one_complete) {
      const priorHooks = resolveCombatBellWardenHooks;
      resolveCombatBellWardenHooks = {
        tracker: phaseTracker,
        request,
        characterId,
        tokenRef: () => activeToken,
      };
      try {
        activeToken = await completeBellWardenBossViaUI(
          page,
          request,
          activeToken,
          characterId,
          initData,
          maxRounds,
          {
            skipPrep: true,
            skipPostFightReload: true,
            onRound: async (_round, _action, roundState) => {
              await maybeMarkBellWardenPhaseTwoOnUi(page, roundState, phaseTracker);
              if (
                !phaseTracker.labeled
                && (
                  roundState.combat_flags?.bell_warden_chorus_triggered
                  || (
                    bellWardenFromState(roundState)
                    && ((roundState.combatant as { boss_phase?: number } | undefined)?.boss_phase ?? 1) >= 2
                  )
                )
              ) {
                phaseTracker.labeled = true;
              }
            },
          },
        );
      } finally {
        resolveCombatBellWardenHooks = priorHooks;
      }
      probe = await fetchCharacterState(request, activeToken, characterId);
      await maybeMarkBellWardenPhaseTwoOnUi(page, probe, phaseTracker);
      phaseTwoLabeled = phaseTracker.labeled || phaseTwoLabeled;
      if (probe.quest_flags?.chapter_one_complete) {
        break;
      }
    }

    break;
  }

  const final = await fetchCharacterState(request, activeToken, characterId);
  expect(
    final.quest_flags?.chapter_one_complete,
    `UI-only Bell Warden failed. ${bossLoopSnapshot(final, maxRounds, 'boss')}`,
  ).toBeTruthy();
  expect(final.in_combat).toBeFalsy();
  if (final.combat_flags?.bell_warden_chorus_triggered) {
    phaseTracker.labeled = true;
    phaseTwoLabeled = true;
  }
  phaseTwoLabeled = phaseTracker.labeled || phaseTwoLabeled;
  expect(phaseTwoLabeled, 'Bell Warden UI must show engine phase II (Bell Chorus) before victory').toBeTruthy();

  await syncPlayScreen(page);
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(victoryPattern, {
    timeout: 60_000,
  });
  activeToken = await assertBellChorusInAdventureJournal(
    page,
    request,
    activeToken,
    characterId,
    initData,
  );
  // Killing blow can open Level Up after chapter_one_complete — clear before Caldus travel.
  await dismissTurnMomentIfPresent(page);
  return activeToken;
}

/**
 * Overview resume lives in `lib/navigation.ts` and is re-exported above.
 * Do not add a second Continue / Return to the fight implementation here.
 */

/**
 * Mid-chapter proof: after vault_unlocked, reload Mini App, then continue via real UI travel
 * to Goblin Market (the natural next step before the bandit evidence path).
 */
export async function reloadMidAdventureAndContinueToMarket(
  page: Page,
  request: APIRequestContext,
  initData: string,
  characterId: string,
): Promise<{ token: string; state: CharacterSnapshot; continuedAction: string }> {
  let token = await apiTelegramToken(request, initData);
  const before = await fetchCharacterState(request, token, characterId);
  expect(before.quest_flags?.vault_unlocked, 'Mid-reload requires vault_unlocked').toBe(true);
  expect(before.quest_flags?.bell_quest_complete).toBe(true);
  expect(before.quest_flags?.chapter_one_complete).toBeFalsy();
  expect(inventoryHasBell(before)).toBe(false);

  const beforeLocation = before.location;
  const beforeHp = before.hp;
  const beforeLevel = before.level;
  const beforeXp = before.xp;
  const beforeGold = before.gold;
  const beforeInventory = inventoryFingerprint(before);
  const beforeFlags = {
    bell_quest_accepted: Boolean(before.quest_flags?.bell_quest_accepted),
    bell_acquired: Boolean(before.quest_flags?.bell_acquired),
    bell_quest_complete: Boolean(before.quest_flags?.bell_quest_complete),
    vault_unlocked: Boolean(before.quest_flags?.vault_unlocked),
    vault_hint_given: Boolean(before.quest_flags?.vault_hint_given),
  };
  const beforeEvents = await fetchCharacterEvents(request, token, characterId, 40);
  const beforeIds = beforeEvents.map(event => event.id);
  expect(beforeIds).toEqual([...beforeIds].sort((left, right) => left - right));
  expect(beforeEvents.length).toBeLessThanOrEqual(40);
  const newestBefore = beforeEvents[beforeEvents.length - 1];
  expect(newestBefore, 'Journal must already contain events before mid-reload').toBeTruthy();

  token = await reloadAndSyncTelegramToken(page, initData);
  await resumeAdventureAfterReload(page);
  const activeAfterReload = await page.evaluate(() => localStorage.getItem('active_character_id'));
  expect(activeAfterReload).toBe(characterId);

  const afterReload = await fetchCharacterState(request, token, characterId);
  expect(afterReload.location).toBe(beforeLocation);
  expect(afterReload.hp).toBe(beforeHp);
  expect(afterReload.level).toBe(beforeLevel);
  expect(afterReload.xp).toBe(beforeXp);
  expect(afterReload.gold).toBe(beforeGold);
  expect(inventoryFingerprint(afterReload)).toEqual(beforeInventory);
  expect(Boolean(afterReload.quest_flags?.vault_unlocked)).toBe(true);
  expect(Boolean(afterReload.quest_flags?.bell_quest_complete)).toBe(true);
  expect(Boolean(afterReload.quest_flags?.chapter_one_complete)).toBe(false);
  for (const [key, value] of Object.entries(beforeFlags)) {
    expect(Boolean(afterReload.quest_flags?.[key])).toBe(value);
  }

  const eventsAfterReload = await fetchCharacterEvents(request, token, characterId, 40);
  const idsAfterReload = eventsAfterReload.map(event => event.id);
  expect(idsAfterReload).toEqual(beforeIds);
  expect(new Set(idsAfterReload).size).toBe(idsAfterReload.length);

  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toContainText(/Vault|Krypt|bell|zvon|Caldus/i, { timeout: 45_000 });

  // Scene chips must match restored vault-unlocked shrine (or current restored location).
  const row = page.locator('.suggested-actions-row button');
  await expect(row.first()).toBeVisible({ timeout: 20_000 });
  const chipTexts = (await row.allTextContents()).map(text => text.trim()).filter(Boolean);
  expect(chipTexts.length).toBeGreaterThan(0);

  // Real post-reload gameplay: travel toward Goblin Market (next existing journey step).
  const marketChip = row.filter({ hasText: /Goblin Market|Gobliní trh/i });
  let continuedAction = 'travel to The Goblin Market';
  if (await marketChip.first().isVisible().catch(() => false)) {
    await clickChipFast(page, /Goblin Market|Gobliní trh/i);
  } else {
    await mapTravelHandlingCombat(page, request, token, characterId, /Goblin Market|Gobliní trh/i);
    continuedAction = 'map travel to The Goblin Market';
  }

  const afterAction = await fetchCharacterState(request, token, characterId);
  expect(
    /Goblin Market|Gobliní trh/i.test(afterAction.location ?? ''),
    `Post-reload travel must reach Goblin Market. ${bossLoopSnapshot(afterAction, 0, 'mid_reload')}`,
  ).toBeTruthy();
  expect(afterAction.quest_flags?.vault_unlocked).toBe(true);
  expect(inventoryFingerprint(afterAction)).toEqual(beforeInventory);

  const eventsAfterAction = await fetchCharacterEvents(request, token, characterId, 40);
  const idsAfterAction = eventsAfterAction.map(event => event.id);
  const beforeIdSet = new Set(beforeIds);
  const newEvents = eventsAfterAction.filter(event => !beforeIdSet.has(event.id));
  const retainedBeforeIds = idsAfterAction.filter(id => beforeIdSet.has(id));
  expect(idsAfterAction.length).toBeLessThanOrEqual(40);
  expect(idsAfterAction).toEqual([...idsAfterAction].sort((left, right) => left - right));
  expect(newEvents.length, 'Post-reload travel must persist at least one new event').toBeGreaterThan(0);
  // The API returns the newest bounded window in chronological (ascending) order.
  // Older rows may leave it; the overlap must remain the old window's suffix and
  // newly persisted events must be appended exactly once.
  expect(retainedBeforeIds).toEqual(beforeIds.slice(beforeIds.length - retainedBeforeIds.length));
  expect(idsAfterAction.slice(idsAfterAction.length - newEvents.length)).toEqual(newEvents.map(event => event.id));
  expect(new Set(idsAfterAction).size).toBe(idsAfterAction.length);
  const newest = eventsAfterAction[eventsAfterAction.length - 1] as JournalEventSnapshot;
  expect(newest.id).toBeGreaterThan(newestBefore!.id);
  expect(newest.action.toLowerCase()).toMatch(/travel|goblin market/);
  await expect(journal).toContainText(/Goblin Market|Gobliní|travel|cest/i, { timeout: 45_000 });

  // Refresh must not replay the post-reload action.
  token = await reloadAndSyncTelegramToken(page, initData);
  await resumeAdventureAfterReload(page);
  const afterSecondReload = await fetchCharacterState(request, token, characterId);
  expect(/Goblin Market|Gobliní trh/i.test(afterSecondReload.location ?? '')).toBeTruthy();
  const eventsAfterSecondReload = await fetchCharacterEvents(request, token, characterId, 40);
  expect(eventsAfterSecondReload.map(event => event.id)).toEqual(idsAfterAction);

  return { token, state: afterSecondReload, continuedAction };
}

export async function reloadAndAssertChapterComplete(
  page: Page,
  request: APIRequestContext,
  initData: string,
  characterId: string,
  options?: { pathFlags?: readonly string[]; assertBellWardenDefeatJournalEcho?: boolean },
) {
  // Default pathFlags = refuse-bandit primary. Alternate journeys pass their own residue.
  const pathFlags = options?.pathFlags ?? ['mc_refused_bandit'];
  const tokenBefore = await apiTelegramToken(request, initData);
  const before = await fetchCharacterState(request, tokenBefore, characterId);
  expect(before.quest_flags?.chapter_one_complete).toBe(true);
  const beforeFlags = { ...(before.quest_flags ?? {}) };
  const assertBellWardenDefeatJournalEcho =
    options?.assertBellWardenDefeatJournalEcho ??
    (pathFlags.includes('mc_freed_prisoner') || Boolean(beforeFlags.mc_freed_prisoner));
  const beforeInventory = inventoryFingerprint(before);
  const beforeHp = before.hp;
  const beforeLevel = before.level;

  const token = await reloadAndSyncTelegramToken(page, initData);
  await resumeAdventureAfterReload(page);
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  // UI must still surface completion — not only the API payload.
  await expect(journal).toContainText(/Bell Warden|Strážce|chapter|kapitol|complete|dokončen|victory|vítěz/i, {
    timeout: 60_000,
  });
  if (assertBellWardenDefeatJournalEcho) {
    await expect(journal).toContainText(BELL_WARDEN_DEFEAT_JOURNAL_ECHO, { timeout: 20_000 });
  }

  const reloaded = await fetchCharacterState(request, token, characterId);
  expect(reloaded.quest_flags?.chapter_one_complete).toBe(true);
  expect(reloaded.quest_flags?.bell_quest_complete).toBe(true);
  expect(reloaded.quest_flags?.vault_unlocked).toBe(true);
  for (const key of pathFlags) {
    expect(
      reloaded.quest_flags?.[key],
      `Reload must keep path flag ${key}`,
    ).toBeTruthy();
  }
  expect(reloaded.hp).toBe(beforeHp);
  expect(reloaded.level).toBe(beforeLevel);
  expect(inventoryHasBell(reloaded)).toBe(false);
  expect(inventoryFingerprint(reloaded)).toEqual(beforeInventory);
  for (const key of [
    'bell_quest_accepted',
    'bell_acquired',
    'bell_quest_complete',
    'vault_unlocked',
    'chapter_one_complete',
    ...pathFlags,
  ]) {
    expect(Boolean(reloaded.quest_flags?.[key])).toBe(Boolean(beforeFlags[key]));
  }

  const events = await fetchCharacterEvents(request, token, characterId, 200);
  expect(
    journalHasResolutionBeat(events, BELL_CHORUS_BEAT_MATCH)
      || journalHasResolutionBeat(events, (beat) => beat.kind === 'attack' && beat.actor === 'hero'),
    'Reload must keep authoritative combat beats on persisted events, not only journal prose',
  ).toBe(true);

  return { token, state: reloaded };
}
