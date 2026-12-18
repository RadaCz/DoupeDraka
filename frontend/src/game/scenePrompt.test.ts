import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import { scenePrompt } from './gameActions';

const t = (value: string) => value;

const base: Character = {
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
  location: 'The Shrine of the Forgotten',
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
};

describe('scenePrompt', () => {
  it('prefers engine objective_hint from quest_context', () => {
    const hero: Character = {
      ...base,
      quest_flags: { bell_quest_complete: true },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'shrine',
        location_id: 'The Shrine of the Forgotten',
        ui_suggestions: [],
        quest_context: {
          objective_hint: 'Caldus is ready to name the vault path — ask him about the Vault of Echoes.',
          objective_location: 'The Shrine of the Forgotten',
        },
      },
    };
    expect(scenePrompt(hero, [], t)).toContain('Vault of Echoes');
  });

  it('uses opening objective in the cellar without a flag tree', () => {
    const hero: Character = {
      ...base,
      location: 'The Whispering Cellar',
      quest_flags: {},
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'cellar',
        location_id: 'The Whispering Cellar',
        ui_suggestions: [],
        quest_context: {
          objective_hint: 'Explore the cellar and follow clues deeper underground.',
        },
      },
    };
    expect(scenePrompt(hero, [], t)).toContain('cellar');
  });

  it('coaches Echo Ward journey after accept without opening Quests', () => {
    const hero: Character = {
      ...base,
      quest_flags: {
        chapter_one_complete: true,
        green_hand_campaign_complete: true,
        echo_ward_quest_offered: true,
        echo_ward_quest_accepted: true,
      },
    };
    expect(scenePrompt(hero, [{ id: 1, character_id: 'c1', action: 'travel', result: 'You arrive.', created_at: '' }], t))
      .toMatch(/Forgotten Crypt/i);
  });
});