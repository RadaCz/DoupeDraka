import { randomUUID } from 'node:crypto';
import { expect, type APIRequestContext, type Page } from '@playwright/test';
import {
  apiTelegramToken,
  beginCaptureTelegramAuth,
  playStreamResponse,
  waitForAdventureComposerReady,
  waitForGameScreenIdle,
} from './telegram.ts';

const E2E_API_BASE = 'http://127.0.0.1:8001';
const MELEE_REACH_FT = 5;

function combatDistanceFt(state: CharacterSnapshot): number {
  return (
    state.combat_tactics?.distance_ft
    ?? state.combat_distance_ft
    ?? 0
  );
}

function movementRemainingFt(state: CharacterSnapshot): number {
  return (
    state.combat_tactics?.movement_remaining_ft
    ?? state.combat_movement_remaining_ft
    ?? 0
  );
}

export function isCombatReactionPending(state: CharacterSnapshot): boolean {
  return Boolean(state.combat_reaction_pending && (state.combat_reaction_pending as { kind?: string }).kind);
}

function reactionPending(state: CharacterSnapshot): boolean {
  return isCombatReactionPending(state);
}

/** Test/E2E default: clear Shield window without casting (production leaves choice to the player). */
export async function resolvePendingReactionForE2E(
  request: APIRequestContext,
  token: string,
  characterId: string,
  options?: { autoDecline?: boolean },
) {
  const autoDecline = options?.autoDecline !== false;
  if (!autoDecline) return;
  let state = await fetchCharacterState(request, token, characterId);
  if (!reactionPending(state)) return;
  await postGameAction(request, token, characterId, 'decline reaction');
  state = await fetchCharacterState(request, token, characterId);
  expect(reactionPending(state)).toBeFalsy();
}

/** Resolve the real L4 choice in UI journeys before another control click. */
export async function resolveAbilityChoiceIfPresent(page: Page): Promise<boolean> {
  // After reload, wait for account bootstrap before checking the modal. The main
  // navigation is rendered with the restored character, including a pending L4 choice.
  await expect(
    page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i }),
  ).toBeVisible({ timeout: 60_000 });
  const abilityChoice = page.locator('.turn-moment-overlay .ability-choice-card').first();
  if (!(await abilityChoice.isVisible().catch(() => false))) return false;

  // A level-up can arrive in the same stream turn that ends combat. Wait for
  // the active Play surface to finish before inspecting enabled choices; the
  // Adventure section itself has no aria-busy attribute.
  await waitForGameScreenIdle(page);
  if (!(await abilityChoice.isVisible().catch(() => false))) return false;

  const availableAbility = abilityChoice.locator('.ability-choice-option:not(:disabled)').first();
  // The dialog can render on the same frame as the combat victory, while the
  // action that granted the level-up still leaves the choice controls disabled.
  // Wait for the real player control to become available instead of treating
  // that transition frame as a missing modal.
  await expect(
    availableAbility,
    'A pending level-up must expose an enabled ability choice before the player continues',
  ).toBeVisible({ timeout: 15_000 });
  await availableAbility.click();
  await expect(
    availableAbility,
    'The required ability choice must be selected before applying level-up growth',
  ).toHaveAttribute('aria-pressed', 'true');
  const applyGrowth = abilityChoice.getByRole('button', { name: /Apply growth|Potvrdit růst/i });
  await expect(applyGrowth).toBeEnabled();
  await applyGrowth.click();
  await expect(abilityChoice).toHaveCount(0, { timeout: 60_000 });
  const growthApplied = page.getByRole('dialog', { name: /Growth applied|Růst dokončen/i });
  // Victory and other turn moments may remain open on the same page. Only
  // wait for the growth-specific confirmation; requiring every overlay to
  // disappear can block a completed chapter victory screen.
  const hasGrowthConfirmation = await growthApplied
    .waitFor({ state: 'visible', timeout: 2_000 })
    .then(() => true)
    .catch(() => false);
  if (hasGrowthConfirmation) {
    await growthApplied
      .getByRole('button', { name: /Continue adventure|Pokračovat v dobrodružství/i })
      .click();
    await expect(growthApplied).toHaveCount(0, { timeout: 15_000 });
  }
  return true;
}

/** Dismiss pinned combat Attack/End-turn coaching without global Got-it ambiguity. */
export async function dismissCombatBasicsCoachIfPresent(page: Page) {
  const coach = page.getByTestId('combat-basics-onboarding');
  if (!(await coach.isVisible().catch(() => false))) return;
  const dismiss = coach.getByRole('button', { name: /Got it|Rozumím|Rozumim/i });
  await dismiss.scrollIntoViewIfNeeded();
  await dismiss.click();
  await expect(coach).toHaveCount(0, { timeout: 15_000 });
}

/** Combat stream clicks require deck + scene idle — composer waits do not cover the fight surface. */
export async function waitForCombatDeckReady(page: Page) {
  await resolveAbilityChoiceIfPresent(page);
  await dismissCombatBasicsCoachIfPresent(page);
  const combatScreen = page.locator('section.combat-screen').first();
  if (await combatScreen.isVisible().catch(() => false)) {
    await expect(combatScreen).not.toHaveAttribute('aria-busy', 'true', { timeout: 45_000 });
  }
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  await expect(deck).toBeVisible({ timeout: 15_000 });
  await expect(deck).not.toHaveAttribute('data-busy', 'true', { timeout: 45_000 });
}

/** Resolve the existing queued combat/growth overlays before another screen action. */
export async function dismissTurnMomentIfPresent(page: Page) {
  // A reload can briefly show Overview before persisted growth/victory moments
  // hydrate. Wait for the restored app shell before deciding there is nothing to dismiss.
  await expect(
    page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i }),
  ).toBeVisible({ timeout: 60_000 });
  await waitForGameScreenIdle(page);
  const overlay = page.locator('.turn-moment-overlay');
  // A boss victory and level-up may be queued together. Dismiss only the frontmost
  // moment, then let the next iteration handle what it reveals.
  for (let i = 0; i < 8; i += 1) {
    if (!(await overlay.first().isVisible().catch(() => false))) return;
    if (await resolveAbilityChoiceIfPresent(page)) {
      continue;
    }
    const continueBtn = overlay.first().getByRole('button', {
      name: /Continue adventure|Pokračovat v dobrodružství|Continue|Pokračovat/i,
    });
    if (await continueBtn.isVisible().catch(() => false)) {
      await continueBtn.click();
    } else {
      await page.keyboard.press('Escape');
    }
  }
  await expect(overlay).toHaveCount(0, { timeout: 15_000 });
}

/** Sprint 27+ vault kobold opens at range — mirror ``resolve_combat_action_for_simulation`` advance loop. */
export async function advanceIntoMeleeIfNeeded(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await resolvePendingReactionForE2E(request, token, characterId);
  const state = await fetchCharacterState(request, token, characterId);
  if (!state.in_combat || state.combat_turn !== 'player') return;
  let distance = combatDistanceFt(state);
  let moveLeft = movementRemainingFt(state);
  while (moveLeft > 0 && distance > MELEE_REACH_FT) {
    const step = Math.min(moveLeft, distance - MELEE_REACH_FT);
    if (step <= 0) break;
    await postGameAction(request, token, characterId, `advance ${step} ft`);
    const next = await fetchCharacterState(request, token, characterId);
    distance = combatDistanceFt(next);
    moveLeft = movementRemainingFt(next);
    if (next.combat_turn !== 'player') break;
  }
}

export async function postCombatAttack(
  request: APIRequestContext,
  token: string,
  characterId: string,
  foeName: string,
) {
  await expect.poll(async () => {
    let probe = await fetchCharacterState(request, token, characterId);
    if (reactionPending(probe)) {
      await postGameAction(request, token, characterId, 'decline reaction');
      probe = await fetchCharacterState(request, token, characterId);
    }
    return !probe.in_combat || probe.combat_turn === 'player';
  }, { timeout: 60_000, intervals: [200, 400, 800] }).toBe(true);
  await advanceIntoMeleeIfNeeded(request, token, characterId);
  await postGameAction(request, token, characterId, `attack ${foeName}`);
  await resolvePendingReactionForE2E(request, token, characterId);
  const state = await fetchCharacterState(request, token, characterId);
  const flags = state.combat_flags ?? {};
  if (state.in_combat && state.combat_turn === 'player') {
    const dist = combatDistanceFt(state);
    const moveLeft = movementRemainingFt(state);
    if (flags.action_used && !flags.bonus_action_used) {
      await postGameAction(request, token, characterId, 'end turn');
    } else if (!flags.action_used && moveLeft === 0 && dist > MELEE_REACH_FT) {
      /* Mirror tests/combat_turn_helpers — close turn after partial advance without a legal attack. */
      await postGameAction(request, token, characterId, 'end turn');
    }
  }
  await closeCombatTurnIfStalled(request, token, characterId);
}

export type CharacterSnapshot = {
  name?: string;
  character_class?: string;
  level: number;
  xp?: number;
  gold?: number;
  hp?: number;
  max_hp?: number;
  inventory?: string[];
  armor_class?: number;
  /** Mirrors character.narration_language from the API payload when present. */
  narration_language?: string;
  quest_flags?: Record<string, boolean>;
  location: string;
  in_combat?: boolean;
  combatant?: { name?: string; hp?: number; max_hp?: number } | null;
  combat_turn?: string;
  combat_round?: number;
  dodging?: boolean;
  combat_distance_ft?: number;
  combat_movement_remaining_ft?: number;
  combat_tactics?: {
    distance_ft?: number;
    movement_remaining_ft?: number;
    speed_ft?: number;
    weapon_range?: { allowed?: boolean; weapon_type?: string };
    spells?: Array<{
      name: string;
      range_ft: number | null;
      can_cast: boolean;
      denial?: string | null;
    }>;
  };
  combat_flags?: Record<string, boolean>;
  combat_reaction_pending?: Record<string, unknown>;
  conditions?: Array<{ condition_id: string }>;
  fighting_style?: string;
  divine_domain?: string;
  second_wind_available?: boolean;
  action_surge_available?: boolean;
  channel_divinity_available?: boolean;
  arcane_recovery_available?: boolean;
  arcane_recovery_ready?: boolean;
  known_spells?: string[];
  prepared_spells?: string[];
  spell_slots?: Record<string, number>;
  expertise_skills?: string[];
  concentration_spell?: string;
  mage_armor_active?: boolean;
  abilities?: Record<string, number>;
  pending_ability_score_improvement?: boolean;
  ability_drain?: Record<string, number>;
  /** Present when the character payload includes the live ScenePackage. */
  scene_package?: {
    description_facts?: string[];
    objects?: Array<{ object_id?: string; label?: string }>;
    ui_suggestions?: Array<{ interaction_id?: string; label?: string }>;
  } | null;
};

/**
 * MVP combat defeat: engine sets location to SAFE_RESPAWN (Whispering Cellar),
 * hp=1, in_combat=false; death_state remains "alive" (not fallen).
 */
export function isMvpCombatDefeatRecovery(state: CharacterSnapshot): boolean {
  return Boolean(
    !state.in_combat
    && state.hp === 1
    && /Whispering Cellar|Šeptající/i.test(state.location ?? ''),
  );
}

/** After defeat or low HP: heal at safe hub, travel to Sunken Corridor, verify min HP. */
export async function recoverForGhoulEncounter(
  request: APIRequestContext,
  token: string,
  characterId: string,
  minHp = 8,
): Promise<CharacterSnapshot> {
  let state = await fetchCharacterState(request, token, characterId);
  if ((state.hp ?? 1) <= 0) {
    await reviveIfFallen(request, token, characterId);
    state = await fetchCharacterState(request, token, characterId);
  }
  if (isMvpCombatDefeatRecovery(state) || (state.hp ?? 1) < minHp) {
    const safeHub = /Whispering Cellar|Shrine of the Forgotten|Goblin Market/i;
    if (safeHub.test(state.location ?? '')) {
      await postGameAction(request, token, characterId, 'long rest');
      state = await fetchCharacterState(request, token, characterId);
    }
  }
  if (!/Sunken Corridor|Potopená chodba|Potopen/i.test(state.location ?? '')) {
    await postGameAction(request, token, characterId, 'travel to The Sunken Corridor');
    state = await fetchCharacterState(request, token, characterId);
  }
  if (!/Sunken Corridor|Potopen/i.test(state.location ?? '')) {
    throw new Error(`Ghoul prep: expected Sunken Corridor, got ${state.location}`);
  }
  if ((state.hp ?? 0) < minHp) {
    await postGameAction(request, token, characterId, 'short rest');
    state = await fetchCharacterState(request, token, characterId);
  }
  expect(state.hp ?? 0).toBeGreaterThanOrEqual(minHp);
  return state;
}

export async function reviveIfFallen(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (isMvpCombatDefeatRecovery(state)) {
    await postGameAction(request, token, characterId, 'long rest');
    return;
  }
  if ((state.hp ?? 1) > 0) return;
  const response = await request.post(`${E2E_API_BASE}/characters/${characterId}/revive`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(response.ok()).toBeTruthy();
}

export async function postGameAction(
  request: APIRequestContext,
  token: string,
  characterId: string,
  action: string,
) {
  await postGameActionWithIdempotencyKey(request, token, characterId, action, randomUUID());
}

export async function postGameActionWithIdempotencyKey(
  request: APIRequestContext,
  token: string,
  characterId: string,
  action: string,
  idempotencyKey: string,
) {
  const response = await request.post(`${E2E_API_BASE}/characters/${characterId}/actions/stream`, {
    headers: {
      Authorization: `Bearer ${token}`,
      'Idempotency-Key': idempotencyKey,
    },
    data: { action },
    // Finite bound: a hung SSE body previously burned the full 15m chapter timeout with no error.
    timeout: 60_000,
  });
  expect(response.ok(), `stream action failed: ${action}`).toBeTruthy();
  await Promise.race([
    response.body(),
    new Promise<never>((_, reject) => {
      setTimeout(() => reject(new Error(`stream body timeout after headers: ${action}`)), 60_000);
    }),
  ]);
}

export async function waitForPlayerCombatTurn(
  request: APIRequestContext,
  token: string,
  characterId: string,
  timeoutMs = 60_000,
) {
  await expect.poll(async () => {
    await resolvePendingReactionForE2E(request, token, characterId);
    const state = await fetchCharacterState(request, token, characterId);
    if (reactionPending(state)) return false;
    return Boolean(state.in_combat) && state.combat_turn === 'player';
  }, { timeout: timeoutMs }).toBe(true);
}

/** Deterministic cellar goblin fight for E2E (requires e2e_hooks on API). */
export async function seedCellarGoblinCombat(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const response = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/cellar-goblin-combat`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(response.ok(), 'E2E cellar goblin combat seed failed').toBeTruthy();
  await waitForPlayerCombatTurn(request, token, characterId);
}

export async function seedBanditLedgerEvidence(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const response = await request.post(
    `${E2E_API_BASE}/characters/${characterId}/__e2e/bandit-ledger-evidence`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  expect(response.ok(), 'E2E bandit ledger evidence seed failed').toBeTruthy();
  const state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.bandit_shrine_evidence).toBeTruthy();
  expect(state.inventory?.some(item => /shrine goods ledger/i.test(item))).toBeTruthy();
  return state;
}

export async function startCellarCombat(
  request: APIRequestContext,
  token: string,
  characterId: string,
  foePhrase = 'goblin scout',
) {
  await resolvePendingReactionForE2E(request, token, characterId);
  await reviveIfFallen(request, token, characterId);
  let state = await fetchCharacterState(request, token, characterId);

  if (state.in_combat) {
    await leaveCombatIfNeeded(request, token, characterId, 60);
  }

  if (!/Cellar|sklep/i.test(state.location ?? '')) {
    await postGameAction(request, token, characterId, 'travel to The Whispering Cellar');
  }

  const wantSkeleton = /skeleton/i.test(foePhrase);
  if (wantSkeleton) {
  for (let attempt = 0; attempt < 16; attempt += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat && /skeleton/i.test(state.combatant?.name ?? '')) {
      break;
    }
    if (state.in_combat) {
      await leaveCombatIfNeeded(request, token, characterId, 50);
    }
    await postCombatAttack(request, token, characterId, 'skeleton');
  }
  state = await fetchCharacterState(request, token, characterId);
  expect(state.in_combat, 'Expected combat with an undead skeleton foe').toBeTruthy();
  expect(state.combatant?.name ?? '', 'Expected skeleton in encounter pool').toMatch(/skeleton/i);
  } else {
    for (let round = 0; round < 8; round += 1) {
      state = await fetchCharacterState(request, token, characterId);
      if (state.in_combat) break;
      await postCombatAttack(request, token, characterId, foePhrase);
    }
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, token, characterId);
      return Boolean(probe.in_combat);
    }, { timeout: 45_000 }).toBe(true);
  }

  await resolvePendingReactionForE2E(request, token, characterId);
  await waitForPlayerCombatTurn(request, token, characterId);
}

export async function fetchCharacterState(
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  const response = await request.get(`${E2E_API_BASE}/characters/${characterId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  await expect(response).toBeOK();
  return response.json() as Promise<CharacterSnapshot>;
}

export type JournalEventSnapshot = {
  id: number;
  action: string;
  result: string;
  created_at?: string;
  resolution?: Record<string, unknown> | null;
};

export async function fetchCharacterEvents(
  request: APIRequestContext,
  token: string,
  characterId: string,
  limit = 40,
): Promise<JournalEventSnapshot[]> {
  const response = await request.get(`${E2E_API_BASE}/characters/${characterId}/events?limit=${limit}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  await expect(response).toBeOK();
  return response.json() as Promise<JournalEventSnapshot[]>;
}

export async function fetchCharacterJournalText(
  request: APIRequestContext,
  token: string,
  characterId: string,
  limit = 8,
): Promise<string> {
  const rows = await fetchCharacterEvents(request, token, characterId, limit);
  return rows.map(row => row.result ?? '').join('\n');
}

export type ResolutionBeat = Record<string, unknown>;

function spellNameMatches(beat: ResolutionBeat, name: string): boolean {
  return String(beat.spell_name ?? '').toLowerCase() === name.toLowerCase();
}

/** Bell Warden phase II — authoritative Wis save beat (`ARCH-1.2` parity). */
export const BELL_CHORUS_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'saving_throw' && beat.source_id === 'bell_warden_bell_chorus'
);

/** Wizard cantrip floor — hero spell attack / damage with spell_name Fire Bolt. */
export const FIRE_BOLT_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.actor === 'hero'
  && (beat.kind === 'attack' || beat.kind === 'spell_damage')
  && spellNameMatches(beat, 'Fire Bolt')
);

/** Mage Armor concentration buff — spell_effect beat from engine. */
export const MAGE_ARMOR_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'spell_effect' && spellNameMatches(beat, 'Mage Armor')
);

/** Enemy swung at hero with a recorded target AC (Mage Armor / Shield proof). */
export const ENEMY_ATTACK_VS_AC_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'attack' && beat.actor === 'enemy' && Number(beat.target_ac) > 0
);

/** Vault hazard before captive fork. */
export const VAULT_FALLING_STONES_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'saving_throw' && beat.source_id === 'vault_falling_stones'
);

/** Any Dexterity saving throw on persisted combat/exploration beats. */
export const DEX_SAVING_THROW_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'saving_throw' && String(beat.ability ?? '').toLowerCase() === 'dexterity'
);

/** Fighter Second Wind — healing beat from class feature resolver. */
export const SECOND_WIND_HEALING_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  (beat.kind === 'healing' && beat.source === 'second_wind')
  || beat.kind === 'second_wind'
);

/** Hero disengage — no opportunity attack when movement is legal. */
export const HERO_DISENGAGE_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'disengage' && beat.actor === 'hero'
);

/** Burning Hands (and similar) — spell save damage beats on the monster turn. */
export const BURNING_HANDS_SAVE_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  spellNameMatches(beat, 'Burning Hands')
  && (beat.kind === 'spell_damage' || beat.kind === 'saving_throw')
);

/** Bandit camp / Open Intent social skill challenges that gate shrine evidence. */
export const BANDIT_SOCIAL_SKILL_SUCCESS_BEAT = (beat: ResolutionBeat): boolean => (
  beat.kind === 'check'
  && beat.success === true
  && /^(persuasion|stealth|intimidation|deception)$/i.test(String(beat.skill ?? ''))
);

export function skillChallengeBeatMatch(challengeId: string) {
  return (beat: ResolutionBeat): boolean => (
    beat.kind === 'check' && beat.challenge_id === challengeId
  );
}

/** Bandit camp stealth sentries — `CHALLENGE_STEALTH` on success path. */
export const BANDIT_CAMP_STEALTH_BEAT_MATCH = skillChallengeBeatMatch('bandit_camp_stealth');

/** Bandit camp captain social bluff — `bandit_camp_social` Intimidation/Deception check. */
export const BANDIT_CAMP_SOCIAL_BEAT_MATCH = skillChallengeBeatMatch('bandit_camp_social');

/** Inflict Wounds melee spell attack roll beat. */
export const INFlict_WOUNDS_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  spellNameMatches(beat, 'Inflict Wounds')
  && (beat.kind === 'attack' || beat.kind === 'spell_damage' || beat.kind === 'damage')
);

/** River chain secure / similar Athletics skill checks on exploration beats. */
export const HERO_ATHLETICS_CHECK_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'check' && String(beat.skill ?? '').toLowerCase() === 'athletics'
);

/** Sunken Corridor waterway stalker — Dex hazard save or Perception light path. */
export const CORRIDOR_STALKER_OUTCOME_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  skillChallengeBeatMatch('corridor_stalker_light')(beat)
  || (beat.kind === 'saving_throw' && beat.source_id === 'corridor_waterway_stalker')
);

/** Forgotten Crypt relic skill challenge failure (success may flag-only). */
export const CRYPT_RELIC_SKILL_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  skillChallengeBeatMatch('crypt_echo_relic')(beat)
);

/** Failed combat flee — Dex check recorded on `kind: flee` beats. */
export const HERO_FLEE_FAILED_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'flee' && beat.actor === 'hero' && beat.success === false
);

/** Healing potion consumption (generic hero healing, not Second Wind). */
export const POTION_HEALING_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'healing'
  && beat.actor === 'hero'
  && beat.source !== 'second_wind'
  && Number(beat.healing ?? 0) > 0
);

export function spellEffectBeatMatch(spellName: string) {
  return (beat: ResolutionBeat): boolean => (
    beat.kind === 'spell_effect' && spellNameMatches(beat, spellName)
  );
}

/** Concentration buffs and similar — Bless, Shield of Faith, … */
export const BLESS_SPELL_EFFECT_BEAT_MATCH = spellEffectBeatMatch('Bless');

/** Cantrip / spell saves — Sacred Flame Dex save damage path. */
export const SACRED_FLAME_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  spellNameMatches(beat, 'Sacred Flame')
  && (beat.kind === 'spell_damage' || beat.kind === 'saving_throw' || beat.kind === 'attack')
);

/** Rogue Cunning Action disengage (bonus action). */
export const ROGUE_BONUS_DISENGAGE_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'disengage' && beat.actor === 'hero' && beat.bonus_action === true
);

/** Combat reposition / step back — `beat_movement` from engine. */
export const HERO_MOVEMENT_BEAT_MATCH = (beat: ResolutionBeat): boolean => (
  beat.kind === 'movement' && beat.actor === 'hero'
);

export function flattenResolutionBeats(events: JournalEventSnapshot[]): ResolutionBeat[] {
  return events.flatMap((event) => {
    const beats = (event.resolution as { beats?: ResolutionBeat[] } | undefined)?.beats;
    return Array.isArray(beats) ? beats : [];
  });
}

/** Authoritative journal proof — persisted `resolution.beats`, not DOM regex alone. */
export function journalHasResolutionBeat(
  events: JournalEventSnapshot[],
  match: (beat: ResolutionBeat) => boolean,
): boolean {
  for (const event of events) {
    const beats = (event.resolution as { beats?: ResolutionBeat[] } | undefined)?.beats;
    if (!Array.isArray(beats)) continue;
    if (beats.some(match)) return true;
  }
  return false;
}

export async function waitForJournalResolutionBeat(
  request: APIRequestContext,
  token: string,
  characterId: string,
  match: (beat: ResolutionBeat) => boolean,
  timeoutMs = 90_000,
): Promise<void> {
  await expect.poll(async () => {
    const events = await fetchCharacterEvents(request, token, characterId, 200);
    return journalHasResolutionBeat(events, match);
  }, { timeout: timeoutMs, intervals: [250, 500, 1000] }).toBe(true);
}

/** After Sprint 25 economy, lone Action leaves player turn open when Bonus remains — close it like the UI. */
export async function closeCombatTurnIfStalled(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await resolvePendingReactionForE2E(request, token, characterId);
  const state = await fetchCharacterState(request, token, characterId);
  if (
    state.in_combat
    && state.combat_turn === 'player'
    && state.combat_flags?.action_used
    && !state.combat_flags?.bonus_action_used
  ) {
    await postGameAction(request, token, characterId, 'end turn');
  }
}

export async function waitForQuestFlag(
  request: APIRequestContext,
  token: string,
  characterId: string,
  flag: string,
  expected = true,
  timeoutMs = 60_000,
) {
  await expect.poll(async () => {
    const state = await fetchCharacterState(request, token, characterId);
    return Boolean(state.quest_flags?.[flag]) === expected;
  }, { timeout: timeoutMs, intervals: [250, 500, 1000] }).toBe(true);
}

/** Match engine location names in snapshots (EN labels from API). */
const LOCATION_WAIT: Record<string, RegExp> = {
  'The Whispering Cellar': /Whispering Cellar|Šeptající sklepení/i,
  'The Sunken Corridor': /Sunken Corridor|Potopená chodba/i,
  'The Shrine of the Forgotten': /Shrine of the Forgotten|Chrám zapomenutých/i,
  'The Goblin Market': /Goblin Market|Gobliní tržiště/i,
  'The Vault of Echoes': /Vault of Echoes|Krypt echa/i,
  'The Forgotten Crypt': /Forgotten Crypt|Zapomenutá krypta/i,
  'The Bandit Camp': /Bandit Camp|Tábor banditů/i,
  'The Underground River': /Underground River|Podzemní řeka/i,
  'The Soft Ledger Cut': /Soft Ledger|Ledger Cut|Měkký výřez/i,
};

const TRAVEL_DENIED = /That route is not open|cannot find a known route|path is still sealed/i;

function formatTravelFailure(
  currentLocation: string,
  destination: string,
  engineEvents: string,
) {
  const routes =
    engineEvents.match(/Nearby destinations:\s*([^.]+)/i)?.[1]?.trim()
    ?? '(see engine response — no route list in journal)';
  return [
    `E2E travel failed: requested "${destination}".`,
    `Current location: "${currentLocation}".`,
    `Engine response/events:\n${engineEvents || '(empty journal)'}`,
    `Connected routes (from denial text): ${routes}`,
  ].join('\n');
}

export async function travelToLocation(
  request: APIRequestContext,
  token: string,
  characterId: string,
  destination: string,
) {
  const pattern = LOCATION_WAIT[destination];
  expect(pattern, `Unknown E2E travel destination: ${destination}`).toBeTruthy();
  await resolvePendingReactionForE2E(request, token, characterId);
  await leaveCombatIfNeeded(request, token, characterId, 40);
  await postGameAction(request, token, characterId, `travel to ${destination}`);

  const deadline = Date.now() + 30_000;
  while (Date.now() < deadline) {
    const probe = await fetchCharacterState(request, token, characterId);
    const locationLabel = probe.location ?? '(unknown)';
    if (pattern!.test(locationLabel)) {
      return;
    }
    const journal = await fetchCharacterJournalText(request, token, characterId, 6);
    if (TRAVEL_DENIED.test(journal)) {
      expect(false, formatTravelFailure(locationLabel, destination, journal)).toBe(true);
    }
    await new Promise(resolve => setTimeout(resolve, 100));
  }

  const final = await fetchCharacterState(request, token, characterId);
  const finalJournal = await fetchCharacterJournalText(request, token, characterId, 6);
  expect(
    pattern!.test(final.location ?? ''),
    formatTravelFailure(final.location ?? '(unknown)', destination, finalJournal),
  ).toBe(true);
}

/**
 * Legal chapter-one edges from the Whispering Cellar hub toward Goblin Market
 * (mirrors `app/engine/locations.py` — one explicit hop at a time).
 */
export async function travelChapterOneRouteToGoblinMarket(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await travelTowardGoblinMarket(request, token, characterId);
  const state = await fetchCharacterState(request, token, characterId);
  expect(
    state.location ?? '',
    `Expected Goblin Market after chapter-one route; at "${state.location ?? '(unknown)'}"`,
  ).toMatch(LOCATION_WAIT['The Goblin Market']!);
}

/** Chapter One bell arc — same stream actions a player uses (no test endpoints). */
export async function completeBellQuestViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.quest_flags?.bell_quest_complete) {
    return state;
  }

  if (!state.quest_flags?.disc_clue_sunken_corridor) {
    if (!LOCATION_WAIT['The Sunken Corridor']!.test(state.location)) {
      await travelToLocation(request, token, characterId, 'The Sunken Corridor');
    }
    await postGameAction(request, token, characterId, 'inspect the brass token in the silt');
    state = await fetchCharacterState(request, token, characterId);
    expect(state.quest_flags?.disc_clue_sunken_corridor, 'The corridor token must be discovered through play').toBe(true);
  }

  if (!LOCATION_WAIT['The Shrine of the Forgotten']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  }

  if (!state.quest_flags?.bell_quest_accepted) {
    await postGameAction(request, token, characterId, 'talk to Caldus about the shrine bell');
    await waitForQuestFlag(request, token, characterId, 'bell_quest_accepted');
  }

  state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.bell_acquired) {
    await travelToLocation(request, token, characterId, 'The Goblin Market');
    if (!state.quest_flags?.corridor_brass_moon_pressed_on_nib) {
      await postGameAction(request, token, characterId, 'confront Nib with the broken-moon brass token');
    }
    await postGameAction(request, token, characterId, 'ask Nib about the shrine bell');
    await waitForQuestFlag(request, token, characterId, 'bell_acquired');
  }

  state = await fetchCharacterState(request, token, characterId);
  if (!state.quest_flags?.bell_quest_complete) {
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
    await postGameAction(request, token, characterId, 'return the shrine bell to Caldus');
    await waitForQuestFlag(request, token, characterId, 'bell_quest_complete');
  }

  return fetchCharacterState(request, token, characterId);
}

/** After bell return, Caldus reveals the vault route (`vault_unlocked`). */
export async function unlockVaultViaCaldusAfterBell(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.quest_flags?.vault_unlocked) {
    return state;
  }
  expect(state.quest_flags?.bell_quest_complete, 'Bell quest must finish before vault unlock').toBe(true);
  if (!LOCATION_WAIT['The Shrine of the Forgotten']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  }
  await postGameAction(request, token, characterId, 'talk to Caldus about the shrine bell');
  await waitForQuestFlag(request, token, characterId, 'vault_unlocked');
  return fetchCharacterState(request, token, characterId);
}

const CRYPT_RELIC_GOLD_GP = 15;
const CRYPT_RELIC_XP = 10;
const ECHO_SHARD_ITEM = 'Echo shard';
/** Keep in sync with `app/engine/chapter_one_progression.py` and `ruleset_v1.MAX_MVP_LEVEL`. */
const CRYPT_RELIC_XP_PER_LEVEL = 100;
const CRYPT_RELIC_MAX_MVP_LEVEL = 5;

type XpProgressSnapshot = { level: number; xp: number };

type CryptRelicRewardBaseline = {
  gold: number;
  shardCount: number;
  /** Captured immediately before the investigate that awards the relic (after any shadow fight). */
  xpBeforeRelic: XpProgressSnapshot;
};

function cryptRelicXpProgressEarned(before: XpProgressSnapshot, after: XpProgressSnapshot): number {
  return (
    (after.level - before.level) * CRYPT_RELIC_XP_PER_LEVEL
    + (after.xp ?? 0)
    - (before.xp ?? 0)
  );
}

async function assertCryptRelicRewards(
  request: APIRequestContext,
  token: string,
  characterId: string,
  baseline: CryptRelicRewardBaseline,
) {
  const state = await fetchCharacterState(request, token, characterId);
  expect(state.quest_flags?.crypt_relic_claimed, 'crypt_relic_claimed').toBeTruthy();
  expect(state.quest_flags?.crypt_sarcophagus_inspected, 'inspect step').toBeTruthy();
  const gold = state.gold ?? 0;
  const shards = (state.inventory ?? []).filter((item) => item === ECHO_SHARD_ITEM).length;
  expect(gold - baseline.gold, 'Crypt grants 15 gp').toBe(CRYPT_RELIC_GOLD_GP);
  expect(shards - baseline.shardCount, 'Crypt grants one Echo shard').toBe(1);

  const afterXp: XpProgressSnapshot = {
    level: state.level ?? 1,
    xp: state.xp ?? 0,
  };
  const earnedXp = cryptRelicXpProgressEarned(baseline.xpBeforeRelic, afterXp);
  if (baseline.xpBeforeRelic.level >= CRYPT_RELIC_MAX_MVP_LEVEL) {
    expect(earnedXp, 'At MVP level cap crypt relic adds no XP').toBe(0);
  } else {
    expect(earnedXp, 'Crypt grants 10 XP (level-up adjusted)').toBe(CRYPT_RELIC_XP);
  }

  const goldAfterClaim = gold;
  const levelAfterClaim = afterXp.level;
  const xpAfterClaim = afterXp.xp;
  const shardAfterClaim = shards;
  await postGameAction(request, token, characterId, 'investigate the relic');
  const afterRepeat = await fetchCharacterState(request, token, characterId);
  expect(afterRepeat.gold ?? 0, 'Relic payout is one-time (gold)').toBe(goldAfterClaim);
  expect(afterRepeat.level ?? 1, 'Relic payout is one-time (level)').toBe(levelAfterClaim);
  expect(afterRepeat.xp ?? 0, 'Relic payout is one-time (xp)').toBe(xpAfterClaim);
  const repeatShards = (afterRepeat.inventory ?? []).filter((item) => item === ECHO_SHARD_ITEM).length;
  expect(repeatShards, 'Relic payout is one-time (shard)').toBe(shardAfterClaim);
  return state;
}

async function finishCryptRelicClaim(
  request: APIRequestContext,
  token: string,
  characterId: string,
  baseline: CryptRelicRewardBaseline,
) {
  await assertCryptRelicRewards(request, token, characterId, baseline);
  await leaveCombatIfNeeded(request, token, characterId, 40);
  return fetchCharacterState(request, token, characterId);
}

function isCryptEchoShadowEncounter(state: CharacterSnapshot): boolean {
  if (state.quest_flags?.crypt_relic_claimed) {
    return false;
  }
  if (/shadow/i.test(state.combatant?.name ?? '')) {
    return true;
  }
  return Boolean(state.in_combat && state.quest_flags?.crypt_echo_shadow_spawned);
}

/** Legal chapter-one hops toward the Forgotten Crypt (no single-hop from Shrine/Cellar). */
export async function travelTowardForgottenCrypt(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location ?? '')) {
    return;
  }
  await leaveCombatIfNeeded(request, token, characterId, 40);
  state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location ?? '')) {
    return;
  }
  if (LOCATION_WAIT['The Whispering Cellar']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  } else if (LOCATION_WAIT['The Goblin Market']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  } else if (LOCATION_WAIT['The Bandit Camp']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Goblin Market');
    await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
  }
  state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location ?? '')) {
    return;
  }
  if (LOCATION_WAIT['The Shrine of the Forgotten']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  }
  state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location ?? '')) {
    return;
  }
  if (LOCATION_WAIT['The Vault of Echoes']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
    return;
  }
  if (LOCATION_WAIT['The Sunken Corridor']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Underground River');
    await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
    return;
  }
  if (LOCATION_WAIT['The Underground River']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
    return;
  }
  await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
}

async function ensureForgottenCryptForRelic(
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  let state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location ?? '')) {
    return state;
  }
  await travelTowardForgottenCrypt(request, token, characterId);
  return fetchCharacterState(request, token, characterId);
}

/** Inspect → skill → optional single shadow → 10 XP, 15 gp, one Echo shard (`CRYPT_RELIC_GOLD_GP`). */
export async function claimCryptRelicViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.quest_flags?.crypt_relic_claimed) {
    return state;
  }

  const baseline: CryptRelicRewardBaseline = {
    gold: state.gold ?? 0,
    shardCount: (state.inventory ?? []).filter((item) => item === ECHO_SHARD_ITEM).length,
    xpBeforeRelic: { level: state.level ?? 1, xp: state.xp ?? 0 },
  };

  if (!LOCATION_WAIT['The Forgotten Crypt']!.test(state.location)) {
    if (!LOCATION_WAIT['The Underground River']!.test(state.location)) {
      if (!LOCATION_WAIT['The Sunken Corridor']!.test(state.location)) {
        if (LOCATION_WAIT['The Goblin Market']!.test(state.location)) {
          await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
        } else if (LOCATION_WAIT['The Shrine of the Forgotten']!.test(state.location)) {
          /* already adjacent to Sunken */
        } else if (LOCATION_WAIT['The Bandit Camp']!.test(state.location)) {
          await travelToLocation(request, token, characterId, 'The Goblin Market');
          await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
        } else if (LOCATION_WAIT['The Whispering Cellar']!.test(state.location)) {
          /* Cellar → Sunken only */
        } else if (LOCATION_WAIT['The Vault of Echoes']!.test(state.location)) {
          await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
          state = await fetchCharacterState(request, token, characterId);
          if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location)) {
            await postGameAction(request, token, characterId, 'inspect the cracked sarcophagus');
            let short = await fetchCharacterState(request, token, characterId);
            expect(short.quest_flags?.crypt_sarcophagus_inspected).toBeTruthy();
            const xpBefore = await fetchCharacterState(request, token, characterId);
            baseline.xpBeforeRelic = { level: xpBefore.level ?? 1, xp: xpBefore.xp ?? 0 };
            await postGameAction(request, token, characterId, 'investigate the relic');
            await waitForQuestFlag(request, token, characterId, 'crypt_relic_claimed');
            return finishCryptRelicClaim(request, token, characterId, baseline);
          }
        }
        await travelToLocation(request, token, characterId, 'The Sunken Corridor');
      }
      await travelToLocation(request, token, characterId, 'The Underground River');
    }
    await travelToLocation(request, token, characterId, 'The Forgotten Crypt');
  }

  await postGameAction(request, token, characterId, 'inspect the cracked sarcophagus');
  let shadowFights = 0;
  const MAX_CRYPT_STEPS = 24;
  for (let i = 0; i < MAX_CRYPT_STEPS; i += 1) {
    const mid = await fetchCharacterState(request, token, characterId);
    expect(mid.quest_flags?.crypt_sarcophagus_inspected, 'inspect before skill').toBeTruthy();
    if (mid.quest_flags?.crypt_relic_claimed) {
      return finishCryptRelicClaim(request, token, characterId, baseline);
    }
    if (mid.in_combat) {
      if (!isCryptEchoShadowEncounter(mid)) {
        await leaveCombatIfNeeded(request, token, characterId, 40);
        await ensureForgottenCryptForRelic(request, token, characterId);
        continue;
      }
      shadowFights += 1;
      expect(
        shadowFights,
        'At most one crypt echo shadow encounter before claim',
      ).toBeLessThanOrEqual(1);
      const foe = mid.combatant?.name ?? 'Shadow';
      await postCombatAttack(request, token, characterId, foe);
      let post = await fetchCharacterState(request, token, characterId);
      for (let guard = 0; guard < 40 && post.in_combat; guard += 1) {
        await postCombatAttack(request, token, characterId, post.combatant?.name ?? foe);
        post = await fetchCharacterState(request, token, characterId);
      }
      expect(post.in_combat, 'Shadow encounter should resolve').toBeFalsy();
      await ensureForgottenCryptForRelic(request, token, characterId);
      continue;
    }
    baseline.xpBeforeRelic = { level: mid.level ?? 1, xp: mid.xp ?? 0 };
    await postGameAction(request, token, characterId, 'investigate the relic');
    const afterInvestigate = await fetchCharacterState(request, token, characterId);
    if (afterInvestigate.quest_flags?.crypt_relic_claimed) {
      return finishCryptRelicClaim(request, token, characterId, baseline);
    }
  }
  await waitForQuestFlag(request, token, characterId, 'crypt_relic_claimed');
  return finishCryptRelicClaim(request, token, characterId, baseline);
}

async function travelTowardGoblinMarket(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (LOCATION_WAIT['The Goblin Market']!.test(state.location)) {
    return;
  }
  if (LOCATION_WAIT['The Forgotten Crypt']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Underground River');
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  } else if (LOCATION_WAIT['The Underground River']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  } else if (LOCATION_WAIT['The Vault of Echoes']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  } else if (LOCATION_WAIT['The Bandit Camp']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Goblin Market');
    return;
  } else if (LOCATION_WAIT['The Whispering Cellar']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
  }
  state = await fetchCharacterState(request, token, characterId);
  if (!LOCATION_WAIT['The Shrine of the Forgotten']!.test(state.location)) {
    if (LOCATION_WAIT['The Sunken Corridor']!.test(state.location)) {
      await travelToLocation(request, token, characterId, 'The Shrine of the Forgotten');
    }
  }
  if (!LOCATION_WAIT['The Goblin Market']!.test(state.location)) {
    await travelToLocation(request, token, characterId, 'The Goblin Market');
  }
}

/** +20 gp shrine evidence at Bandit Camp (stealth, social, or captain combat). */
export async function earnBanditEvidenceViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (state.quest_flags?.bandit_shrine_evidence) {
    return state;
  }

  if (!LOCATION_WAIT['The Bandit Camp']!.test(state.location)) {
    await leaveCombatIfNeeded(request, token, characterId, 40);
    await travelTowardGoblinMarket(request, token, characterId);
    await travelToLocation(request, token, characterId, 'The Bandit Camp');
  }

  await postGameAction(request, token, characterId, 'inspect the bounty notice');

  for (let step = 0; step < 48; step += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.bandit_shrine_evidence) {
      return state;
    }
    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
      await travelToLocation(request, token, characterId, 'The Bandit Camp');
      continue;
    }

    if (state.in_combat) {
      await postCombatAttack(request, token, characterId, state.combatant?.name ?? 'bandit captain');
      continue;
    }

    const flags = state.quest_flags ?? {};
    if (!flags.bandit_stealth_challenge_done) {
      await postGameAction(request, token, characterId, 'sneak past the bandit sentries');
    } else if (!flags.bandit_social_challenge_done) {
      await postGameAction(request, token, characterId, 'bluff the bandit captain');
    } else if (step % 4 === 3) {
      await postGameAction(request, token, characterId, 'explore');
    } else {
      await postCombatAttack(request, token, characterId, 'bandit captain');
    }
  }

  return fetchCharacterState(request, token, characterId);
}

/**
 * Deterministic Chapter One shop budget (Folk Hero Fighter ≈10 gp start):
 * bell return +10, crypt relic +15, bandit evidence +20 → ≥45 gp healing potion (engine authority).
 */
/** Optional top-up: engine 1d4 scavenge on explore d6=3 (one-time per location). */
export async function scavengeExplorationGoldUntil(
  request: APIRequestContext,
  token: string,
  characterId: string,
  minGoldGp: number,
  maxExplores: number,
) {
  let state = await fetchCharacterState(request, token, characterId);
  await leaveCombatIfNeeded(request, token, characterId);
  for (let attempt = 0; attempt < maxExplores && (state.gold ?? 0) < minGoldGp; attempt += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
    }
    if (state.in_combat) {
      const foe = state.combatant?.name ?? 'goblin';
      await postCombatAttack(request, token, characterId, foe);
    } else {
      await postGameAction(request, token, characterId, 'explore');
    }
    state = await fetchCharacterState(request, token, characterId);
  }
  return state;
}

export async function leaveCombatIfNeeded(
  request: APIRequestContext,
  token: string,
  characterId: string,
  maxRounds = 80,
) {
  for (let round = 0; round < maxRounds; round += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (!state.in_combat) {
      return state;
    }
    if (state.combatant?.name) {
      await postCombatAttack(request, token, characterId, state.combatant.name);
    } else {
      await postGameAction(request, token, characterId, 'defend');
      await closeCombatTurnIfStalled(request, token, characterId);
    }
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.in_combat, 'Expected to leave combat before UI reload').toBeFalsy();
  return final;
}

/** Engine refuses potions at full HP — explore/defend until wounded (real combat rolls). */
export async function ensureHpBelowMaxForPotionUse(
  request: APIRequestContext,
  token: string,
  characterId: string,
  maxRounds = 40,
) {
  let state = await fetchCharacterState(request, token, characterId);
  const maxHp = state.max_hp ?? 12;
  if ((state.hp ?? maxHp) < maxHp) {
    return state;
  }
  for (let round = 0; round < maxRounds; round += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 0) < maxHp) {
      return state;
    }
    if (state.in_combat) {
      await postGameAction(request, token, characterId, 'defend');
      await closeCombatTurnIfStalled(request, token, characterId);
      continue;
    }
    await postGameAction(request, token, characterId, 'explore');
  }
  state = await fetchCharacterState(request, token, characterId);
  expect((state.hp ?? 0), 'Expected damage from explore/combat before potion use').toBeLessThan(maxHp);
  return state;
}

/** Damage until HP is strictly below half max (Preserve Life SRD cap requires room under half). */
export async function ensureHpBelowHalfMax(
  request: APIRequestContext,
  token: string,
  characterId: string,
  maxRounds = 48,
) {
  let state = await fetchCharacterState(request, token, characterId);
  for (let round = 0; round < maxRounds; round += 1) {
    state = await fetchCharacterState(request, token, characterId);
    const maxHp = state.max_hp ?? 12;
    const halfCap = Math.max(1, Math.floor(maxHp / 2));
    if ((state.hp ?? maxHp) < halfCap) {
      return state;
    }
    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
      continue;
    }
    if (state.in_combat) {
      await resolvePendingReactionForE2E(request, token, characterId);
      await postGameAction(request, token, characterId, 'defend');
      await closeCombatTurnIfStalled(request, token, characterId);
      continue;
    }
    await startCellarCombat(request, token, characterId);
  }
  state = await fetchCharacterState(request, token, characterId);
  const maxHp = state.max_hp ?? 12;
  const halfCap = Math.max(1, Math.floor(maxHp / 2));
  expect((state.hp ?? maxHp), `Expected HP below half max (${halfCap})`).toBeLessThan(halfCap);
  return state;
}

export async function earnChapterOneShopGold(
  request: APIRequestContext,
  token: string,
  characterId: string,
  minGoldGp: number,
) {
  let state = await completeBellQuestViaEngine(request, token, characterId);
  state = await unlockVaultViaCaldusAfterBell(request, token, characterId);

  if ((state.gold ?? 0) < minGoldGp && !state.quest_flags?.crypt_relic_claimed) {
    state = await claimCryptRelicViaEngine(request, token, characterId);
  }
  state = await fetchCharacterState(request, token, characterId);
  if ((state.gold ?? 0) < minGoldGp && !state.quest_flags?.bandit_shrine_evidence) {
    state = await earnBanditEvidenceViaEngine(request, token, characterId);
  }

  state = await fetchCharacterState(request, token, characterId);
  if ((state.gold ?? 0) < minGoldGp) {
    state = await scavengeExplorationGoldUntil(
      request,
      token,
      characterId,
      minGoldGp,
      72,
    );
  }

  state = await fetchCharacterState(request, token, characterId);
  expect(
    state.gold ?? 0,
    `Need ${minGoldGp} gp (bell +10, crypt +15, bandit +20, optional 1d4 scavenge); have ${state.gold ?? 0}`,
  ).toBeGreaterThanOrEqual(minGoldGp);
  return state;
}

/** Matches EN label and CS `Dobrodružný deník` (also legacy no-diacritic / word-order variants). */
// i18n may use ASCII "Dobrodruzny deník" or diacritic "Dobrodružný deník".
const ADVENTURE_JOURNAL = /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;
const ADVENTURE_TAB = /^Adventure$|^Hra$|^Dobrodružství$/i;

/**
 * Location title after Play redesign: world-stage h1 on adventure,
 * combat HUD badge while fighting. Prefer over banner / .adventure-scene-place.
 */
export function playLocationHeading(page: Page, name?: RegExp | string) {
  const world = page.getByTestId('play-world-location');
  const combatBadge = page.locator('h1.play-location-badge, #play-combat-title');
  const any = world.or(combatBadge);
  return name ? any.filter({ hasText: name }).first() : any.first();
}

/** Empty-DM first visit hides the journal; world stage + composer still mean Play is mounted. */
export async function adventurePlaySurfaceVisible(page: Page): Promise<boolean> {
  if (await page.getByTestId('combat-fantasy-screen').isVisible().catch(() => false)) return true;
  if (await page.getByTestId('play-world-stage').isVisible().catch(() => false)) return true;
  if (await page.getByTestId('play-story-peek').isVisible().catch(() => false)) return true;
  if (await page.getByRole('log', { name: ADVENTURE_JOURNAL }).isVisible().catch(() => false)) return true;
  const adventureScreen = page.locator('section.game-screen.adventure-screen');
  if (await adventureScreen.isVisible().catch(() => false)) {
    const input = page.locator('#adventure-action-input');
    if (await input.isEnabled().catch(() => false)) return true;
  }
  return false;
}

/** Scene-dominant first visit hides empty journal log; world stage + peek still mean Play resumed. */
export async function expectAdventurePlaySurface(page: Page, timeout = 60_000) {
  await expect
    .poll(async () => adventurePlaySurfaceVisible(page), { timeout })
    .toBe(true);
}

/** Open scene-dominant situation card (FRONTEND_LAYOUT_SPEC compact toggle labels). */
export async function expandAdventureSceneContext(page: Page) {
  const scene = page.getByTestId('adventure-scene-context');
  await expect(scene).toBeVisible({ timeout: 15_000 });
  const toggle = scene.getByRole('button', {
    name: /Scene details|Detaily scény|Details|Detaily|Show scene|Zobrazit scénu|Hide details|Skrýt detaily/i,
  });
  if (await toggle.first().isVisible().catch(() => false)) {
    const sceneToggle = toggle.first();
    const expanded = await sceneToggle.getAttribute('aria-expanded');
    if (expanded !== 'true') {
      await sceneToggle.click();
    }
    await expect(sceneToggle, 'Scene details must open from a real player click').toHaveAttribute('aria-expanded', 'true');
  }
}

async function adventureComposerInputVisible(page: Page): Promise<boolean> {
  const input = page.getByRole('textbox', { name: /your action|tvoje akce/i });
  return input.isVisible().catch(() => false);
}

export async function ensureAdventureScreen(page: Page) {
  if (await adventureComposerInputVisible(page)) {
    await waitForAdventureComposerReady(page);
    return;
  }
  const continueBtn = page.getByRole('button', {
    name: /Continue adventure|Pokračovat v dobrodružství/i,
  });
  if (await continueBtn.first().isVisible().catch(() => false)) {
    await continueBtn.first().click();
    await expect
      .poll(async () => adventureComposerInputVisible(page), { timeout: 15_000 })
      .toBe(true);
    await waitForAdventureComposerReady(page);
    return;
  }
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: ADVENTURE_TAB }).click();
  await expect
    .poll(async () => adventureComposerInputVisible(page), { timeout: 15_000 })
    .toBe(true);
  await waitForAdventureComposerReady(page);
}

export async function waitForActionRound(page: Page) {
  await ensureAdventureScreen(page);
  const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
  await expect(journal).toBeVisible({ timeout: 45_000 });
  await expect(page.locator('button.composer-send[aria-busy="true"]')).toHaveCount(0, { timeout: 45_000 });
  await expect(journal.locator('.journal-action').last()).toBeVisible({ timeout: 45_000 });
}

export async function clickQuestChip(page: Page, pattern: RegExp) {
  await resolveAbilityChoiceIfPresent(page);
  await ensureAdventureScreen(page);
  const row = page.locator('.suggested-actions-row button');
  await expect(row.first()).toBeVisible({ timeout: 20_000 });
  const count = await row.count();
  let bestIndex = -1;
  let bestScore = -1;
  for (let index = 0; index < count; index += 1) {
    const button = row.nth(index);
    const text = ((await button.textContent()) ?? '').trim();
    const action = ((await button.getAttribute('data-action')) ?? '').trim();
    const interactionId = ((await button.getAttribute('data-interaction-id')) ?? '').trim();
    if (!pattern.test(text) && !pattern.test(action) && !pattern.test(interactionId)) {
      continue;
    }
    // Prefer quest-travel / *_bell / return / ask-nib style ids over generic speak chips.
    // Label length alone wrongly preferred "Speak with Caldus" over "Talk to Caldus".
    let score = text.length;
    if (/quest-travel|caldus_bell|return_bell|ask_nib|talk_caldus_vault/i.test(interactionId)) score += 1000;
    if (/about the (shrine )?bell|return the|ask nib|vault of echoes/i.test(action)) score += 500;
    if (/speak_caldus/i.test(interactionId) || /^talk to caldus$/i.test(action)) score -= 400;
    if (score > bestScore) {
      bestScore = score;
      bestIndex = index;
    }
  }
  expect(bestIndex, `No suggested action matched ${pattern}`).toBeGreaterThanOrEqual(0);
  const streamDone = playStreamResponse(page);
  await row.nth(bestIndex).click();
  await streamDone;
  const combatDeck = page.getByRole('group', { name: COMBAT_DECK });
  if (await combatDeck.isVisible().catch(() => false)) {
    // Stream 200 already proves the action landed — avoid the 120s aria-busy budget.
    const screen = page.locator('section.game-screen, section.combat-screen').first();
    await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 20_000 });
    return;
  }
  await waitForActionRound(page);
}

export async function mapTravelTo(page: Page, place: RegExp) {
  const map = page.getByTestId('map-fantasy-screen');
  const destination = page.getByRole('button', { name: place }).first();
  await expect(destination).toBeVisible({ timeout: 45_000 });
  const streamDone = playStreamResponse(page);
  await destination.click();

  // Adjacent legal hops travel on one map tap — no separate confirm sheet.
  const mapDismissed =
    (await map.count()) === 0
    || (await map.isHidden({ timeout: 15_000 }).catch(() => false));
  if (mapDismissed) {
    await streamDone;
    await waitForActionRound(page);
    return;
  }

  const setOut = page.getByRole('button', { name: /Set out|Vydat se|Vyrazit/i });
  const nextStop = page.getByRole('button', { name: /Next stop|Další zastávka/i });
  for (let leg = 0; leg < 4; leg += 1) {
    if (await setOut.isVisible({ timeout: 2_000 }).catch(() => false)) break;
    if (await nextStop.isVisible({ timeout: 1_000 }).catch(() => false)) {
      await nextStop.click();
      continue;
    }
    break;
  }

  await expect(setOut).toBeVisible({ timeout: 45_000 });
  await setOut.click();
  await streamDone;
  await waitForActionRound(page);
}

/** Map hops after vault unlock (Vault of Echoes → Bell Warden's Pit). */
export async function travelToBellWardenPitViaMap(page: Page) {
  await openMap(page);
  const vaultBtn = page.getByRole('button', { name: /Vault of Echoes|Krypt echa/i }).first();
  if (await vaultBtn.isVisible().catch(() => false)) {
    await mapTravelTo(page, /Vault of Echoes|Krypt echa/i);
    await openMap(page);
  }
  await mapTravelTo(page, /Bell Warden|Jáma strážce|Pit/i);
  await backToAdventure(page);
}

export async function openMap(page: Page) {
  // Level-up / victory overlays sit above Main nav and swallow Map hops.
  const overlay = page.locator('.turn-moment-overlay');
  if (await overlay.first().isVisible().catch(() => false)) {
    const continueBtn = overlay.getByRole('button', {
      name: /Continue adventure|Pokračovat v dobrodružství|Continue|Pokračovat/i,
    });
    if (await continueBtn.first().isVisible().catch(() => false)) {
      await continueBtn.first().click();
    } else {
      await page.keyboard.press('Escape');
    }
    await expect(overlay).toHaveCount(0, { timeout: 15_000 });
  }
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  await nav.getByRole('button', { name: /^More$|^Více$/i }).click();
  await page.getByRole('button', { name: /Map|Mapa/i }).click();
  await expect(page.getByRole('heading', { name: /^Map$|^Mapa$/i })).toBeVisible({ timeout: 15_000 });
}

/** Fail when map destination hit targets overlap in an actual mobile browser layout. */
export async function assertMapNodesDoNotOverlap(page: Page): Promise<void> {
  const layoutIssues = await page.locator('.map-screen-v2 .map-graph-wrap').evaluate(map => {
    const mapRect = map.getBoundingClientRect();
    const nodes = Array.from(map.querySelectorAll<HTMLButtonElement>('.map-graph-node'));
    const rects = nodes.map(node => {
      const rect = node.getBoundingClientRect();
      return {
        label: node.getAttribute('aria-label') ?? node.textContent?.trim() ?? 'unnamed place',
        left: rect.left,
        right: rect.right,
        top: rect.top,
        bottom: rect.bottom,
        width: rect.width,
        height: rect.height,
      };
    });
    const collisions: string[] = [];
    const outsideMap: string[] = [];
    const undersized: string[] = [];
    for (let first = 0; first < rects.length; first += 1) {
      const current = rects[first];
      if (
        current.left < mapRect.left - 1
        || current.right > mapRect.right + 1
        || current.top < mapRect.top - 1
        || current.bottom > mapRect.bottom + 1
      ) outsideMap.push(current.label);
      if (current.width < 44 || current.height < 44) undersized.push(current.label);
      for (let second = first + 1; second < rects.length; second += 1) {
        const a = current;
        const b = rects[second];
        const overlapX = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const overlapY = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (overlapX > 1 && overlapY > 1) collisions.push(`${a.label} / ${b.label}`);
      }
    }
    return { collisions, outsideMap, undersized };
  });
  expect(layoutIssues.collisions, `Map destination buttons overlap: ${layoutIssues.collisions.join('; ')}`).toEqual([]);
  expect(layoutIssues.outsideMap, `Map destination buttons are clipped: ${layoutIssues.outsideMap.join('; ')}`).toEqual([]);
  expect(layoutIssues.undersized, `Map destination buttons are below 44px: ${layoutIssues.undersized.join('; ')}`).toEqual([]);
}

export async function backToAdventure(page: Page) {
  await ensureAdventureScreen(page);
}

const COMBAT_DECK = /combat actions|bojové akce/i;
const PLAYER_TURN = /Your turn|Tvůj tah/i;
const ATTACK_BTN = /^Attack\b|^Útok\b/i;
const ADVANCE_BTN = /^Advance\b|^Přiblížit|^Priblizit/i;
const END_TURN_BTN = /^End turn\b|^Konec tahu\b/i;
const DEFEND_BTN = /^Defend\b|^Obrana\b|^Bránit se\b/i;
const ABILITIES_HUB = /^Cast spell\b|^Seslat\b|^Combat abilities\b|^Schopnosti\b/i;
const ITEMS_HUB = /^Use item\b|^Předmět\b|^Items\b|^Předměty\b/i;
const POTION_BTN = /healing potion|léčivý lektvar|Lecivy lektvar/i;
const DECLINE_REACTION = /decline reaction|odmítnout reakci/i;

async function openCombatHubIfNeeded(page: Page, hubPattern: RegExp, hubId?: string) {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const hub = hubId
    ? deck.locator(`[data-combat-action-id="${hubId}"]`)
    : deck.getByRole('button', { name: hubPattern });
  if ((await hub.count()) === 0) return;
  if ((await hub.getAttribute('aria-expanded')) === 'true') return;
  if (!(await hub.isEnabled().catch(() => false))) return;
  await hub.click();
}

/** Panel hub only for nested spell/item rows — class powers sit on the main deck strip. */
function combatActionHubId(actionId: string): 'abilities' | 'items' | null {
  if (actionId === 'potion') return 'items';
  if (actionId.startsWith('spell-')) return 'abilities';
  return null;
}

export async function formatLiveCombatDeckRows(page: Page): Promise<string[]> {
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
    rows.push(`${id}:${enabled ? 'on' : 'off'}:${label.slice(0, 48)}`);
  }
  return rows;
}

/** Enabled combat action ids currently rendered (player-visible legality). */
export async function discoverEnabledCombatActionIds(page: Page): Promise<string[]> {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  if (!(await deck.isVisible().catch(() => false))) return [];
  const buttons = deck.locator('[data-combat-action-id]');
  const count = await buttons.count();
  const ids: string[] = [];
  for (let i = 0; i < count; i += 1) {
    const btn = buttons.nth(i);
    if (!(await btn.isEnabled().catch(() => false))) continue;
    const id = (await btn.getAttribute('data-combat-action-id')) ?? '';
    if (id) ids.push(id);
  }
  return ids;
}

async function combatActionIdVisibleEnabled(page: Page, actionId: string): Promise<boolean> {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  if (!(await deck.isVisible().catch(() => false))) return false;
  const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
  if ((await button.count()) === 0) return false;
  return button.isEnabled().catch(() => false);
}

async function tryRevealNestedCombatAction(page: Page, actionId: string): Promise<boolean> {
  if (await combatActionIdVisibleEnabled(page, actionId)) return true;
  const hubId = combatActionHubId(actionId);
  if (!hubId) return false;
  await openCombatHubIfNeeded(page, hubId === 'items' ? ITEMS_HUB : ABILITIES_HUB, hubId);
  return combatActionIdVisibleEnabled(page, actionId);
}

export function combatActionRequiresMainAction(actionId: string): boolean {
  if (actionId === 'attack' || actionId === 'defend' || actionId === 'flee' || actionId === 'sprint') return true;
  if (actionId.startsWith('spell-')) return true;
  if (actionId === 'turn_undead' || actionId === 'preserve_life' || actionId === 'potion') return true;
  return false;
}

export async function resolveCombatReactionViaUi(page: Page): Promise<boolean> {
  await waitForCombatDeckReady(page);
  if (await combatActionIdVisibleEnabled(page, 'decline_reaction')) {
    await clickCombatActionIdAwaitState(page, 'decline_reaction');
    return true;
  }
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const decline = deck.getByRole('button', { name: DECLINE_REACTION });
  if (await decline.isEnabled().catch(() => false)) {
    const streamDone = playStreamResponse(page);
    await decline.click();
    await streamDone;
    return true;
  }
  return false;
}

/** Settle reactions and end spent main-action turns until a main action can be taken (if needed). */
export async function settleCombatEconomyForMainAction(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  await syncPlayScreen(page);
  for (let guard = 0; guard < 10; guard += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (!state.in_combat) return state;
    await waitForCombatDeckReady(page);
    if (isCombatReactionPending(state) || await page.getByRole('button', { name: DECLINE_REACTION }).isVisible().catch(() => false)) {
      if (await resolveCombatReactionViaUi(page)) {
        await syncPlayScreen(page);
        continue;
      }
      await resolvePendingReactionForE2E(request, token, characterId);
      await syncPlayScreen(page);
      continue;
    }
    if (state.combat_turn !== 'player') {
      await waitForPlayerCombatTurn(request, token, characterId);
      await syncPlayScreen(page);
      continue;
    }
    if (!state.combat_flags?.action_used) return state;
    if (await combatActionIdEnabled(page, 'end_turn')) {
      await clickCombatActionIdAwaitState(page, 'end_turn');
      await waitForPlayerCombatTurn(request, token, characterId);
      await syncPlayScreen(page);
      continue;
    }
    return state;
  }
  return fetchCharacterState(request, token, characterId);
}

export async function requireEnabledCombatActionId(
  page: Page,
  state: CharacterSnapshot,
  actionId: string,
  contextLabel = 'require_action',
): Promise<void> {
  await waitForCombatDeckReady(page);
  const revealed = await tryRevealNestedCombatAction(page, actionId);
  if (revealed) return;
  const deckRows = await formatLiveCombatDeckRows(page);
  const enabled = await discoverEnabledCombatActionIds(page);
  throw new Error(
    `Combat action ${actionId} not legal in UI (${contextLabel}). `
    + `${bossLoopSnapshot(state, 0, actionId)} `
    + `enabled=[${enabled.join(', ')}] deck=[${deckRows.join(' | ')}]`,
  );
}

async function clickCombatDeckButton(page: Page, name: RegExp, hub?: RegExp) {
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  await expect(deck).toBeVisible({ timeout: 45_000 });
  if (hub) {
    const hubId = hub === ITEMS_HUB ? 'items' : hub === ABILITIES_HUB ? 'abilities' : undefined;
    await openCombatHubIfNeeded(page, hub, hubId);
  }
  const button = deck.getByRole('button', { name }).first();
  await expect(button).toBeEnabled({ timeout: 15_000 });
  const streamDone = playStreamResponse(page);
  await button.click();
  await streamDone;
  await waitForGameScreenIdle(page);
}

/**
 * Bell Warden UI loop: require stream 200, then a short idle — not the full 120s aria-busy budget.
 * A completed stream already proves the combat action was accepted by the API.
 */
export async function clickCombatDeckButtonAwaitState(
  page: Page,
  _request: APIRequestContext,
  _token: string,
  _characterId: string,
  name: RegExp,
  actionLabel: string,
  hub?: RegExp,
) {
  const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueAdventure.isVisible().catch(() => false)) {
    return actionLabel; // caller handles defeat modal
  }
  await waitForCombatDeckReady(page);
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  if (hub) {
    const hubId = hub === ITEMS_HUB ? 'items' : hub === ABILITIES_HUB ? 'abilities' : undefined;
    await openCombatHubIfNeeded(page, hub, hubId);
  }
  const button = deck.getByRole('button', { name }).first();
  await expect(button).toBeEnabled({ timeout: 8_000 });
  const streamDone = playStreamResponse(page);
  await button.click();
  await streamDone;
  if (await continueAdventure.isVisible().catch(() => false)) {
    return actionLabel;
  }
  const screen = page.locator('section.game-screen, section.combat-screen').first();
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 8_000 });
  return actionLabel;
}

function spellSlotsRemaining(state: CharacterSnapshot): number {
  const slots = state.spell_slots ?? {};
  return Object.values(slots).reduce((sum, count) => sum + Number(count || 0), 0);
}

export async function combatActionIdEnabled(page: Page, actionId: string): Promise<boolean> {
  if (await combatActionIdVisibleEnabled(page, actionId)) return true;
  return tryRevealNestedCombatAction(page, actionId);
}

async function firstEnabledCombatActionId(page: Page, actionIds: string[]): Promise<string | null> {
  for (const actionId of actionIds) {
    if (await combatActionIdEnabled(page, actionId)) return actionId;
  }
  return null;
}

export async function clickCombatActionIdAwaitState(
  page: Page,
  actionId: string,
  context?: {
    request?: APIRequestContext;
    token?: string;
    characterId?: string;
    state?: CharacterSnapshot;
    label?: string;
  },
): Promise<string> {
  const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueAdventure.isVisible().catch(() => false)) {
    return actionId;
  }
  let beforeSig: string | undefined;
  if (context?.request && context.token && context.characterId) {
    await resolvePendingReactionForE2E(context.request, context.token, context.characterId);
    const snap = context.state ?? await fetchCharacterState(context.request, context.token, context.characterId);
    beforeSig = combatProgressSignature(snap);
    await requireEnabledCombatActionId(page, snap, actionId, context.label ?? actionId);
  } else {
    await waitForCombatDeckReady(page);
    if (!(await tryRevealNestedCombatAction(page, actionId))) {
      const deckRows = await formatLiveCombatDeckRows(page);
      const enabled = await discoverEnabledCombatActionIds(page);
      throw new Error(
        `Combat action ${actionId} not enabled. enabled=[${enabled.join(', ')}] deck=[${deckRows.join(' | ')}]`,
      );
    }
  }
  const deck = page.getByRole('group', { name: COMBAT_DECK });
  const button = deck.locator(`[data-combat-action-id="${actionId}"]`).first();
  const streamDone = playStreamResponse(page);
  await button.click();
  await streamDone;
  if (await continueAdventure.isVisible().catch(() => false)) {
    return actionId;
  }
  const screen = page.locator('section.game-screen, section.combat-screen').first();
  await expect(screen).not.toHaveAttribute('aria-busy', 'true', { timeout: 8_000 });
  if (context?.request && context.token && context.characterId && beforeSig) {
    const after = await fetchCharacterState(context.request, context.token, context.characterId);
    if (after.in_combat && combatProgressSignature(after) === beforeSig) {
      const deckRows = await formatLiveCombatDeckRows(page);
      throw new Error(
        `Combat click ${actionId} did not advance state. before=${beforeSig} after=${combatProgressSignature(after)} `
        + `deck=[${deckRows.join(' | ')}]`,
      );
    }
  }
  return actionId;
}

export function combatProgressSignature(state: CharacterSnapshot): string {
  const flags = state.quest_flags?.chapter_one_complete ? '1' : '0';
  const reaction = isCombatReactionPending(state) ? '1' : '0';
  const cf = state.combat_flags ?? {};
  return [
    state.in_combat ? '1' : '0',
    state.combat_turn ?? '-',
    state.combat_round ?? '-',
    state.hp ?? '-',
    state.combatant?.hp ?? '-',
    flags,
    reaction,
    cf.action_used ? '1' : '0',
    cf.bonus_action_used ? '1' : '0',
    movementRemainingFt(state),
    combatDistanceFt(state),
  ].join('|');
}

function logBellWardenRound(round: number, action: string, state: CharacterSnapshot, t0: number) {
  const elapsed = Date.now() - t0;
  console.log(
    `[bw-ui] round=${round} +${elapsed}ms action=${action} ${bossLoopSnapshot(state, round, action)}`,
  );
}

type BellWardenClickCtx = {
  page: Page;
  request: APIRequestContext;
  token: string;
  characterId: string;
  /** Harness: last committed turn choice (not `decide`). */
  onChoice?: (choice: string, state: CharacterSnapshot) => void;
};

async function waitForBossOutcomeAfterZeroFoeHp(ctx: BellWardenClickCtx): Promise<void> {
  await expect.poll(async () => {
    const probe = await fetchCharacterState(ctx.request, ctx.token, ctx.characterId);
    return Boolean(probe.quest_flags?.chapter_one_complete) || !probe.in_combat;
  }, { timeout: 25_000, intervals: [200, 400, 800] }).toBe(true);
}

async function bwClickActionId(
  ctx: BellWardenClickCtx,
  state: CharacterSnapshot,
  actionId: string,
  label?: string,
): Promise<CharacterSnapshot> {
  await clickCombatActionIdAwaitState(ctx.page, actionId, {
    request: ctx.request,
    token: ctx.token,
    characterId: ctx.characterId,
    state,
    label: label ?? actionId,
  });
  return fetchCharacterState(ctx.request, ctx.token, ctx.characterId);
}

/** Spell/noop clicks must change economy or HP — not only advance combat_round. */
function bwMeaningfulCombatProgress(before: CharacterSnapshot, after: CharacterSnapshot): boolean {
  if (Boolean(before.in_combat) !== Boolean(after.in_combat)) return true;
  if ((after.hp ?? 0) !== (before.hp ?? 0)) return true;
  const bFoe = before.combatant?.hp;
  const aFoe = after.combatant?.hp;
  if (bFoe != null && aFoe != null && aFoe !== bFoe) return true;
  const bf = before.combat_flags ?? {};
  const af = after.combat_flags ?? {};
  if (Boolean(af.action_used) !== Boolean(bf.action_used)) return true;
  if (Boolean(af.bonus_action_used) !== Boolean(bf.bonus_action_used)) return true;
  if (spellSlotsRemaining(after) !== spellSlotsRemaining(before)) return true;
  if ((after.concentration_spell ?? '').trim() !== (before.concentration_spell ?? '').trim()) return true;
  if (before.combat_turn === 'player' && after.combat_turn !== 'player') {
    // Ignore phantom handoffs that spend no action and change no HP (stale stream / respawn desync).
    return Boolean(af.action_used) !== Boolean(bf.action_used)
      || Boolean(af.bonus_action_used) !== Boolean(bf.bonus_action_used)
      || (after.hp ?? 0) !== (before.hp ?? 0)
      || (bFoe != null && aFoe != null && aFoe !== bFoe);
  }
  if (Boolean(before.second_wind_available) !== Boolean(after.second_wind_available)) return true;
  return false;
}

/** Damage spells / weapon strikes must change foe HP or spend a slot — not only flip action_used. */
function bwOffensiveCombatProgress(before: CharacterSnapshot, after: CharacterSnapshot): boolean {
  if (!bwMeaningfulCombatProgress(before, after)) return false;
  const bFoe = before.combatant?.hp;
  const aFoe = after.combatant?.hp;
  if (bFoe != null && aFoe != null && aFoe < bFoe) return true;
  if (spellSlotsRemaining(after) < spellSlotsRemaining(before)) return true;
  if (Boolean(before.in_combat) !== Boolean(after.in_combat)) return true;
  return false;
}

/** Bell Warden harness: engine may reject a UI-enabled spell without spending the action — try next kit. */
async function bwTryClickActionId(
  ctx: BellWardenClickCtx,
  state: CharacterSnapshot,
  actionId: string,
): Promise<{ progressed: boolean; state: CharacterSnapshot }> {
  const before = state;
  try {
    const next = await bwClickActionId(ctx, before, actionId);
    return {
      progressed: bwMeaningfulCombatProgress(before, next),
      state: next,
    };
  } catch (error) {
    const detail = error instanceof Error ? error.message : String(error);
    if (!detail.includes('did not advance state')) throw error;
    const next = await fetchCharacterState(ctx.request, ctx.token, ctx.characterId);
    return { progressed: false, state: next };
  }
}

async function bwCastFirstEnabledSpell(
  ctx: BellWardenClickCtx,
  state: CharacterSnapshot,
  actionIds: string[],
  choiceLabel: string,
  progress: (before: CharacterSnapshot, after: CharacterSnapshot) => boolean = bwMeaningfulCombatProgress,
): Promise<CharacterSnapshot | null> {
  for (const actionId of actionIds) {
    if (!await bellWardenActionUsable(ctx.page, actionId)) continue;
    await logBellWardenTurnChoice(ctx, state, `${choiceLabel}:${actionId}`);
    const beforeCast = state;
    const attempt = await bwTryClickActionId(ctx, state, actionId);
    state = attempt.state;
    if (attempt.progressed && progress(beforeCast, state)) return state;
  }
  return null;
}

/** Engine+UI legality probe (opens spell/item hubs when nested controls are legal). */
async function bellWardenActionUsable(page: Page, actionId: string): Promise<boolean> {
  return combatActionIdEnabled(page, actionId);
}

function bellWardenTurnDiagnostics(
  state: CharacterSnapshot,
  choice: string,
  uiVisible: string[],
  deckRows: string[],
): string {
  const flags = state.combat_flags ?? {};
  return [
    `[bw-turn] class=${state.character_class ?? '-'}`,
    `choice=${choice}`,
    `turn=${state.combat_turn ?? '-'}`,
    `hp=${state.hp}/${state.max_hp}`,
    `foe=${state.combatant?.hp ?? '-'}/${state.combatant?.max_hp ?? '-'}`,
    `dist=${combatDistanceFt(state)}ft move=${movementRemainingFt(state)}ft`,
    `act=${flags.action_used ? 1 : 0} bon=${flags.bonus_action_used ? 1 : 0} rea=${flags.reaction_used ? 1 : 0}`,
    `slots=${spellSlotsRemaining(state)} conc=${state.concentration_spell ?? '-'}`,
    `ui_visible=[${uiVisible.join(', ')}]`,
    `deck=[${deckRows.join(' | ')}]`,
    bossLoopSnapshot(state, -1, choice),
  ].join(' ');
}

async function logBellWardenTurnChoice(
  ctx: BellWardenClickCtx,
  state: CharacterSnapshot,
  choice: string,
): Promise<void> {
  const deckRows = await formatLiveCombatDeckRows(ctx.page);
  const uiVisible = await discoverEnabledCombatActionIds(ctx.page);
  console.info(bellWardenTurnDiagnostics(state, choice, uiVisible, deckRows));
  if (choice !== 'decide') {
    ctx.onChoice?.(choice, state);
  }
}

/**
 * Single Bell Warden player turn — class kits before generic weapon attack.
 * Uses combatActionIdEnabled (hub reveal), not root-deck visibility alone.
 */
export async function executeBellWardenPlayerTurnFromLiveDeck(
  ctx: BellWardenClickCtx,
): Promise<'acted' | 'waiting_enemy' | 'chapter_complete' | 'out_of_combat'> {
  let state = await settleCombatEconomyForMainAction(ctx.page, ctx.request, ctx.token, ctx.characterId);
  if (state.quest_flags?.chapter_one_complete) return 'chapter_complete';
  if (!state.in_combat) return 'out_of_combat';
  if (state.combat_turn !== 'player') return 'waiting_enemy';

  const foeHp = state.combatant?.hp;
  if (foeHp != null && foeHp <= 0) {
    await waitForBossOutcomeAfterZeroFoeHp(ctx);
    return 'out_of_combat';
  }

  let combatFlags = state.combat_flags ?? {};
  const maxHp = state.max_hp ?? 12;
  const heroHp = state.hp ?? maxHp;
  const distance = combatDistanceFt(state);
  const moveLeft = movementRemainingFt(state);
  const lowHp = heroHp < Math.max(10, Math.floor(maxHp * 0.45));
  const criticalHp = heroHp < Math.max(8, Math.floor(maxHp * 0.35));
  const onBellWardenBoss =
    atBellWardenPit(state)
    || /bell warden|str[aá]žce zvonu/i.test(String(state.combatant?.name ?? ''));
  const fighterPrefersSecondWind =
    onBellWardenBoss
    && state.character_class === 'fighter'
    && state.second_wind_available
    && !combatFlags.bonus_action_used;
  const fighterSecondWindHpGate =
    fighterPrefersSecondWind
      ? Math.max(Math.max(10, Math.floor(maxHp * 0.45)), Math.floor(maxHp * 0.55))
      : Math.max(10, Math.floor(maxHp * 0.45));
  const fighterShouldSecondWind =
    fighterPrefersSecondWind && heroHp <= fighterSecondWindHpGate;

  const uiVisible = await discoverEnabledCombatActionIds(ctx.page);
  const deckRows = await formatLiveCombatDeckRows(ctx.page);
  const failNoAction = (choice: string): never => {
    throw new Error(
      `Bell Warden UI: no legal enabled action (${choice}). `
      + `${bellWardenTurnDiagnostics(state, choice, uiVisible, deckRows)}`,
    );
  };

  await logBellWardenTurnChoice(ctx, state, 'decide');

  if (fighterShouldSecondWind && await bellWardenActionUsable(ctx.page, 'second_wind')) {
    await logBellWardenTurnChoice(ctx, state, 'second_wind_boss');
    state = await bwClickActionId(ctx, state, 'second_wind');
    await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
    return 'acted';
  }

  if (
    lowHp
    && !fighterPrefersSecondWind
    && await bellWardenActionUsable(ctx.page, 'potion')
  ) {
    await logBellWardenTurnChoice(ctx, state, 'potion_low_hp');
    state = await bwClickActionId(ctx, state, 'potion');
    await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
    return 'acted';
  }

  if (
    lowHp
    && !fighterPrefersSecondWind
    && combatFlags.action_used
    && !combatFlags.bonus_action_used
    && await bellWardenActionUsable(ctx.page, 'second_wind')
  ) {
    await logBellWardenTurnChoice(ctx, state, 'second_wind_after_action');
    state = await bwClickActionId(ctx, state, 'second_wind');
    await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
    return 'acted';
  }

  if (state.character_class === 'wizard' && !combatFlags.action_used) {
    const mageArmorActive =
      Boolean(state.mage_armor_active)
      || /mage armor/i.test(String(state.concentration_spell ?? ''));
    if (!mageArmorActive && await bellWardenActionUsable(ctx.page, 'spell-Mage Armor')) {
      await logBellWardenTurnChoice(ctx, state, 'mage_armor');
      const armored = await bwTryClickActionId(ctx, state, 'spell-Mage Armor');
      state = armored.state;
      if (armored.progressed) {
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    const wizardDamageSpells = [
      'spell-Magic Missile',
      'spell-Fire Bolt',
      'spell-Ray of Frost',
    ];
    const cast = await bwCastFirstEnabledSpell(ctx, state, wizardDamageSpells, 'wizard_damage');
    if (cast) {
      state = cast;
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
  }

  if (state.character_class === 'cleric' && !combatFlags.action_used) {
    const clericTurnStart = state;
    const slotsLeft = spellSlotsRemaining(state);
    const clericSurvivalHp = heroHp <= Math.max(12, Math.floor(maxHp * 0.55));
    const clericUrgentHp = heroHp <= Math.max(10, Math.floor(maxHp * 0.42));
    if (
      (clericSurvivalHp || criticalHp)
      && await bellWardenActionUsable(ctx.page, 'potion')
    ) {
      await logBellWardenTurnChoice(ctx, state, 'cleric_potion');
      const potion = await bwTryClickActionId(ctx, state, 'potion');
      state = potion.state;
      if (potion.progressed) {
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    const foeHpEarly = state.combatant?.hp ?? 999;
    const skipHealToFinish = foeHpEarly > 0 && foeHpEarly <= 12 && heroHp > Math.max(8, Math.floor(maxHp * 0.35));
    if (!skipHealToFinish && (clericUrgentHp || criticalHp) && slotsLeft > 0) {
      if (await bellWardenActionUsable(ctx.page, 'spell-Cure Wounds')) {
        await logBellWardenTurnChoice(ctx, state, 'spell-Cure Wounds');
        const attempt = await bwTryClickActionId(ctx, state, 'spell-Cure Wounds');
        state = attempt.state;
        if (attempt.progressed && (state.hp ?? 0) > heroHp) {
          await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
          return 'acted';
        }
      }
      const foeHpForHeal = state.combatant?.hp ?? 0;
      const foeMaxForHeal = state.combatant?.max_hp ?? foeHpForHeal;
      if (
        criticalHp
        && foeHpForHeal < foeMaxForHeal
        && await bellWardenActionUsable(ctx.page, 'preserve_life')
      ) {
        await logBellWardenTurnChoice(ctx, state, 'preserve_life');
        state = await bwClickActionId(ctx, state, 'preserve_life');
        return 'acted';
      }
    }
    const foeMax = Math.max(1, state.combatant?.max_hp ?? state.combatant?.hp ?? 1);
    const foeHpNow = state.combatant?.hp ?? foeMax;
    const halfHp = Math.floor(foeMax / 2);
    const guidingBoltReach = 14;
    const chorusWindow = foeHpNow > halfHp && foeHpNow <= halfHp + guidingBoltReach;
    const concentrating = Boolean((state.concentration_spell || '').trim());
    if (
      chorusWindow
      && !concentrating
      && slotsLeft > 0
      && !criticalHp
      && await bellWardenActionUsable(ctx.page, 'spell-Bless')
    ) {
      await logBellWardenTurnChoice(ctx, state, 'spell-Bless');
      const blessed = await bwTryClickActionId(ctx, state, 'spell-Bless');
      state = blessed.state;
      if (blessed.progressed) {
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    const melee = combatDistanceFt(state) <= MELEE_REACH_FT;
    const orderedDamage = melee
      ? ['spell-Inflict Wounds', 'spell-Guiding Bolt', 'spell-Sacred Flame']
      : ['spell-Guiding Bolt', 'spell-Sacred Flame', 'spell-Inflict Wounds'];
    const chorusSpells = spellSlotsRemaining(state) <= 2
      ? ['spell-Sacred Flame', 'spell-Inflict Wounds', 'spell-Guiding Bolt']
      : orderedDamage;
    if (chorusWindow && concentrating) {
      const cast = await bwCastFirstEnabledSpell(
        ctx,
        state,
        chorusSpells,
        'chorus_finish',
        bwOffensiveCombatProgress,
      );
      if (cast) {
        state = cast;
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    const cast = await bwCastFirstEnabledSpell(
      ctx,
      state,
      orderedDamage,
      'cleric_damage',
      bwOffensiveCombatProgress,
    );
    if (cast) {
      state = cast;
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
    if (
      clericSurvivalHp
      && melee
      && await bellWardenActionUsable(ctx.page, 'defend')
    ) {
      await logBellWardenTurnChoice(ctx, state, 'cleric_defend_low');
      state = await bwClickActionId(ctx, state, 'defend');
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
    state = cast ?? state;
    if (melee && await bellWardenActionUsable(ctx.page, 'attack')) {
      await logBellWardenTurnChoice(ctx, state, 'cleric_attack');
      const atk = await bwTryClickActionId(ctx, state, 'attack');
      state = atk.state;
      if (bwOffensiveCombatProgress(clericTurnStart, atk.state)) {
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    if (await bellWardenActionUsable(ctx.page, 'end_turn')) {
      await logBellWardenTurnChoice(ctx, state, 'cleric_end_turn');
      await bwClickActionId(ctx, state, 'end_turn');
      return 'acted';
    }
    return failNoAction('cleric_spells_noop');
  }

  if (state.character_class === 'fighter' && state.in_combat) {
    if (lowHp && !fighterPrefersSecondWind && await bellWardenActionUsable(ctx.page, 'potion')) {
      await logBellWardenTurnChoice(ctx, state, 'fighter_potion');
      state = await bwClickActionId(ctx, state, 'potion');
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
    if (fighterShouldSecondWind && await bellWardenActionUsable(ctx.page, 'second_wind')) {
      await logBellWardenTurnChoice(ctx, state, 'fighter_second_wind');
      state = await bwClickActionId(ctx, state, 'second_wind');
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
    if (distance > MELEE_REACH_FT && moveLeft > 0 && await bellWardenActionUsable(ctx.page, 'advance')) {
      await logBellWardenTurnChoice(ctx, state, 'fighter_advance');
      state = await bwClickActionId(ctx, state, 'advance');
      return 'acted';
    }
    if (combatFlags.action_used) {
      if (await bellWardenActionUsable(ctx.page, 'action_surge')) {
        await logBellWardenTurnChoice(ctx, state, 'action_surge');
        state = await bwClickActionId(ctx, state, 'action_surge');
        return 'acted';
      }
      if (await bellWardenActionUsable(ctx.page, 'attack')) {
        await logBellWardenTurnChoice(ctx, state, 'fighter_attack_spent');
        state = await bwClickActionId(ctx, state, 'attack');
        await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
        return 'acted';
      }
    }
    if (!combatFlags.action_used && await bellWardenActionUsable(ctx.page, 'attack')) {
      await logBellWardenTurnChoice(ctx, state, 'fighter_attack');
      state = await bwClickActionId(ctx, state, 'attack');
      await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
      return 'acted';
    }
  }

  if (criticalHp && !combatFlags.action_used && await bellWardenActionUsable(ctx.page, 'defend')) {
    await logBellWardenTurnChoice(ctx, state, 'defend_critical');
    state = await bwClickActionId(ctx, state, 'defend');
    await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
    return 'acted';
  }

  if (combatFlags.action_used) {
    if (
      state.character_class === 'cleric'
      && criticalHp
      && !combatFlags.bonus_action_used
      && spellSlotsRemaining(state) > 0
      && await bellWardenActionUsable(ctx.page, 'spell-Healing Word')
    ) {
      await logBellWardenTurnChoice(ctx, state, 'healing_word_bonus');
      await bwClickActionId(ctx, state, 'spell-Healing Word');
      return 'acted';
    }
    if (await bellWardenActionUsable(ctx.page, 'action_surge')) {
      await logBellWardenTurnChoice(ctx, state, 'action_surge_followup');
      await bwClickActionId(ctx, state, 'action_surge');
      return 'acted';
    }
    if (await bellWardenActionUsable(ctx.page, 'attack')) {
      await logBellWardenTurnChoice(ctx, state, 'attack_followup');
      await bwClickActionId(ctx, state, 'attack');
      return 'acted';
    }
    if (await bellWardenActionUsable(ctx.page, 'end_turn')) {
      await logBellWardenTurnChoice(ctx, state, 'end_turn_spent');
      await bwClickActionId(ctx, state, 'end_turn');
      return 'acted';
    }
    return failNoAction('action_spent_no_followup');
  }

  if (distance > MELEE_REACH_FT && moveLeft > 0 && await bellWardenActionUsable(ctx.page, 'advance')) {
    await logBellWardenTurnChoice(ctx, state, 'advance');
    const distBefore = distance;
    const moveBefore = moveLeft;
    state = await bwClickActionId(ctx, state, 'advance');
    const post = await fetchCharacterState(ctx.request, ctx.token, ctx.characterId);
    if (
      combatDistanceFt(post) >= distBefore
      && movementRemainingFt(post) >= moveBefore
      && post.combat_turn === 'player'
    ) {
      throw new Error(
        `Bell Warden UI: Advance did not change distance/movement. ${bellWardenTurnDiagnostics(post, 'advance_noop', uiVisible, deckRows)}`,
      );
    }
    return 'acted';
  }

  if (!combatFlags.action_used && await bellWardenActionUsable(ctx.page, 'attack')) {
    await logBellWardenTurnChoice(ctx, state, 'attack_fallback');
    state = await bwClickActionId(ctx, state, 'attack');
    await endCombatTurnViaUiIfSpent(ctx.page, ctx.request, ctx.token, ctx.characterId);
    return 'acted';
  }

  if (await bellWardenActionUsable(ctx.page, 'end_turn')) {
    await logBellWardenTurnChoice(ctx, state, 'end_turn');
    await bwClickActionId(ctx, state, 'end_turn');
    return 'acted';
  }

  return failNoAction('no_btn');
}

/** Close player turn via UI when engage chip or deck spent action/bonus (matches Sprint 25 economy). */
export async function endCombatTurnViaUiIfSpent(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<boolean> {
  const state = await fetchCharacterState(request, token, characterId);
  if (!state.in_combat || state.combat_turn !== 'player') return false;
  if (!state.combat_flags?.action_used && !state.combat_flags?.bonus_action_used) return false;
  if (await combatActionIdEnabled(page, 'end_turn')) {
    await clickCombatActionIdAwaitState(page, 'end_turn');
    return true;
  }
  const end = page.getByRole('group', { name: COMBAT_DECK }).getByRole('button', { name: END_TURN_BTN });
  if (await end.count() === 0 || !await end.first().isEnabled()) return false;
  await clickCombatDeckButtonAwaitState(page, request, token, characterId, END_TURN_BTN, 'end_turn');
  return true;
}

export async function settleFreshPlayerTurnAfterEngage(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await syncPlayScreen(page);
  for (let guard = 0; guard < 12; guard += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (!state.in_combat || state.quest_flags?.chapter_one_complete) return;
    if (state.combat_turn !== 'player') {
      await expect.poll(async () => {
        const probe = await fetchCharacterState(request, token, characterId);
        return probe.combat_turn === 'player' || isCombatReactionPending(probe);
      }, { timeout: 10_000 }).toBe(true);
      continue;
    }
    if (isCombatReactionPending(state)) {
      const decline = page.getByRole('group', { name: COMBAT_DECK }).getByRole('button', { name: DECLINE_REACTION });
      if (await decline.isEnabled().catch(() => false)) {
        await clickCombatDeckButtonAwaitState(page, request, token, characterId, DECLINE_REACTION, 'decline_reaction');
      }
      continue;
    }
    if (await endCombatTurnViaUiIfSpent(page, request, token, characterId)) {
      continue;
    }
    if (!state.combat_flags?.action_used && !state.combat_flags?.bonus_action_used) {
      return;
    }
    throw new Error(
      `Bell Warden engage: player turn blocked after chip. ${bossLoopSnapshot(state, guard, 'engage_stuck')}`,
    );
  }
}

/** Legacy helper — UI attack loop without stream waits (prefer completeBellWardenBossViaUI). */
export async function resolveCombat(page: Page, maxTurns = 48) {
  const defeatPattern = /You have fallen|You have been defeated|Padl jsi|You blacked out/i;
  const victoryPattern = /Chapter complete|bells fall silent|Warden.*defeated/i;
  for (let turn = 0; turn < maxTurns; turn += 1) {
    if (await page.getByText(defeatPattern).first().isVisible().catch(() => false)) return;
    if (await page.getByText(victoryPattern).first().isVisible().catch(() => false)) return;
    if (!(await page.getByText(PLAYER_TURN).isVisible().catch(() => false))) {
      await page.waitForTimeout(350);
      continue;
    }
    try {
      await clickCombatDeckButton(page, ATTACK_BTN);
    } catch {
      break;
    }
    const endTurn = page.getByRole('group', { name: COMBAT_DECK }).getByRole('button', { name: END_TURN_BTN });
    if (await endTurn.isVisible().catch(() => false)) {
      await clickCombatDeckButton(page, END_TURN_BTN);
    }
  }
}

/**
 * Sprint 37.1 — defeat Bell Warden using combat deck + quest chips only (no API attack loops).
 */
export async function completeBellWardenBossViaUI(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  initData: string,
  maxRounds = 48,
  hooks?: {
    onRound?: (round: number, action: string, state: CharacterSnapshot) => void;
    onChoice?: (choice: string, state: CharacterSnapshot) => void;
    /** Journey already traveled to pit and engaged — run deck loop only. */
    skipPrep?: boolean;
    skipPostFightReload?: boolean;
  },
): Promise<string> {
  let activeToken = token;
  const victoryPattern = /Chapter complete|bells fall silent|Warden.*defeated|kapitol/i;
  const fightT0 = Date.now();

  let goldBefore = 0;
  let xpBefore = 0;
  let levelBefore = 1;
  if (!hooks?.skipPrep) {
    const prepared = await prepareBellWardenUiFight(request, activeToken, characterId);
    expect(prepared.location, bossLoopSnapshot(prepared, 0, 'prep_location')).toBe("The Bell Warden's Pit");
    expect(prepared.level, bossLoopSnapshot(prepared, 0, 'prep_level')).toBeGreaterThanOrEqual(3);
    expect(prepared.quest_flags?.vault_unlocked, bossLoopSnapshot(prepared, 0, 'prep_vault')).toBe(true);
    expect(prepared.in_combat, bossLoopSnapshot(prepared, 0, 'prep_combat')).toBeFalsy();
    expect(prepared.quest_flags?.chapter_one_complete, bossLoopSnapshot(prepared, 0, 'prep_done')).toBeFalsy();

    // API fixture moved the hero — stale journal mount is not enough; force client refresh.
    const before = await refreshAdventureUiAfterFixtureMutation(
      page,
      request,
      activeToken,
      characterId,
      {
        expectLocation: /Bell Warden|Pit|Jáma/i,
        expectChip: BELL_WARDEN_ENGAGE_CHIP,
      },
    );
    goldBefore = before.gold ?? 0;
    xpBefore = before.xp ?? 0;
    levelBefore = before.level ?? 1;

    await clickQuestChip(page, BELL_WARDEN_ENGAGE_CHIP);
    await expect.poll(async () => {
      const probe = await fetchCharacterState(request, activeToken, characterId);
      return Boolean(probe.in_combat) || Boolean(probe.quest_flags?.chapter_one_complete);
    }, { timeout: 30_000 }).toBe(true);
    await settleFreshPlayerTurnAfterEngage(page, request, activeToken, characterId);
  } else {
    const before = await fetchCharacterState(request, activeToken, characterId);
    goldBefore = before.gold ?? 0;
    xpBefore = before.xp ?? 0;
    levelBefore = before.level ?? 1;
  }

  let sawDamage = false;
  let priorFoeHp: number | undefined;
  let priorProgressSig: string | undefined;
  let noProgressStreak = 0;
  let priorEconomyState: CharacterSnapshot | undefined;
  let economyStall = 0;
  let defeatRecoveries = 0;

  const clickBoss = (name: RegExp, label: string, hub?: RegExp) =>
    clickCombatDeckButtonAwaitState(page, request, activeToken, characterId, name, label, hub);

  const reengageAfterFixture = async () => {
    await prepareBellWardenUiFight(request, activeToken, characterId);
    const tokenRef = { current: activeToken };
    await refreshAdventureUiAfterFixtureMutation(page, request, activeToken, characterId, {
      expectLocation: /Bell Warden|Pit|Jáma/i,
      expectChip: BELL_WARDEN_ENGAGE_CHIP,
      initData,
      tokenRef,
    });
    activeToken = tokenRef.current;
    await clickQuestChip(page, BELL_WARDEN_ENGAGE_CHIP);
    await settleFreshPlayerTurnAfterEngage(page, request, activeToken, characterId);
  };

  for (let round = 0; round < maxRounds; round += 1) {
    if (round > 0 && round % 4 === 0) {
      activeToken = await apiTelegramToken(request, initData);
    }
    let state = await fetchCharacterState(request, activeToken, characterId);
    logBellWardenRound(round, 'poll', state, fightT0);
    hooks?.onRound?.(round, 'poll', state);
    if (state.quest_flags?.chapter_one_complete) {
      break;
    }

    if (
      !state.in_combat
      && !state.quest_flags?.chapter_one_complete
      && (state.hp ?? 1) <= 1
    ) {
      activeToken = await apiTelegramToken(request, initData);
      await reviveIfFallen(request, activeToken, characterId);
      await reengageAfterFixture();
      continue;
    }

    // Defeat modal leaves HP at 1 in a safe hub — dismiss UI then re-stabilize (do not treat as normal turn).
    const continueAdventure = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
    if (await continueAdventure.isVisible().catch(() => false)) {
      defeatRecoveries += 1;
      if (defeatRecoveries > 4) {
        throw new Error(`Hero fallen repeatedly during Bell Warden UI fight (round ${round}).`);
      }
      await continueAdventure.click();
      activeToken = await apiTelegramToken(request, initData);
      await reengageAfterFixture();
      continue;
    }

    if ((state.hp ?? 1) <= 0) {
      defeatRecoveries += 1;
      if (defeatRecoveries > 4) {
        throw new Error(
          `Hero fallen repeatedly during Bell Warden UI fight (round ${round}). `
            + bossLoopSnapshot(state, round, 'fallen'),
        );
      }
      // Prefer UI revive when FallenScreen is visible; fixture revive only as last resort.
      const reviveBtn = page.getByRole('button', { name: /Revive hero|Obnovit hrdinu/i });
      if (await reviveBtn.isVisible().catch(() => false)) {
        await reviveBtn.click();
        await page.waitForTimeout(500);
      } else {
        await reviveIfFallen(request, activeToken, characterId);
      }
      await reengageAfterFixture();
      continue;
    }

    if (!atBellWardenPit(state) && !state.in_combat) {
      await reengageAfterFixture();
      continue;
    }

    if (state.in_combat && state.combatant?.hp != null) {
      const foeHp = state.combatant.hp;
      if (priorFoeHp !== undefined && foeHp < priorFoeHp) {
        sawDamage = true;
      }
      priorFoeHp = foeHp;
    }

    if (state.in_combat && state.combat_turn !== 'player') {
      const deck = page.getByRole('group', { name: COMBAT_DECK });
      const declineUi = deck.getByRole('button', { name: DECLINE_REACTION });
      if (reactionPending(state)) {
        if (await declineUi.isVisible().catch(() => false) && await declineUi.isEnabled().catch(() => false)) {
          const act = await clickBoss(DECLINE_REACTION, 'decline_reaction');
          logBellWardenRound(round, act, await fetchCharacterState(request, activeToken, characterId), fightT0);
          hooks?.onRound?.(round, act, await fetchCharacterState(request, activeToken, characterId));
          continue;
        }
        throw new Error(
          `Bell Warden UI: pending reaction without UI control. ${bossLoopSnapshot(state, round, 'reaction')}`,
        );
      }
      const sig0 = combatProgressSignature(state);
      try {
        await expect.poll(async () => {
          const probe = await fetchCharacterState(request, activeToken, characterId);
          if (probe.combat_turn === 'player' || isCombatReactionPending(probe)) return true;
          return combatProgressSignature(probe) !== sig0;
        }, { timeout: 8_000, intervals: [150, 300, 600] }).toBe(true);
      } catch {
        const stuck = await fetchCharacterState(request, activeToken, characterId);
        throw new Error(
          `Bell Warden UI: enemy turn did not return control in 8s. ${bossLoopSnapshot(stuck, round, 'enemy_stall')}`,
        );
      }
      continue;
    }

    if (!state.in_combat) {
      continue;
    }

  state = await fetchCharacterState(request, activeToken, characterId);
  const progressSig = combatProgressSignature(state);
  if (state.combat_turn === 'player') {
    if (priorProgressSig !== undefined && progressSig === priorProgressSig) {
      noProgressStreak += 1;
    } else {
      noProgressStreak = 0;
    }
    priorProgressSig = progressSig;
    expect(
      noProgressStreak,
      `Bell Warden UI no combat progress for ${noProgressStreak} polls. ${bossLoopSnapshot(state, round, 'stall')}`,
    ).toBeLessThan(12);
  }

  const clickCtx: BellWardenClickCtx = {
    page,
    request,
    token: activeToken,
    characterId,
    onChoice: hooks?.onChoice,
  };
  const beforeAct = state;
  const foeBefore = beforeAct.combatant?.hp;
  let turnAction = 'player_turn';
  try {
    const turnOutcome = await executeBellWardenPlayerTurnFromLiveDeck(clickCtx);
    turnAction = turnOutcome;
  } catch (error) {
    const deckRows = await formatLiveCombatDeckRows(page);
    const enabled = await discoverEnabledCombatActionIds(page);
    throw new Error(
      `${error instanceof Error ? error.message : String(error)} `
      + `deck=[${deckRows.join(' | ')}] enabled=[${enabled.join(', ')}]`,
    );
  }
  const afterAct = await fetchCharacterState(request, activeToken, characterId);
  const foeAfter = afterAct.combatant?.hp;
  if (foeBefore != null && foeAfter != null && foeAfter < foeBefore) {
    sawDamage = true;
  } else if (
    foeBefore != null
    && foeBefore > 0
    && afterAct.quest_flags?.chapter_one_complete
  ) {
    sawDamage = true;
  }
  if (afterAct.in_combat && afterAct.combat_turn === 'player' && priorEconomyState) {
  economyStall = bwMeaningfulCombatProgress(priorEconomyState, afterAct) ? 0 : economyStall + 1;
  expect(
    economyStall,
    `Bell Warden UI economy stall ${economyStall} (spells/attack not changing HP or action economy). `
      + bossLoopSnapshot(afterAct, round, turnAction),
  ).toBeLessThan(6);
  }
  priorEconomyState = afterAct;
  logBellWardenRound(round, turnAction, afterAct, fightT0);
  hooks?.onRound?.(round, turnAction, afterAct);
  if (afterAct.quest_flags?.chapter_one_complete) {
    break;
  }
  continue;

  }

  const afterLoop = await fetchCharacterState(request, activeToken, characterId);
  if (!afterLoop.quest_flags?.chapter_one_complete) {
    throw new Error(
      `Bell Warden UI fight exceeded ${maxRounds} rounds without chapter_one_complete. `
        + bossLoopSnapshot(afterLoop, maxRounds, 'timeout')
        + ` sawDamage=${sawDamage}`,
    );
  }

  const final = await fetchCharacterState(request, activeToken, characterId);
  expect(final.quest_flags?.chapter_one_complete, 'Bell Warden UI fight must set chapter_one_complete').toBe(true);
  expect(final.in_combat, 'Chapter completion should leave combat').toBeFalsy();
  expect(sawDamage, 'Expected Bell Warden HP to decrease at least once during UI combat').toBeTruthy();
  expect(final.gold ?? 0).toBeGreaterThanOrEqual(goldBefore);
  expect(final.level ?? 1).toBeGreaterThanOrEqual(levelBefore);
  if ((final.level ?? 1) <= levelBefore) {
    expect(final.xp ?? 0).toBeGreaterThanOrEqual(xpBefore);
  }

  await syncPlayScreen(page);
  await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toContainText(victoryPattern, { timeout: 60_000 });

  if (!hooks?.skipPostFightReload) {
    const pendingAuth = beginCaptureTelegramAuth(page, initData);
    await page.reload({ waitUntil: 'domcontentloaded', timeout: 30_000 });
    activeToken = await pendingAuth;
    await resolveAbilityChoiceIfPresent(page);
    const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
    if (await continueBtn.isVisible({ timeout: 45_000 }).catch(() => false)) {
      await continueBtn.click();
    } else {
      const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
      await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
    }
    await expect(page.getByRole('log', { name: ADVENTURE_JOURNAL })).toBeVisible({ timeout: 60_000 });
    await waitForGameScreenIdle(page);
    const reloaded = await fetchCharacterState(request, activeToken, characterId);
    expect(reloaded.quest_flags?.chapter_one_complete).toBe(true);
    expect(reloaded.gold).toBe(final.gold);
  }
  return activeToken;
}

/** Real engine turns via the same stream endpoint the UI uses (for level grind before tier-3 boss). */
export async function ensureLevelAtLeast(
  request: APIRequestContext,
  token: string,
  characterId: string,
  minLevel: number,
  maxRounds = 80,
) {
  for (let round = 0; round < maxRounds; round += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (state.level >= minLevel) return;

    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
      continue;
    }
    if (state.in_combat && state.combatant?.name) {
      await postCombatAttack(request, token, characterId, state.combatant.name);
      continue;
    }
    const tier1Foe = state.location?.includes('Cellar') ? 'goblin' : 'kobold';
    await postCombatAttack(request, token, characterId, tier1Foe);
  }

  const final = await fetchCharacterState(request, token, characterId);
  expect(final.level, `Expected level >= ${minLevel}, got ${final.level}`).toBeGreaterThanOrEqual(minLevel);
}

const COMBAT_ACTIONS = /combat actions|bojové akce/i;

export async function syncCombatOrAdventurePlay(page: Page) {
  const combatDeck = page.getByRole('group', { name: COMBAT_ACTIONS });
  // Prefer the already-visible play surface — full reload mid-combat previously hung
  // waitForAdventureComposerReady (90s) when the deck was momentarily absent after reload.
  // NOTE: visible journal / world stage alone does NOT prove React state matches post-fixture
  // API mutations. Out of combat after fixture → refreshAdventureUiAfterFixtureMutation().
  // Into combat after fixture → refreshCombatUiAfterFixtureMutation().
  if (await combatDeck.isVisible().catch(() => false)) {
    return 'combat' as const;
  }
  // Empty-DM first visit: journal/play-story-peek is intentionally absent — world stage is enough.
  if (await adventurePlaySurfaceVisible(page)) {
    await waitForAdventureComposerReady(page);
    if (await combatDeck.isVisible().catch(() => false)) {
      return 'combat' as const;
    }
    return 'adventure' as const;
  }

  const continueBtn = page.getByRole('button', {
    name: /Continue adventure|Pokračovat v dobrodružství|Pokračovat/i,
  });
  const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
  const onHomeChrome =
    (await continueBtn.count().catch(() => 0)) > 0
    || (await nav.isVisible().catch(() => false));

  // Reload only when play/home chrome is missing — never bounce an already-mounted Overview
  // just to rediscover the same Continue adventure CTA.
  if (!onHomeChrome) {
    await page.reload({ waitUntil: 'domcontentloaded', timeout: 30_000 });
  }

  if ((await continueBtn.count().catch(() => 0)) > 0) {
    await continueBtn.first().scrollIntoViewIfNeeded().catch(() => undefined);
    await continueBtn.first().click({ timeout: 8_000 });
  } else if (await nav.isVisible().catch(() => false)) {
    await nav.getByRole('button', { name: ADVENTURE_TAB }).click();
  }

  await expect
    .poll(
      async () => {
        if (await combatDeck.isVisible().catch(() => false)) return 'combat';
        if (await adventurePlaySurfaceVisible(page)) return 'adventure';
        // CTA click sometimes leaves Overview mounted — fall back to Adventure tab.
        if (await nav.isVisible().catch(() => false)) {
          const adventureTab = nav.getByRole('button', { name: ADVENTURE_TAB });
          if (await adventureTab.isVisible().catch(() => false)) {
            await adventureTab.click().catch(() => undefined);
          }
        }
        return '';
      },
      { timeout: 30_000, intervals: [200, 400, 800] },
    )
    .not.toBe('');

  if (await combatDeck.isVisible().catch(() => false)) {
    return 'combat' as const;
  }
  await waitForAdventureComposerReady(page);
  return 'adventure' as const;
}

export async function syncPlayScreen(page: Page) {
  // Combat play still mounts the adventure journal; if combat deck is up first, that is enough.
  const mode = await syncCombatOrAdventurePlay(page);
  if (mode === 'combat') {
    const journal = page.getByRole('log', { name: ADVENTURE_JOURNAL });
    if (await journal.isVisible().catch(() => false)) return;
    await expect(page.getByRole('group', { name: COMBAT_ACTIONS })).toBeVisible({ timeout: 30_000 });
    return;
  }
  // Adventure: world stage is the empty-DM contract; journal/peek appear only after real events.
  await expect
    .poll(async () => adventurePlaySurfaceVisible(page), { timeout: 30_000 })
    .toBe(true);
}

const BELL_WARDEN_ENGAGE_CHIP = /Face the Bell Warden|Bell Warden|Strážce zvonu|Postav se/i;

/**
 * After API/fixture mutations (heal, travel, leave combat), force the Mini App to
 * re-fetch character state. Unlike syncPlayScreen, this never treats a stale
 * Adventure Journal mount as synchronized.
 *
 * Only safe when authoritative state says in_combat === false.
 */
export async function refreshAdventureUiAfterFixtureMutation(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
  options?: {
    expectLocation?: RegExp;
    expectChip?: RegExp;
    /** When set, adopt the Mini App Bearer after reload (no second ApiKey mint). */
    initData?: string;
    /** Updated with the synced Bearer when `initData` is set. */
    tokenRef?: { current: string };
  },
): Promise<CharacterSnapshot> {
  let activeToken = token;
  const auth = await fetchCharacterState(request, activeToken, characterId);
  expect(
    auth.in_combat,
    `Fixture UI refresh refused while in_combat. ${bossLoopSnapshot(auth, 0, 'fixture_refresh')}`,
  ).toBeFalsy();

  const pendingAuth = options?.initData
    ? beginCaptureTelegramAuth(page, options.initData)
    : null;
  await page.reload({ waitUntil: 'domcontentloaded', timeout: 30_000 });
  if (pendingAuth) {
    activeToken = await pendingAuth;
    if (options?.tokenRef) options.tokenRef.current = activeToken;
  }
  await resolveAbilityChoiceIfPresent(page);
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 8_000 }).catch(() => false)) {
    await continueBtn.click();
  } else {
    const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    await expect(nav).toBeVisible({ timeout: 15_000 });
    await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  }

  // After fixture mutations there are events → DM peek + journal; empty world stage alone is not enough.
  await expect
    .poll(async () => adventurePlaySurfaceVisible(page), { timeout: 30_000 })
    .toBe(true);
  await waitForAdventureComposerReady(page);

  // Combat deck must not appear — we reloaded out of combat on purpose.
  await expect(page.getByRole('group', { name: COMBAT_ACTIONS })).toHaveCount(0);

  // World-stage location title (combat badge is separate; Scene Context is situation, not place).
  if (options?.expectLocation) {
    await expect(playLocationHeading(page, options.expectLocation)).toBeVisible({ timeout: 20_000 });
  }

  if (options?.expectChip) {
    const chip = page.locator('.suggested-actions-row button').filter({ hasText: options.expectChip });
    try {
      await expect(chip.first()).toBeVisible({ timeout: 20_000 });
    } catch (error) {
      const fresh = await fetchCharacterState(request, activeToken, characterId);
      const chipLabels = await page.locator('.suggested-actions-row button').allTextContents().catch(() => []);
      const headingText = (
        (await page.getByRole('heading').first().textContent().catch(() => '')) || ''
      ).trim();
      await page.screenshot({
        path: `test-results/fixture-refresh-missing-chip-${characterId.slice(0, 8)}.png`,
        fullPage: true,
      }).catch(() => undefined);
      throw new Error(
        `UI did not render expected chip after fixture refresh. `
        + `heading="${headingText}" chips=[${chipLabels.join(' | ')}] `
        + `${bossLoopSnapshot(fresh, 0, 'missing_chip')} `
        + `detail=${error instanceof Error ? error.message : String(error)}`,
      );
    }
  }

  return fetchCharacterState(request, activeToken, characterId);
}

/**
 * After API/fixture mutations that put the hero into combat, force the Mini App to
 * show the combat deck. Unlike syncCombatOrAdventurePlay, this never treats a stale
 * Adventure Journal mount as synchronized while authoritative in_combat is true.
 *
 * If the combat deck is already visible, keeps it (no blind reload mid-fight).
 */
export async function refreshCombatUiAfterFixtureMutation(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  const auth = await fetchCharacterState(request, token, characterId);
  expect(
    auth.in_combat,
    `Combat UI refresh refused while not in_combat. ${bossLoopSnapshot(auth, 0, 'combat_fixture_refresh')}`,
  ).toBeTruthy();

  const combatDeck = page.getByRole('group', { name: COMBAT_ACTIONS });
  if (await combatDeck.isVisible().catch(() => false)) {
    return auth;
  }

  await page.reload({ waitUntil: 'domcontentloaded', timeout: 30_000 });
  const continueBtn = page.getByRole('button', { name: /Continue adventure|Pokračovat/i });
  if (await continueBtn.isVisible({ timeout: 8_000 }).catch(() => false)) {
    await continueBtn.click();
  } else {
    const nav = page.getByRole('navigation', { name: /Main navigation|Hlavní navigace/i });
    await expect(nav).toBeVisible({ timeout: 15_000 });
    await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();
  }

  try {
    await expect(combatDeck).toBeVisible({ timeout: 30_000 });
  } catch (error) {
    const fresh = await fetchCharacterState(request, token, characterId);
    const chipLabels = await page.locator('.suggested-actions-row button').allTextContents().catch(() => []);
    const headingText = (
      (await page.getByRole('heading').first().textContent().catch(() => '')) || ''
    ).trim();
    await page.screenshot({
      path: `test-results/fixture-refresh-missing-combat-deck-${characterId.slice(0, 8)}.png`,
      fullPage: true,
    }).catch(() => undefined);
    throw new Error(
      `UI did not render combat deck after in-combat fixture refresh. `
      + `heading="${headingText}" chips=[${chipLabels.join(' | ')}] `
      + `${bossLoopSnapshot(fresh, 0, 'missing_combat_deck')} `
      + `detail=${error instanceof Error ? error.message : String(error)}`,
    );
  }

  return fetchCharacterState(request, token, characterId);
}

/**
 * One player combat turn for ghoul paralysis hunt — stream-bound clicks, advance into melee, Sprint 25 end turn.
 */
export async function ghoulUiPlayerCombatTurn(
  page: Page,
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const state = await fetchCharacterState(request, token, characterId);
  if (!state.in_combat || state.combat_turn !== 'player') return;

  const deck = page.getByRole('group', { name: COMBAT_DECK });
  if (!(await deck.isVisible().catch(() => false))) {
    // Authoritative in_combat already checked above — force deck after fixture/API drift.
    await refreshCombatUiAfterFixtureMutation(page, request, token, characterId);
  }
  await expect(deck).toBeVisible({ timeout: 8_000 });

  const flags = state.combat_flags ?? {};
  const distance = combatDistanceFt(state);
  const advance = deck.getByRole('button', { name: ADVANCE_BTN });
  const attack = deck.getByRole('button', { name: ATTACK_BTN });
  const end = deck.getByRole('button', { name: END_TURN_BTN });
  const decline = deck.getByRole('button', { name: DECLINE_REACTION });

  if (await decline.isEnabled().catch(() => false)) {
    await clickCombatDeckButtonAwaitState(page, request, token, characterId, DECLINE_REACTION, 'decline_reaction');
    return;
  }

  if (!flags.action_used && distance > MELEE_REACH_FT && await advance.isEnabled().catch(() => false)) {
    await clickCombatDeckButtonAwaitState(page, request, token, characterId, ADVANCE_BTN, 'advance');
    return;
  }

  if (!flags.action_used && await attack.isEnabled().catch(() => false)) {
    await clickCombatDeckButtonAwaitState(page, request, token, characterId, ATTACK_BTN, 'attack');
    if (await endCombatTurnViaUiIfSpent(page, request, token, characterId)) {
      return;
    }
  }

  if (await end.isEnabled().catch(() => false)) {
    await clickCombatDeckButtonAwaitState(page, request, token, characterId, END_TURN_BTN, 'end_turn');
  }
}

/** API prep only — lands in ghoul combat with player turn (UI loop still drives attacks). */
export async function startGhoulCombatForUi(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await recoverForGhoulEncounter(request, token, characterId, 8);
  let state = await fetchCharacterState(request, token, characterId);
  if (state.in_combat) {
    await waitForPlayerCombatTurn(request, token, characterId);
    return state;
  }
  for (let attempt = 0; attempt < 8; attempt += 1) {
    await postCombatAttack(request, token, characterId, 'ghoul');
    state = await fetchCharacterState(request, token, characterId);
    if (state.in_combat && /ghoul/i.test(state.combatant?.name ?? '')) {
      await waitForPlayerCombatTurn(request, token, characterId);
      return state;
    }
    if (state.in_combat) {
      await leaveCombatIfNeeded(request, token, characterId, 40);
    }
  }
  state = await fetchCharacterState(request, token, characterId);
  if (!state.in_combat || !/ghoul/i.test(state.combatant?.name ?? '')) {
    throw new Error(
      `Ghoul prep: failed to open ghoul combat via engine.\n${JSON.stringify({
        location: state.location,
        in_combat: state.in_combat,
        combatant: state.combatant?.name,
      })}`,
    );
  }
  await waitForPlayerCombatTurn(request, token, characterId);
  return state;
}

export async function travelToPitViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  for (const step of [
    'travel to The Sunken Corridor',
    'travel to The Vault of Echoes',
    "travel to The Bell Warden's Pit",
  ]) {
    await postGameAction(request, token, characterId, step);
  }
}

export async function completeVaultDescentViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
  options?: { requireStoryAward?: boolean },
) {
  for (const step of ['travel to The Vault of Echoes']) {
    await postGameAction(request, token, characterId, step);
  }
  for (let round = 0; round < 40; round += 1) {
    const state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.vault_first_descent_story_awarded) break;
    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
      continue;
    }
    if (state.in_combat) {
      const foe = state.combatant?.name ?? 'Kobold skirmisher';
      await postCombatAttack(request, token, characterId, foe);
      continue;
    }
    // Re-enter for scripted descent — do not survey-grind for XP.
    await postGameAction(request, token, characterId, 'travel to The Sunken Corridor');
    await postGameAction(request, token, characterId, 'travel to The Vault of Echoes');
  }
  const final = await fetchCharacterState(request, token, characterId);
  expect(final.level, `Vault descent should reach L3+ without survey grind, got L${final.level}`).toBeGreaterThanOrEqual(3);
  if (options?.requireStoryAward !== false) {
    expect(final.quest_flags?.vault_first_descent_story_awarded).toBe(true);
  }
}

async function ensureAtBellWardenPit(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  const pitPattern = /Bell Warden|Pit|Jáma strážce/i;
  let state = await fetchCharacterState(request, token, characterId);
  if (pitPattern.test(state.location)) return;

  const routes: string[] = [];
  if (!/Vault of Echoes|Krypt echa/i.test(state.location)) {
    if (!/Sunken Corridor|Potopen/i.test(state.location)) {
      routes.push('travel to The Sunken Corridor');
    }
    routes.push('travel to The Vault of Echoes');
  }
  routes.push("travel to The Bell Warden's Pit");
  for (const step of routes) {
    await postGameAction(request, token, characterId, step);
  }
  state = await fetchCharacterState(request, token, characterId);
  expect(pitPattern.test(state.location)).toBeTruthy();
}

function atBellWardenPit(state: CharacterSnapshot): boolean {
  return /Bell Warden|Pit|Jáma/i.test(state.location ?? '');
}

/** Engine boss loop diagnostic line for E2E failure reports. */
export function bossLoopSnapshot(state: CharacterSnapshot, round: number, lastAction: string): string {
  const flags = state.quest_flags ? Object.entries(state.quest_flags).filter(([, v]) => v).map(([k]) => k) : [];
  return [
    `round=${round}`,
    `action=${lastAction}`,
    `hp=${state.hp}/${state.max_hp}`,
    `level=${state.level}`,
    `in_combat=${state.in_combat}`,
    `combat_turn=${state.combat_turn ?? '-'}`,
    `combat_round=${state.combat_round ?? '-'}`,
    `foe=${state.combatant?.name ?? '-'} hp=${state.combatant?.hp ?? '-'}/${state.combatant?.max_hp ?? '-'}`,
    `location=${state.location}`,
    `flags=${flags.join(',') || '-'}`,
  ].join(' ');
}

function bellWardenHealTarget(maxHp: number): number {
  return Math.max(10, Math.floor(maxHp * 0.5));
}

function atSafeRestHub(state: CharacterSnapshot): boolean {
  return /Whispering Cellar|Shrine of the Forgotten|Goblin Market/i.test(state.location ?? '');
}

async function travelToSafeRestHub(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  let state = await fetchCharacterState(request, token, characterId);
  if (atSafeRestHub(state)) return;
  // Pit connects to Vault only — cannot jump straight to the Sunken Corridor.
  if (atBellWardenPit(state)) {
    await travelToLocation(request, token, characterId, 'The Vault of Echoes');
    state = await fetchCharacterState(request, token, characterId);
  }
  if (LOCATION_WAIT['The Vault of Echoes']!.test(state.location ?? '')) {
    await travelToLocation(request, token, characterId, 'The Sunken Corridor');
    state = await fetchCharacterState(request, token, characterId);
  }
  if (!atSafeRestHub(state)) {
    await travelToLocation(request, token, characterId, 'The Whispering Cellar');
  }
}

async function healCharacterToFullForBossFixture(
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  await leaveCombatIfNeeded(request, token, characterId, 24);
  for (let attempt = 0; attempt < 10; attempt += 1) {
    let state = await fetchCharacterState(request, token, characterId);
    const maxHp = state.max_hp ?? 12;
    if ((state.hp ?? 0) >= maxHp) return state;

    if (isMvpCombatDefeatRecovery(state) || (state.hp ?? 1) <= 1) {
      await reviveIfFallen(request, token, characterId);
      state = await fetchCharacterState(request, token, characterId);
      if ((state.hp ?? 0) < (state.max_hp ?? 12) && atSafeRestHub(state)) {
        await postGameAction(request, token, characterId, 'long rest');
      }
      continue;
    }
    if (!atSafeRestHub(state)) {
      await travelToSafeRestHub(request, token, characterId);
      continue;
    }
    await stabilizeForBellWardenFight(request, token, characterId, true);
    state = await fetchCharacterState(request, token, characterId);
    if ((state.hp ?? 0) < maxHp) {
      await postGameAction(request, token, characterId, 'long rest');
      state = await fetchCharacterState(request, token, characterId);
    }
    if ((state.hp ?? 0) < maxHp && (state.gold ?? 0) >= 45) {
      if (!LOCATION_WAIT['The Goblin Market']!.test(state.location ?? '')) {
        await travelToLocation(request, token, characterId, 'The Goblin Market');
      }
      for (let buy = 0; buy < 2 && (state.gold ?? 0) >= 45 && (state.hp ?? 0) < maxHp; buy += 1) {
        await postGameAction(request, token, characterId, 'buy healing potion');
        state = await fetchCharacterState(request, token, characterId);
      }
      const inv = state.inventory ?? [];
      if (inv.some(item => /potion/i.test(item)) && (state.hp ?? 0) < maxHp) {
        await postGameAction(request, token, characterId, 'drink potion');
        state = await fetchCharacterState(request, token, characterId);
      }
    }
    if ((state.hp ?? 0) < maxHp) {
      await postGameAction(request, token, characterId, 'short rest');
    }
  }
  const final = await fetchCharacterState(request, token, characterId);
  throw new Error(
    `Bell Warden UI heal fixture failed before travel. ${bossLoopSnapshot(final, 0, 'heal_failed')}`,
  );
}

/** Full HP at pit before Bell Warden UI fight (fixture only). */
export async function prepareBellWardenUiFight(
  request: APIRequestContext,
  token: string,
  characterId: string,
): Promise<CharacterSnapshot> {
  for (let attempt = 0; attempt < 8; attempt += 1) {
    await healCharacterToFullForBossFixture(request, token, characterId);
    await leaveCombatIfNeeded(request, token, characterId, 24);
    if (!atBellWardenPit(await fetchCharacterState(request, token, characterId))) {
      await ensureAtBellWardenPit(request, token, characterId);
      await leaveCombatIfNeeded(request, token, characterId, 24);
    }

    const state = await fetchCharacterState(request, token, characterId);
    const maxHp = state.max_hp ?? 12;
    const ready = (state.hp ?? 0) === maxHp
      && atBellWardenPit(state)
      && !state.in_combat
      && state.level >= 3
      && Boolean(state.quest_flags?.vault_unlocked);
    if (ready) return state;
  }
  const final = await fetchCharacterState(request, token, characterId);
  throw new Error(
    `Bell Warden UI prep failed: expected full HP at pit. ${bossLoopSnapshot(final, 0, 'prep_failed')}`,
  );
}

async function stabilizeForBellWardenFight(
  request: APIRequestContext,
  token: string,
  characterId: string,
  fullHeal = false,
) {
  for (let attempt = 0; attempt < 6; attempt += 1) {
    let state = await fetchCharacterState(request, token, characterId);
    const maxHp = state.max_hp ?? 12;
    const target = fullHeal ? maxHp : bellWardenHealTarget(maxHp);
    if ((state.hp ?? 1) >= target) return;

    const safeHub = /Whispering Cellar|Shrine of the Forgotten|Goblin Market/i.test(state.location ?? '');
    if (!safeHub) {
      await postGameAction(request, token, characterId, 'travel to The Whispering Cellar');
      state = await fetchCharacterState(request, token, characterId);
    }
    if (/Whispering Cellar|Shrine of the Forgotten|Goblin Market/i.test(state.location ?? '')) {
      await postGameAction(request, token, characterId, 'long rest');
      state = await fetchCharacterState(request, token, characterId);
      if ((state.hp ?? 1) >= target) return;
    }
    const hpBefore = state.hp ?? 1;
    if (state.second_wind_available) {
      await postGameAction(request, token, characterId, 'use second wind');
      state = await fetchCharacterState(request, token, characterId);
      if ((state.hp ?? 1) >= target) return;
    }
    if ((state.hp ?? 1) <= hpBefore) {
      await postGameAction(request, token, characterId, 'take a breather');
      state = await fetchCharacterState(request, token, characterId);
    }
    if ((state.hp ?? 1) < target) {
      await postGameAction(request, token, characterId, 'drink potion');
    }
  }
}

export async function completeBossViaEngine(
  request: APIRequestContext,
  token: string,
  characterId: string,
) {
  await ensureAtBellWardenPit(request, token, characterId);
  let state = await fetchCharacterState(request, token, characterId);
  expect(state.level, `Bell Warden requires level 3+, got L${state.level}`).toBeGreaterThanOrEqual(3);
  await stabilizeForBellWardenFight(request, token, characterId);

  const diag: string[] = [];
  let lastAction = 'init';
  let priorFoeHp: number | undefined;
  let noProgress = 0;

  for (let round = 0; round < 48; round += 1) {
    state = await fetchCharacterState(request, token, characterId);
    if (state.quest_flags?.chapter_one_complete) return;
    if ((state.hp ?? 1) <= 0) {
      await reviveIfFallen(request, token, characterId);
      await stabilizeForBellWardenFight(request, token, characterId);
      await ensureAtBellWardenPit(request, token, characterId);
      lastAction = 'revive';
      diag.push(bossLoopSnapshot(state, round, lastAction));
      continue;
    }
    if (!atBellWardenPit(state)) {
      if (/Whispering Cellar|Shrine|Forgotten/i.test(state.location ?? '')) {
        await stabilizeForBellWardenFight(request, token, characterId);
      }
      await ensureAtBellWardenPit(request, token, characterId);
      lastAction = 'travel_to_pit';
      continue;
    }

    const maxHp = state.max_hp ?? 12;
    const heroHp = state.hp ?? 1;
    const healTarget = bellWardenHealTarget(maxHp);

    if (state.in_combat) {
      const foeHp = state.combatant?.hp;
      if (priorFoeHp !== undefined && foeHp !== undefined && foeHp >= priorFoeHp) noProgress += 1;
      else if (foeHp !== undefined && priorFoeHp !== undefined && foeHp < priorFoeHp) noProgress = 0;
      priorFoeHp = foeHp;
      expect(
        noProgress,
        `Engine boss no foe-HP progress (${noProgress}). ${bossLoopSnapshot(state, round, lastAction)}`,
      ).toBeLessThan(12);

      await resolvePendingReactionForE2E(request, token, characterId);
      if (state.action_surge_available && (state.combatant?.hp ?? 99) > 12) {
        lastAction = 'action surge';
        await postGameAction(request, token, characterId, 'action surge');
        await closeCombatTurnIfStalled(request, token, characterId);
      }
      if (heroHp <= 6 && heroHp < maxHp - 2) {
        const beforeHp = heroHp;
        lastAction = 'drink potion';
        await postGameAction(request, token, characterId, 'drink potion');
        await closeCombatTurnIfStalled(request, token, characterId);
        const afterPotion = await fetchCharacterState(request, token, characterId);
        if ((afterPotion.hp ?? 0) > beforeHp + 1) {
          diag.push(bossLoopSnapshot(afterPotion, round, lastAction));
        }
      }
      const foe = state.combatant?.name ?? 'Bell Warden';
      lastAction = `attack ${foe}`;
      await postCombatAttack(request, token, characterId, foe);
      diag.push(bossLoopSnapshot(await fetchCharacterState(request, token, characterId), round, lastAction));
      continue;
    }

    if (heroHp < healTarget) {
      lastAction = 'stabilize';
      const hpBeforeStabilize = heroHp;
      await stabilizeForBellWardenFight(request, token, characterId);
      const afterStabilize = await fetchCharacterState(request, token, characterId);
      diag.push(bossLoopSnapshot(afterStabilize, round, lastAction));
      if ((afterStabilize.hp ?? 1) <= hpBeforeStabilize && (afterStabilize.hp ?? 1) < healTarget) {
        lastAction = 'attack the Bell Warden (low hp)';
      } else {
        continue;
      }
    }
    lastAction = 'attack the Bell Warden';
    await postGameAction(request, token, characterId, 'attack the Bell Warden');
    const afterEngage = await fetchCharacterState(request, token, characterId);
    diag.push(bossLoopSnapshot(afterEngage, round, lastAction));
  }
  const final = await fetchCharacterState(request, token, characterId);
  const tail = diag.slice(-12).join('\n');
  expect(
    final.quest_flags?.chapter_one_complete,
    `Bell Warden engine loop ended without chapter_one_complete after 48 turns `
      + `(level ${final.level}, hp ${final.hp}, in_combat ${final.in_combat}).\nRecent:\n${tail}`,
  ).toBe(true);
}

export { apiTelegramToken };
