import { describe, expect, it, beforeEach } from 'vitest';
import type { Character } from '../types';
import {
  combatBasicsCoachDismissed,
  dismissCombatBasicsCoach,
  dismissExploreDiceCoach,
  exploreDiceCoachDismissed,
  shouldShowCombatBasicsCoach,
  shouldShowExploreDiceCoach,
} from './playerOnboarding';

const hero = {
  id: 'h1',
  in_combat: false,
  hp: 10,
} as Character;

describe('explore dice onboarding coach', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('shows until dismissed or a roll lands in the journal', () => {
    expect(shouldShowExploreDiceCoach(hero, [])).toBe(true);
    dismissExploreDiceCoach('h1');
    expect(exploreDiceCoachDismissed('h1')).toBe(true);
    expect(shouldShowExploreDiceCoach(hero, [])).toBe(false);
  });

  it('hides after an exploration roll appears in events', () => {
    const events = [{ result: 'Exploration roll: 4 on a six-sided die.' }];
    expect(shouldShowExploreDiceCoach(hero, events)).toBe(false);
  });
});

describe('combat basics onboarding coach', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  const inCombatHero = {
    ...hero,
    in_combat: true,
    combat_turn: 'player',
    combatant: { name: 'Goblin', hp: 5, max_hp: 5, ac: 13 },
  } as Character;

  const firstSpawnEvents = [{
    id: 'e1',
    action: 'survey',
    result: 'An enemy appears: Goblin.',
    timestamp: 1,
  }];

  it('shows on the first encounter before the opening strike', () => {
    expect(shouldShowCombatBasicsCoach(inCombatHero, firstSpawnEvents)).toBe(true);
    dismissCombatBasicsCoach('h1');
    expect(combatBasicsCoachDismissed('h1')).toBe(true);
    expect(shouldShowCombatBasicsCoach(inCombatHero, firstSpawnEvents)).toBe(false);
  });

  it('hides after an attack resolves', () => {
    const events = [
      ...firstSpawnEvents,
      {
        id: 'e2',
        action: 'attack',
        result: 'Attack roll: 15 vs AC 13 — hit.\nDamage: 4.',
        timestamp: 2,
        resolution: { beats: [{ kind: 'attack' }, { kind: 'damage' }] },
      },
    ];
    expect(shouldShowCombatBasicsCoach(inCombatHero, events)).toBe(false);
  });
});