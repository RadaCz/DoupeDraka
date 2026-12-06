import { describe, expect, it } from 'vitest';
import { sneakAttackCombatStatus } from './combatSneakAttack';
import type { Character } from '../types';

const t = (s: string) => s;

const rogue: Character = {
  id: '1',
  name: 'R',
  race: 'halfling',
  character_class: 'rogue',
  abilities: {},
  level: 3,
  hp: 10,
  max_hp: 10,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'Cellar',
  in_combat: true,
  combat_turn: 'player',
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'int',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
};

describe('sneakAttackCombatStatus', () => {
  it('returns null outside combat or for non-rogues', () => {
    expect(sneakAttackCombatStatus({ ...rogue, in_combat: false }, t)).toBeNull();
    expect(sneakAttackCombatStatus({ ...rogue, character_class: 'fighter' }, t)).toBeNull();
  });

  it('marks ready when attack advantage flag is set', () => {
    const status = sneakAttackCombatStatus(
      { ...rogue, combat_flags: { attack_advantage: true } },
      t,
    );
    expect(status?.ready).toBe(true);
    expect(status?.label).toBe('Sneak Attack ready');
  });

  it('marks spent when sneak_attack_used', () => {
    const status = sneakAttackCombatStatus(
      { ...rogue, combat_flags: { sneak_attack_used: true } },
      t,
    );
    expect(status?.ready).toBe(false);
    expect(status?.label).toBe('Sneak Attack spent');
  });
});