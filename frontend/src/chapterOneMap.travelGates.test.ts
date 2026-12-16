import { describe, expect, it } from 'vitest';
import { mapLockReason, travelAllowedDestination } from './chapterOneMap';
import type { Character } from './types';

const baseQuests = {};

const heroWithGates = (gates: Record<string, { allowed: boolean; lock_reason?: string | null }>): Character => ({
  id: 'c1',
  name: 'Hero',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: { strength: 10, dexterity: 10, constitution: 10, intelligence: 10, wisdom: 10, charisma: 10 },
  hp: 10,
  max_hp: 10,
  armor_class: 12,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Sunken Corridor',
  in_combat: false,
  combatant: null,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: '',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
  scene_package: {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'corridor',
    location_id: 'The Sunken Corridor',
    ui_suggestions: [],
    quest_context: {
      chapter_one_travel_gates: gates,
    },
  },
});

describe('chapter_one travel gates from quest_context', () => {
  it('prefers package gates over local quest_flags', () => {
    const hero = heroWithGates({
      'The Vault of Echoes': {
        allowed: false,
        lock_reason: 'Engine lock copy',
      },
    });
    expect(travelAllowedDestination('The Vault of Echoes', { vault_unlocked: true }, hero)).toBe(false);
    expect(mapLockReason('The Vault of Echoes', { vault_unlocked: true }, hero)).toBe('Engine lock copy');
  });
});