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

  it('omits internal discovery flags from quest deltas', () => {
    const before = { ...base, in_combat: false, quest_flags: {} } as Character;
    const after = {
      ...before,
      quest_flags: {
        disc_track_whispering_cellar: true,
        shrine_trail_noted: true,
      },
    };
    expect(formatTurnDelta(before, after, 'en')).toBeNull();
  });

  it('names main quest steps instead of raw flag keys', () => {
    const before = { ...base, in_combat: false, quest_flags: {} } as Character;
    const after = {
      ...before,
      quest_flags: { bell_quest_accepted: true },
    };
    const delta = formatTurnDelta(before, after, 'en', v => v);
    expect(delta).toMatch(/Quest: Recover the stolen shrine bell/);
    expect(delta).not.toMatch(/bell_quest_accepted/);
  });
  it('does not present a respawn as victory in either language', () => {
    const after = { ...base, hp: 1, in_combat: false, combatant: null, gold: 9 };
    const events = ['Defeated in combat. You return to the cellar.'];
    expect(formatTurnDelta(base, after, 'en', v => v, events)).toContain('Hero defeated');
    expect(formatTurnDelta(base, after, 'cs', v => v, events)).toContain('Porážka hrdiny');
    expect(formatTurnDelta(base, after, 'en', v => v, events)).not.toContain('Dire wolf defeated');
  });

  it('distinguishes confirmed victory from retreat and shows earned XP', () => {
    const after = { ...base, in_combat: false, combatant: null, xp: 950 };
    expect(formatTurnDelta(base, after, 'en', v => v, ['Dire wolf is defeated. You gain 50 XP.']))
      .toBe('Dire wolf defeated · XP +50');
    expect(formatTurnDelta(base, { ...after, xp: base.xp }, 'en')).toBe('Combat ended');
  });

  it('shows XP from noncombat quest progress without inventing victory', () => {
    const before = { ...base, in_combat: false, combatant: null };
    expect(formatTurnDelta(before, { ...before, xp: 930 }, 'cs')).toBe('XP +30');
  });
  it('shows level advancement instead of false XP loss when the remainder resets', () => {
    const before = { ...base, level: 1, xp: 80, in_combat: false, combatant: null };
    const after = { ...before, level: 3, xp: 0 };
    expect(formatTurnDelta(before, after, 'en')).toBe('Level 3');
    expect(formatTurnDelta(before, after, 'cs')).toBe('Úroveň 3');
  });
  it('shows advancement even when the XP remainder is unchanged', () => {
    const before = { ...base, level: 3, xp: 0 };
    expect(formatTurnDelta(before, { ...before, level: 4 }, 'en')).toBe('Level 4');
  });
});
