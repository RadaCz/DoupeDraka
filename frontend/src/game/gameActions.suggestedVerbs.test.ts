import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import {
  buildQuickActions,
  playActionChips,
  resolveMarketShopChips,
} from './gameActions';

const t = (s: string) => s;

const base: Character = {
  id: '1',
  name: 'Hero',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: {
    strength: 10,
    dexterity: 10,
    constitution: 10,
    intelligence: 10,
    wisdom: 10,
    charisma: 10,
  },
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 10,
  inventory: ['healing potion'],
  location: 'The Goblin Market',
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

describe('suggested UI verb actions', () => {
  it('every market shop chip carries an engine action string', () => {
    for (const chip of resolveMarketShopChips(base, t)) {
      expect(chip.action?.trim()).toBeTruthy();
    }
  });

  it('combat quick actions always submit real engine phrases', () => {
    const combat: Character = {
      ...base,
      location: 'The Whispering Cellar',
      in_combat: true,
      combatant: { name: 'Goblin', hp: 5, max_hp: 7, armor_class: 13 },
      combat_turn: 'player',
    };
    const actions = buildQuickActions(combat, [], [], t, true, true);
    for (const item of actions) {
      if (item.mode === 'submit') {
        expect(item.action?.trim()).toBeTruthy();
      }
    }
    const chips = playActionChips(combat, [], [], t, true, true);
    for (const chip of chips) {
      if (!chip.run) {
        expect(chip.action?.trim(), chip.key).toBeTruthy();
      }
    }
  });

  it('does not surface listen-for-movement as a composer chip', () => {
    const chips = playActionChips(
      { ...base, location: 'The Whispering Cellar', inventory: [] },
      [],
      [],
      t,
      false,
      false,
    );
    expect(chips.every(c => !(c.action ?? '').includes('listen for movement'))).toBe(true);
  });
});