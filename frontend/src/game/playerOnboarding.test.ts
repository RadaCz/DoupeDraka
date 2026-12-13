import { describe, expect, it, beforeEach } from 'vitest';
import type { Character } from '../types';
import {
  dismissExploreDiceCoach,
  exploreDiceCoachDismissed,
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