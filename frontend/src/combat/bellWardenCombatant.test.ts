import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import { isBellWardenCombatant, mergeBellWardenChorusFromTurn } from './bellWardenCombatant';

const baseCharacter = (overrides: Partial<Character> = {}): Character => ({
  id: '1',
  name: 'Hero',
  race: 'human',
  character_class: 'fighter',
  level: 5,
  abilities: {},
  hp: 30,
  max_hp: 30,
  armor_class: 16,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: "The Bell Warden's Pit",
  in_combat: true,
  combatant: {
    name: 'Bell Warden',
    hp: 26,
    max_hp: 38,
    armor_class: 16,
  },
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'strength',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
  ...overrides,
});

describe('bellWardenCombatant', () => {
  it('recognizes Bell Warden by name when template_key is missing', () => {
    expect(isBellWardenCombatant({ name: 'Bell Warden', hp: 1, max_hp: 38, armor_class: 16 })).toBe(true);
  });

  it('merges boss_phase 2 from class_facts onto streamed combatant', () => {
    const prev = baseCharacter();
    const incoming = baseCharacter({
      combatant: {
        name: 'Bell Warden',
        template_key: 'bell_warden',
        hp: 12,
        max_hp: 38,
        armor_class: 16,
        boss_phase: 1,
      },
    });
    const merged = mergeBellWardenChorusFromTurn(
      prev,
      incoming,
      ['Combat shift — The Bell Chorus: the Bell Warden\'s shackled bells ring in a deafening chorus!'],
      { boss_phase: 2 },
    );
    expect(merged.combatant?.boss_phase).toBe(2);
    expect(merged.combatant?.template_key).toBe('bell_warden');
    expect(merged.combatant?.hp).toBe(12);
    expect(merged.in_combat).toBe(true);
  });

  it('holds combat UI one frame when chorus and lethal arrive in one turn', () => {
    const prev = baseCharacter();
    const incoming = baseCharacter({ in_combat: false, combatant: null });
    const merged = mergeBellWardenChorusFromTurn(
      prev,
      incoming,
      ['Combat shift — The Bell Chorus: the Bell Warden\'s shackled bells ring in a deafening chorus!'],
      { boss_phase: 2 },
    );
    expect(merged.in_combat).toBe(true);
    expect(merged.combatant?.boss_phase).toBe(2);
  });
});