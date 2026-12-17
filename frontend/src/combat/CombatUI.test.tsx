import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { Character } from '../types';
import { CombatActionDeck, CombatHeroStrip } from './CombatUI';

vi.mock('../i18n', () => ({
  useI18n: () => ({
    t: (key: string) => (key === 'paralyzed' ? 'Paralyza' : key),
    locale: 'en' as const,
  }),
}));

const combatHero: Character = {
  id: '1',
  name: 'Alden',
  race: 'elf',
  character_class: 'wizard',
  level: 2,
  abilities: {},
  hp: 8,
  max_hp: 12,
  armor_class: 12,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Sunken Corridor',
  in_combat: true,
  combatant: { name: 'Cellar ghoul', hp: 10, max_hp: 22, armor_class: 12 },
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'intelligence',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
  conditions: [{ condition_id: 'paralyzed', source_id: 'ghoul' }],
};

describe('CombatActionDeck enemy turn', () => {
  it('replaces disabled action grid with a compact wait panel', () => {
    render(
      <CombatActionDeck
        character={{ ...combatHero, combat_turn: 'enemy', conditions: [] }}
        spells={[]}
        busy={false}
        onAction={vi.fn()}
      />,
    );
    expect(screen.getByTestId('combat-enemy-wait')).toHaveTextContent(
      'Enemy turn — wait for the outcome.',
    );
    expect(screen.queryByRole('button', { name: /^Attack\b/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('list', { name: 'Action economy' })).not.toBeInTheDocument();
    expect(screen.getByTestId('combat-action-target-context')).toBeInTheDocument();
  });

  it('shows resolving copy on the wait panel while busy', () => {
    render(
      <CombatActionDeck
        character={{ ...combatHero, combat_turn: 'enemy', conditions: [] }}
        spells={[]}
        busy
        turnPhase="narrating"
        onAction={vi.fn()}
      />,
    );
    expect(screen.getByTestId('combat-enemy-wait')).toHaveTextContent(
      'The narrator is shaping the moment…',
    );
  });

  it('shows Lite narrator wait copy in closed-beta Lite economy during enemy turn', () => {
    render(
      <CombatActionDeck
        character={{ ...combatHero, combat_turn: 'enemy', conditions: [] }}
        narrationEconomy={{
          balance: 0,
          balance_tenths: 0,
          tier: 'lite',
          tiers: [{ key: 'lite', label: 'Lite', cost: 0, description: '' }],
          packages: [],
        }}
        spells={[]}
        busy
        turnPhase="narrating"
        onAction={vi.fn()}
      />,
    );
    expect(screen.getByTestId('combat-enemy-wait')).toHaveTextContent(
      'Lite narrator is shaping your beat…',
    );
  });
});

describe('CombatActionDeck paralysis', () => {
  it('explains movement separately from actions and keeps it available after an attack', () => {
    const character: Character = {
      ...combatHero,
      combat_turn: 'player',
      conditions: [],
      combat_flags: { action_used: true },
      combat_tactics: {
        distance_ft: 15,
        movement_remaining_ft: 15,
        speed_ft: 30,
        weapon_range: {
          can_attack: false,
          weapon_key: 'longsword',
          weapon_type: 'melee',
          normal_ft: 5,
        },
      },
    };
    render(
      <CombatActionDeck character={character} spells={[]} busy={false} onAction={vi.fn()} />,
    );

    expect(screen.getByTestId('combat-tactics-explainer')).toHaveTextContent(
      'You can move after an attack; Sprint spends your main action.',
    );
    expect(screen.getByRole('button', { name: /Advance/i })).toBeEnabled();
    expect(screen.getByRole('button', { name: /^Attack/i })).toBeDisabled();
  });

  it('shows only status message and Continue when paralyzed on player turn', async () => {
    const onAction = vi.fn();
    render(
      <CombatActionDeck
        character={{ ...combatHero, combat_turn: 'player' }}
        spells={[]}
        busy={false}
        onAction={onAction}
      />,
    );
    expect(screen.getByText('You are paralyzed this turn and cannot act.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Attack\b/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Advance/i })).not.toBeInTheDocument();
    const cont = screen.getByRole('button', { name: /^Continue$/i });
    cont.click();
    expect(onAction).toHaveBeenCalledWith('end turn');
  });
});

describe('CombatHeroStrip conditions', () => {
  it('pulses HP when hero takes damage', () => {
    const { rerender } = render(<CombatHeroStrip character={combatHero} />);
    rerender(<CombatHeroStrip character={{ ...combatHero, hp: 5 }} />);
    expect(document.querySelector('.combat-stat-hp-damage')).toBeTruthy();
  });

  it('renders engine condition chips', () => {
    render(<CombatHeroStrip character={combatHero} />);
    expect(screen.getByText('Paralyza')).toBeInTheDocument();
  });

  it('omits chips when conditions are cleared', () => {
    const cleared = { ...combatHero, conditions: [] };
    const { rerender } = render(<CombatHeroStrip character={combatHero} />);
    expect(screen.getByText('Paralyza')).toBeInTheDocument();
    rerender(<CombatHeroStrip character={cleared} />);
    expect(screen.queryByText('Paralyza')).not.toBeInTheDocument();
  });
});
