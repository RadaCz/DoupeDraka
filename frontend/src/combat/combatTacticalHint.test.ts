import { describe, expect, it } from 'vitest';
import type { Character, Spell } from '../types';
import { buildTacticalCombatHint } from './combatTacticalHint';

const identityT = (key: string) => key;

const base: Character = {
  id: '1',
  name: 'Test',
  race: 'human',
  character_class: 'fighter',
  abilities: {},
  level: 1,
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'Cellar',
  in_combat: true,
  combat_turn: 'player',
  combatant: { name: 'Kobold skirmisher', hp: 5, max_hp: 5, armor_class: 12 },
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'str',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
  speed: 30,
  combat_flags: {},
  combat_tactics: {
    distance_ft: 60,
    movement_remaining_ft: 30,
    speed_ft: 30,
    weapon_range: {
      can_attack: false,
      weapon_key: 'longsword',
      weapon_type: 'melee',
      normal_ft: 5,
    },
  },
};

const fireBoltSpell: Spell = {
  name: 'Fire Bolt',
  level: 0,
  school: 'evocation',
  text: '',
  effect_modeled: true,
};

describe('buildTacticalCombatHint', () => {
  it('explains kobold 60 ft melee closure with sprint when action available', () => {
    const hint = buildTacticalCombatHint(base, 'en', identityT, []);
    expect(hint).toMatch(/sprint adds 30 ft/);
    expect(hint).toMatch(/can reach melee/);
  });

  it('notes action spent when closure impossible without sprint', () => {
    const spent: Character = {
      ...base,
      combat_flags: { action_used: true },
    };
    const hint = buildTacticalCombatHint(spent, 'en', identityT, []);
    expect(hint).toMatch(/move and sprint not enough/);
    expect(hint).toContain('action spent — sprint unavailable');
    expect(hint).not.toMatch(/sprint adds/);
  });

  it('reports gap when move plus sprint insufficient', () => {
    const far: Character = {
      ...base,
      combat_tactics: {
        ...base.combat_tactics!,
        distance_ft: 120,
        movement_remaining_ft: 30,
        speed_ft: 30,
      },
    };
    const hint = buildTacticalCombatHint(far, 'en', identityT, []);
    expect(hint).toMatch(/move and sprint not enough/);
    expect(hint).toMatch(/55 ft left/);
  });

  it('when move is zero but sprint can close gap, recommends sprint', () => {
    const noMove: Character = {
      ...base,
      combat_tactics: {
        ...base.combat_tactics!,
        distance_ft: 25,
        movement_remaining_ft: 0,
      },
    };
    const hint = buildTacticalCombatHint(noMove, 'en', identityT, []);
    expect(hint).toContain('use sprint (no movement left)');
    expect(hint).toMatch(/can reach melee/);
  });

  it('recommends spell only when API can_cast and catalog modeled', () => {
    const wizard: Character = {
      ...base,
      character_class: 'wizard',
      combat_tactics: {
        ...base.combat_tactics!,
        spells: [{ name: 'Fire Bolt', range_ft: 120, can_cast: true }],
      },
    };
    const hint = buildTacticalCombatHint(wizard, 'en', identityT, [fireBoltSpell]);
    expect(hint).toMatch(/cast Fire Bolt at range/i);
  });

  it('does not invent spells when can_cast but no catalog entry', () => {
    const wizard: Character = {
      ...base,
      character_class: 'wizard',
      combat_tactics: {
        ...base.combat_tactics!,
        spells: [{ name: 'Fire Bolt', range_ft: 120, can_cast: true }],
      },
    };
    const hint = buildTacticalCombatHint(wizard, 'en', identityT, []);
    expect(hint).toMatch(/Combat hint: foe/);
    expect(hint).not.toMatch(/cast Fire Bolt/i);
  });

  it('returns safe fallback when combat_tactics missing', () => {
    const noTactics: Character = { ...base, combat_tactics: undefined };
    expect(buildTacticalCombatHint(noTactics, 'en', identityT, [])).toBe(
      'Combat tactics unavailable. Use movement and range actions below.',
    );
  });
});