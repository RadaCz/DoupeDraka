import { describe, expect, it } from 'vitest';
import { firstSessionPlayHint } from './gameActions';
import type { Character } from '../types';

const cellarHero: Character = {
  id: '1',
  name: 'Test',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: { strength: 10, dexterity: 10, constitution: 10, intelligence: 10, wisdom: 10, charisma: 10 },
  hp: 10,
  max_hp: 10,
  armor_class: 10,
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
  verbose: true,
};

describe('firstSessionPlayHint', () => {
  const t = (value: string) => value;

  it('guides new cellar heroes toward travel and the shrine', () => {
    const hint = firstSessionPlayHint(cellarHero, t);
    expect(hint).toMatch(/d6/i);
    expect(hint).toMatch(/shrine/i);
    expect(hint).toMatch(/Travel/i);
  });

  it('orients corridor heroes toward the shrine on the first glance', () => {
    const hint = firstSessionPlayHint(
      { ...cellarHero, location: 'The Sunken Corridor' },
      t,
    );
    expect(hint).toMatch(/Shrine of the Forgotten/i);
    expect(hint).toMatch(/Travel/i);
  });

  it('names Fighter tools on the first cellar glance', () => {
    const hint = firstSessionPlayHint(cellarHero, t);
    expect(hint).toMatch(/Fighter/i);
    expect(hint).toMatch(/steel|Strength|force/i);
  });

  it('names Rogue tools on the first cellar glance', () => {
    const hint = firstSessionPlayHint({ ...cellarHero, character_class: 'rogue' }, t);
    expect(hint).toMatch(/Rogue/i);
    expect(hint).toMatch(/stealth|tools|Dexterity/i);
  });

  it('returns null in combat', () => {
    expect(firstSessionPlayHint({ ...cellarHero, in_combat: true }, t)).toBeNull();
  });

  it('orients after Green Hand coda toward Echo Ward offer at the shrine', () => {
    const hint = firstSessionPlayHint(
      {
        ...cellarHero,
        location: 'The Shrine of the Forgotten',
        quest_flags: {
          chapter_one_complete: true,
          green_hand_campaign_complete: true,
          echo_ward_quest_offered: true,
        },
      },
      t,
    );
    expect(hint).toMatch(/Ask Caldus about the Echo Ward/i);
    expect(hint).toMatch(/Green Hand coin/i);
  });

  it.each([
    ['fighter', 'cellar.panel_force', 'Strength'],
    ['rogue', 'cellar.panel_thieves_tools', "thieves' tools"],
    ['cleric', 'cellar.panel_guidance', 'Guidance'],
    ['wizard', 'cellar.panel_mage_hand', 'Mage Hand'],
  ])('only recommends the %s approach while the scene offers it', (klass, interaction, ability) => {
    const hero = { ...cellarHero, character_class: klass };
    const scene = {
      schema_version: 1, content_version: 'chapter_one_slice_v1',
      scene_id: 'cellar', location_id: hero.location, ui_suggestions: [],
    };
    const offered = [{ interaction_id: interaction, label: ability, category: 'manipulate' }];
    expect(firstSessionPlayHint({ ...hero, scene_package: { ...scene, interactions: offered } }, t))
      .toContain(ability);
    const spent = firstSessionPlayHint({ ...hero, scene_package: { ...scene, interactions: [] } }, t);
    expect(spent).not.toContain(ability);
    expect(spent).toContain('shrine');
  });
});
