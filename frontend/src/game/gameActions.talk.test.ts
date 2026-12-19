import { describe, expect, it } from 'vitest';
import type { Character, ScenePackage } from '../types';
import {
  buildQuickActions,
  playActionChips,
  resolveNpcTalkAction,
  resolveQuestBossAction,
  resolveQuestTravelAction,
} from './gameActions';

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
  location: 'The Whispering Cellar',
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

describe('Talk quick action', () => {
  it('does not default Talk to listen for movement without an NPC', () => {
    const quick = buildQuickActions(base, [], [], t, false, false);
    const talk = quick.find(item => item.id === 'talk');
    expect(talk?.action).toBeUndefined();
    expect(talk?.mode).toBe('focus');
    expect(talk?.action).not.toBe('listen for movement');
  });

  it('does not surface listen-for-movement as a quick chip', () => {
    const chips = playActionChips(base, [], [], t, false, false);
    expect(chips.some(chip => (chip.action ?? '').includes('listen for movement'))).toBe(false);
  });

  it('offers Caldus dialogue only at the shrine with the right flags', () => {
    const scene_package: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_v1',
      scene_id: 'shrine.talk',
      location_id: 'The Shrine of the Forgotten',
      ui_suggestions: [],
      npcs_present: [
        {
          npc_id: 'caldus',
          display_name: 'Caldus',
          role: 'caretaker',
          talk_available: true,
          talk_action_hint: 'talk to Caldus about the shrine bell',
        },
      ],
      interactions: [
        {
          interaction_id: 'shrine.talk_caldus_bell',
          label: 'Talk to Caldus about the shrine bell',
          category: 'quest',
          suggested_action_text: 'talk to Caldus about the shrine bell',
        },
      ],
    };
    const shrine: Character = {
      ...base,
      location: 'The Shrine of the Forgotten',
      quest_flags: {},
      scene_package,
    };
    const npc = resolveNpcTalkAction(shrine, t);
    expect(npc?.action).toBe('talk to Caldus about the shrine bell');

    const quick = buildQuickActions(shrine, [], [], t, false, false);
    expect(quick.find(item => item.id === 'talk')?.action).toBe('talk to Caldus about the shrine bell');
  });

  it('offers bluff Nib after persuasion fails at the market', () => {
    const scene_package: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_v1',
      scene_id: 'market.talk',
      location_id: 'The Goblin Market',
      ui_suggestions: [],
      npcs_present: [
        {
          npc_id: 'nib',
          display_name: 'Nib',
          role: 'trader',
          talk_available: true,
          talk_action_hint: 'ask Nib about the shrine bell; bluff',
        },
      ],
      interactions: [
        {
          interaction_id: 'market.bluff_nib_bell',
          label: 'Bluff Nib',
          category: 'talk',
          suggested_action_text: 'ask Nib about the shrine bell; bluff',
        },
      ],
    };
    const market: Character = {
      ...base,
      location: 'The Goblin Market',
      quest_flags: { bell_quest_accepted: true, nib_bell_persuasion_failed: true },
      skill_proficiencies: ['Deception'],
      scene_package,
    };
    const npc = resolveNpcTalkAction(market, t);
    expect(npc?.action).toBe('ask Nib about the shrine bell; bluff');
    expect(npc?.label).toBe('Bluff Nib');
  });

  it('labels Mara deeper-pulse ask instead of generic Talk to Mara', () => {
    const scene_package: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_v1',
      scene_id: 'corridor.talk',
      location_id: 'The Sunken Corridor',
      ui_suggestions: [],
      npcs_present: [
        {
          npc_id: 'mara',
          display_name: 'Mara',
          role: 'guide',
          talk_available: true,
          talk_action_hint: 'ask Mara about the deeper pulse',
        },
      ],
      interactions: [
        {
          interaction_id: 'corridor.ask_mara_deeper_pulse',
          label: 'Ask Mara about the deeper pulse',
          category: 'talk',
          suggested_action_text: 'ask Mara about the deeper pulse',
          outcomes_summary: 'Mara names the silt-heart under the ferry stones.',
        },
      ],
    };
    const corridor: Character = {
      ...base,
      location: 'The Sunken Corridor',
      quest_flags: { echo_ward_complete: true },
      scene_package,
    };
    const npc = resolveNpcTalkAction(corridor, t);
    expect(npc?.action).toBe('ask Mara about the deeper pulse');
    expect(npc?.label).toBe('Ask Mara about the deeper pulse');
  });

  it('offers vault follow-up at the shrine after the bell is returned', () => {
    const scene_package: ScenePackage = {
      schema_version: 1,
      content_version: 'chapter_one_v1',
      scene_id: 'shrine.talk',
      location_id: 'The Shrine of the Forgotten',
      ui_suggestions: [],
      npcs_present: [
        {
          npc_id: 'caldus',
          display_name: 'Caldus',
          role: 'caretaker',
          talk_available: true,
          talk_action_hint: 'talk to Caldus about the vault of echoes',
        },
      ],
      interactions: [
        {
          interaction_id: 'shrine.talk_caldus_vault',
          label: 'Ask Caldus about the Vault',
          category: 'quest',
          suggested_action_text: 'talk to Caldus about the vault of echoes',
        },
      ],
    };
    const shrine: Character = {
      ...base,
      location: 'The Shrine of the Forgotten',
      quest_flags: { bell_quest_complete: true },
      scene_package,
    };
    const npc = resolveNpcTalkAction(shrine, t);
    expect(npc?.action).toBe('talk to Caldus about the vault of echoes');
  });

  it('suggests quest travel from corridor to the shrine before the bell quest is accepted', () => {
    const hero: Character = { ...base, location: 'The Sunken Corridor', quest_flags: {} };
    const locations = [
      {
        name: 'The Whispering Cellar',
        connections: ['The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Sunken Corridor',
        connections: ['The Shrine of the Forgotten', 'The Whispering Cellar'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Shrine of the Forgotten',
        connections: ['The Goblin Market', 'The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
    ];
    const travel = resolveQuestTravelAction(hero, locations, t);
    expect(travel?.action).toBe('travel to The Shrine of the Forgotten');
    const chips = playActionChips(hero, [], locations, t, false, false);
    expect(chips.some(c => c.action === 'travel to The Shrine of the Forgotten')).toBe(true);
  });

  it('suggests quest travel from cellar toward corridor before the bell quest is accepted', () => {
    const hero: Character = { ...base, quest_flags: {} };
    const locations = [
      {
        name: 'The Whispering Cellar',
        connections: ['The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Sunken Corridor',
        connections: ['The Shrine of the Forgotten', 'The Whispering Cellar'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Shrine of the Forgotten',
        connections: ['The Goblin Market', 'The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
    ];
    const travel = resolveQuestTravelAction(hero, locations, t);
    expect(travel?.action).toBe('travel to The Sunken Corridor');
    const chips = playActionChips(hero, [], locations, t, false, false);
    expect(chips.some(c => c.action === 'travel to The Sunken Corridor')).toBe(true);
  });

  it('suggests one-hop travel toward Goblin Market after the bell quest is accepted', () => {
    const hero: Character = {
      ...base,
      quest_flags: { bell_quest_accepted: true },
    };
    const locations = [
      {
        name: 'The Whispering Cellar',
        connections: ['The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Sunken Corridor',
        connections: ['The Shrine of the Forgotten', 'The Whispering Cellar', 'The Goblin Market'],
        arrival_beat: '',
        encounter_pool: [],
      },
      {
        name: 'The Goblin Market',
        connections: ['The Sunken Corridor'],
        arrival_beat: '',
        encounter_pool: [],
      },
    ];
    expect(resolveQuestTravelAction(hero, locations, t)?.action).toBe('travel to The Sunken Corridor');
  });

  it('hides Bell Warden chip below level 3 even at the pit', () => {
    const early: Character = {
      ...base,
      level: 2,
      location: "The Bell Warden's Pit",
      quest_flags: { vault_unlocked: true },
    };
    expect(resolveQuestBossAction(early, t)).toBeNull();
    const chips = playActionChips(early, [], [], t, false, false);
    expect(chips.some(c => c.action === 'attack the Bell Warden')).toBe(false);
  });

  it('offers Bell Warden attack chip in the pit at level 3+ when the vault is unlocked', () => {
    const pit: Character = {
      ...base,
      level: 3,
      location: "The Bell Warden's Pit",
      quest_flags: { vault_unlocked: true },
    };
    const boss = resolveQuestBossAction(pit, t);
    expect(boss?.action).toBe('attack the Bell Warden');
    const chips = playActionChips(pit, [], [], t, false, false);
    expect(chips.some(c => c.action === 'attack the Bell Warden')).toBe(true);
  });
});
