import { readCombatEconomy, spellEconomySlot } from '../combat/combatEconomy';
import type { Character, Spell } from '../types';

/** Spells that require a combat target in action text (mirrors combat + composer). */
export const DAMAGE_TARGET_SPELLS = new Set([
  'Burning Hands',
  'Eldritch Blast',
  'Fire Bolt',
  'Guiding Bolt',
  'Inflict Wounds',
  'Magic Missile',
  'Sacred Flame',
  'Scorching Ray',
  'Sleep',
  'Thunderwave',
  'Vicious Mockery',
  'Acid Splash',
  'Chill Touch',
  'Poison Spray',
  'Ray of Frost',
  'Shocking Grasp',
]);

/** Mirrors app/engine/spells.PREPARED_CASTERS */
export const PREPARED_CASTERS = new Set(['cleric', 'druid', 'paladin', 'ranger']);

export const CASTER_CLASSES = new Set([
  'bard', 'cleric', 'druid', 'paladin', 'ranger', 'sorcerer', 'warlock', 'wizard',
]);

const FULL_CASTER_CLASSES = new Set(['bard', 'cleric', 'druid', 'sorcerer', 'wizard']);
const HALF_CASTER_CLASSES = new Set(['paladin', 'ranger']);

export function isCasterClass(characterClass: string): boolean {
  return CASTER_CLASSES.has(characterClass);
}

export function usesPreparedSpells(characterClass: string): boolean {
  return PREPARED_CASTERS.has(characterClass);
}

export function highestSpellLevel(character: Character | null): number {
  if (!character) return 0;
  const level = character.level;
  if (FULL_CASTER_CLASSES.has(character.character_class)) {
    return Math.min(9, Math.ceil(level / 2));
  }
  if (HALF_CASTER_CLASSES.has(character.character_class)) {
    return level < 2 ? 0 : Math.min(5, Math.ceil(level / 4));
  }
  if (character.character_class === 'warlock') {
    return Math.min(5, Math.ceil(level / 2));
  }
  return 0;
}

export function accessibleSpellNames(character: Character): Set<string> {
  // Wizard: prepared list is castable; cantrips in the spellbook remain always available.
  if (String(character.character_class || '').toLowerCase() === 'wizard') {
    const prepared = character.prepared_spells ?? [];
    if (prepared.length > 0) {
      return new Set(prepared);
    }
    // Legacy payloads with empty prepared — fall back to spellbook until engine hydrates.
    return new Set(character.known_spells ?? []);
  }
  return new Set([...(character.known_spells ?? []), ...(character.prepared_spells ?? [])]);
}

const FORGOTTEN_CRYPT_LOCATION = 'The Forgotten Crypt';
const VAULT_LOCATION = 'The Vault of Echoes';

function echoWardResolved(flags: Character['quest_flags']): boolean {
  if (!flags) return false;
  return Boolean(
    flags.echo_ward_bound
    || flags.echo_ward_silenced
    || flags.echo_ward_fought
    || flags.echo_ward_complete,
  );
}

/** Chapter One scene hooks where Detect Magic has a modeled utility outcome (mirrors detect_magic_chapter_one.py). */
export function detectMagicSceneModeled(character: Character): boolean {
  if (character.in_combat) return false;
  if (!accessibleSpellNames(character).has('Detect Magic')) return false;
  const flags = character.quest_flags ?? {};
  const loc = character.location ?? '';

  if (loc === FORGOTTEN_CRYPT_LOCATION) {
    if (
      flags.echo_ward_quest_accepted
      && !flags.echo_ward_studied
      && !echoWardResolved(flags)
    ) {
      return true;
    }
    if (!flags.crypt_relic_claimed && flags.crypt_sarcophagus_inspected) {
      return true;
    }
  }

  if (
    loc === VAULT_LOCATION
    && flags.vault_unlocked
    && !flags.vault_detect_magic_chorus_tip
  ) {
    return true;
  }

  return false;
}

/** True when the composer may send a cast action for this spell (global modeled or scene utility). */
export function spellEffectModeledForPlay(character: Character, spell: Spell): boolean {
  if (spell.effect_modeled) return true;
  if (spell.name === 'Detect Magic') return detectMagicSceneModeled(character);
  return false;
}

export function hasSpellSlots(character: Character): boolean {
  return Object.values(character.max_spell_slots ?? {}).some(count => count > 0);
}

export function slotAvailableForSpell(character: Character, spellLevel: number): boolean {
  if (spellLevel === 0) return true;
  const slots = character.spell_slots ?? {};
  return Object.entries(slots).some(([level, count]) => Number(level) >= spellLevel && count > 0);
}

export type SpellEngineKind =
  | 'attack'
  | 'healing'
  | 'save'
  | 'utility'
  | 'unsupported';

const ENGINE_KIND: Record<string, SpellEngineKind> = {
  Bless: 'utility',
  'Burning Hands': 'save',
  'Cure Wounds': 'healing',
  'Eldritch Blast': 'attack',
  'Fire Bolt': 'attack',
  'Healing Word': 'healing',
  'Mage Armor': 'utility',
  'Magic Missile': 'attack',
  'Misty Step': 'utility',
  Invisibility: 'utility',
  'Scorching Ray': 'attack',
  'Shield of Faith': 'utility',
  Shield: 'utility',
  'Sacred Flame': 'save',
  'Vicious Mockery': 'save',
  'Guiding Bolt': 'attack',
  'Inflict Wounds': 'attack',
  'Thunderwave': 'save',
  Sleep: 'save',
  'Acid Splash': 'save',
  'Chill Touch': 'attack',
  'Poison Spray': 'save',
  'Ray of Frost': 'attack',
  'Shocking Grasp': 'attack',
};

export function spellEngineKind(spell: Spell): SpellEngineKind {
  if (!spell.effect_modeled) return 'unsupported';
  return ENGINE_KIND[spell.name] ?? 'utility';
}

export type HeroSpellRow = {
  spell: Spell;
  known: boolean;
  prepared: boolean;
};

export function heroSpellRows(character: Character, spells: Spell[]): HeroSpellRow[] {
  const known = new Set(character.known_spells ?? []);
  const prepared = new Set(character.prepared_spells ?? []);
  const names = accessibleSpellNames(character);
  return spells
    .filter(spell => names.has(spell.name))
    .sort((a, b) => a.level - b.level || a.name.localeCompare(b.name))
    .map(spell => ({
      spell,
      known: known.has(spell.name),
      prepared: prepared.has(spell.name),
    }));
}

/** Engine-modeled spells the hero knows — combat/sheet “available” list. */
export function heroModeledSpellRows(character: Character, spells: Spell[]): HeroSpellRow[] {
  return heroSpellRows(character, spells).filter(row => row.spell.effect_modeled);
}

/** Story / SRD catalog entries the hero knows but the engine does not cast yet. */
export function heroStoryOnlySpellRows(character: Character, spells: Spell[]): HeroSpellRow[] {
  return heroSpellRows(character, spells).filter(row => !row.spell.effect_modeled);
}

export type CastBlockReasonKey =
  | 'not_modeled'
  | 'not_learned'
  | 'no_slots'
  | 'enemy_turn'
  | 'reaction_only'
  | 'reaction_window'
  | 'needs_combat_target'
  | 'busy'
  | 'action_spent'
  | 'bonus_spent'
  | null;

export function castBlockReasonKey(
  character: Character,
  spell: Spell,
  busy: boolean,
): CastBlockReasonKey {
  if (busy) return 'busy';
  const names = accessibleSpellNames(character);
  if (!names.has(spell.name)) return 'not_learned';
  if (!spellEffectModeledForPlay(character, spell)) return 'not_modeled';
  if (character.in_combat && character.combat_turn === 'enemy') return 'enemy_turn';
  const reactionWindow = character.in_combat && character.combat_turn === 'reaction';
  if (spell.name === 'Shield' && !reactionWindow) return 'reaction_only';
  if (reactionWindow && spell.name !== 'Shield') return 'reaction_window';
  if (spell.level > 0 && !slotAvailableForSpell(character, spell.level)) return 'no_slots';
  if (
    DAMAGE_TARGET_SPELLS.has(spell.name)
    && character.in_combat
    && !character.combatant?.name
  ) {
    return 'needs_combat_target';
  }
  return null;
}

/** Composer spell picker + combat economy (main/bonus action spent). */
export function spellPickerBlockReasonKey(
  character: Character,
  spell: Spell,
  busy: boolean,
): CastBlockReasonKey {
  const base = castBlockReasonKey(character, spell, busy);
  if (base) return base;
  if (!character.in_combat) return null;
  const economy = readCombatEconomy(character);
  const slot = spellEconomySlot(spell.name);
  if (slot === 'action' && !economy.actionAvailable) return 'action_spent';
  if (slot === 'bonus' && !economy.bonusAvailable) return 'bonus_spent';
  return null;
}

/** English keys — translate in UI with t() */
export const CAST_BLOCK_MESSAGES: Record<Exclude<CastBlockReasonKey, null>, string> = {
  busy: 'Wait until the current action finishes.',
  not_learned: 'Your hero has not learned or prepared this spell.',
  not_modeled: 'This spell is in the SRD catalog only. The engine does not spend slots or apply its effect yet.',
  no_slots: 'You have no spell slots available for this spell level.',
  enemy_turn: 'Wait for your turn in combat before casting.',
  reaction_only: 'Shield is available only during an enemy attack reaction window.',
  reaction_window: 'Only Shield can be cast during this reaction window.',
  needs_combat_target: 'This spell needs an enemy target in combat.',
  action_spent: 'You already used your action this turn.',
  bonus_spent: 'You already used your bonus action this turn.',
};

export function buildCastAction(character: Character, spellName: string): string {
  const needsTarget = DAMAGE_TARGET_SPELLS.has(spellName);
  const enemy = character.combatant?.name;
  const target = needsTarget && enemy ? ` at ${enemy}` : '';
  return `cast ${spellName}${target}`;
}

/** Spells the combat deck can fire — same filter as combatActions.modeledCombatSpells */
export function modeledCombatSpells(character: Character, spells: Spell[]): Spell[] {
  const names = accessibleSpellNames(character);
  const reactionOnly = character.combat_turn !== 'reaction' && !character.combat_reaction_pending?.kind;
  return spells
    .filter(spell => names.has(spell.name) && spell.effect_modeled)
    .filter(spell => !(spell.name === 'Shield' && reactionOnly))
    .sort((a, b) => a.level - b.level || a.name.localeCompare(b.name));
}

export function castSpellAction(spellName: string, enemyName: string | undefined): string {
  const needsTarget = DAMAGE_TARGET_SPELLS.has(spellName);
  const target = needsTarget && enemyName ? ` at ${enemyName}` : '';
  return `cast ${spellName}${target}`;
}
