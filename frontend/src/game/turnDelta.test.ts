import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import { formatTurnDelta } from './turnDelta';

const base = {
  id: '1',
  name: 'Chulimanga',
  race: 'halfling',
  character_class: 'cleric',
  abilities: {
    strength: 10,
    dexterity: 14,
    constitution: 12,
    intelligence: 10,
    wisdom: 16,
    charisma: 10,
  },
  level: 3,
  hp: 20,
  max_hp: 24,
  armor_class: 14,
  xp: 900,
  gold: 12,
  inventory: [],
  location: 'The Whispering Cellar',
  in_combat: true,
  combatant: { name: 'Dire wolf', hp: 22, max_hp: 22, armor_class: 14 },
} as unknown as Character;

describe('formatTurnDelta', () => {
  it('surfaces enemy HP loss when hero HP is unchanged', () => {
    const after = {
      ...base,
      combatant: { name: 'Dire wolf', hp: 16, max_hp: 22, armor_class: 14 },
    };
    const delta = formatTurnDelta(base, after, 'en');
    expect(delta).toMatch(/Dire wolf HP -6 \(16\/22\)/);
  });

  it('localizes enemy HP delta for Czech', () => {
    const after = {
      ...base,
      combatant: { name: 'Dire wolf', hp: 16, max_hp: 22, armor_class: 14 },
    };
    const delta = formatTurnDelta(base, after, 'cs');
    expect(delta).toMatch(/Životy -6 \(16\/22\)/);
    expect(delta).not.toMatch(/\bHP\b/);
  });
});
