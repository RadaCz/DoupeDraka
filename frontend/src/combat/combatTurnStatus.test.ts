import { describe, expect, it } from 'vitest';
import type { Character } from '../types';
import { combatTurnStatusLine } from './combatTurnStatus';

const t = (key: string) => key;

const base: Character = {
  id: '1',
  name: 'A',
  race: 'human',
  character_class: 'fighter',
  abilities: {},
  level: 1,
  hp: 10,
  max_hp: 10,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'Cellar',
  in_combat: true,
  combat_turn: 'player',
  combatant: { name: 'Goblin', hp: 4, max_hp: 7, armor_class: 13 },
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'str',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
};

describe('combatTurnStatusLine', () => {
  it('prefers resolving copy while busy', () => {
    expect(combatTurnStatusLine(base, t, { busy: true, turnPhase: 'sending' })).toBe('Sending your action…');
    expect(combatTurnStatusLine(base, t, { busy: true, turnPhase: 'narrating' })).toBe(
      'The narrator is shaping the moment…',
    );
    expect(combatTurnStatusLine(base, t, { busy: true, turnPhase: 'resolved' })).toBe(
      'The dice have spoken. The narrator continues…',
    );
  });

  it('uses Lite narrator wait copy when only Lite tier is available', () => {
    const liteBusy = { busy: true, liteNarratorOnly: true as const };
    expect(combatTurnStatusLine(base, t, { ...liteBusy, turnPhase: 'narrating' })).toBe(
      'Lite narrator is shaping your beat…',
    );
    expect(combatTurnStatusLine(base, t, { ...liteBusy, turnPhase: 'resolved' })).toBe(
      'Dice settled — story text is on its way…',
    );
  });

  it('surfaces enemy and reaction turns', () => {
    expect(combatTurnStatusLine({ ...base, combat_turn: 'enemy' }, t)).toBe(
      'Enemy turn — wait for the outcome.',
    );
    expect(
      combatTurnStatusLine(
        { ...base, combat_turn: 'reaction', combat_reaction_pending: { kind: 'shield_vs_attack' } },
        t,
      ),
    ).toBe('Reaction — choose Shield or decline.');
  });
});