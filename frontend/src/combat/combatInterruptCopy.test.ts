import { describe, expect, it } from 'vitest';
import { characterStub } from '../test/characterStub';
import { combatInterruptView } from './combatInterruptCopy';

describe('combatInterruptView', () => {
  it('returns null outside combat', () => {
    expect(combatInterruptView(characterStub({
      id: '1',
      name: 'A',
      character_class: 'fighter',
      in_combat: false,
    }))).toBeNull();
  });

  it('surfaces enemy and turn for interrupt surfaces', () => {
    const view = combatInterruptView(characterStub({
      id: '1',
      name: 'A',
      character_class: 'fighter',
      in_combat: true,
      combat_turn: 'player',
      combatant: { name: 'Goblin scout', hp: 4, max_hp: 7, armor_class: 13 },
    }));
    expect(view?.enemyName).toBe('Goblin scout');
    expect(view?.enemyHpLine).toBe('4/7');
    expect(view?.playerTurn).toBe(true);
  });

  it('marks enemy turn when combat_turn is enemy', () => {
    const view = combatInterruptView(characterStub({
      id: '1',
      name: 'A',
      character_class: 'fighter',
      in_combat: true,
      combat_turn: 'enemy',
      combatant: { name: 'Wolf', hp: 2, max_hp: 11, armor_class: 13 },
    }));
    expect(view?.playerTurn).toBe(false);
  });
});
