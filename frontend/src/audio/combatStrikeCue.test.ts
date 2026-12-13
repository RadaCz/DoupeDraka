import { describe, expect, it } from 'vitest';
import { combatStrikeCueFromNarration, combatStrikeCueFromTurn } from './combatStrikeCue';

describe('combatStrikeCueFromNarration', () => {
  it('detects critical hit', () => {
    expect(combatStrikeCueFromNarration('Attack with sword: 20 — critical hit.')).toBe('crit');
  });

  it('detects hit and miss lines', () => {
    expect(combatStrikeCueFromNarration('Attack with shortsword: 18 (d20+5) vs AC 13 — hit.')).toBe('hit');
    expect(combatStrikeCueFromNarration('Attack roll: 4 vs AC 15 — miss.')).toBe('miss');
  });
});

describe('combatStrikeCueFromTurn', () => {
  it('prefers resolution attack beats over narration', () => {
    expect(
      combatStrikeCueFromTurn(
        { beats: [{ kind: 'attack', outcome: 'miss' }] },
        'Attack with sword: 18 — hit.',
      ),
    ).toBe('miss');
  });
});