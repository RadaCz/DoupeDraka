import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { CombatActionDeck } from './CombatUI';
import { LocaleProvider } from '../i18n';
import type { Character, Spell } from '../types';

function renderDeck(ui: React.ReactElement) {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

const spells: Spell[] = [
  {
    name: 'Fire Bolt',
    level: 0,
    school: 'Evocation',
    casting_time: '1 action',
    range: '120 feet',
    text: 'Ranged spell attack.',
    effect_modeled: true,
  },
];

const wizard: Character = {
  id: '1',
  name: 'Zap',
  race: 'human',
  character_class: 'wizard',
  abilities: { strength: 8, dexterity: 14, constitution: 12, intelligence: 16, wisdom: 10, charisma: 10 },
  level: 1,
  hp: 8,
  max_hp: 8,
  armor_class: 12,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Whispering Cellar',
  in_combat: true,
  combat_turn: 'player',
  combatant: {
    name: 'Goblin scout',
    hp: 6,
    max_hp: 6,
    armor_class: 13,
  },
  spell_slots: { '1': 2 },
  max_spell_slots: { '1': 2 },
  known_spells: ['Fire Bolt'],
  prepared_spells: ['Fire Bolt'],
  spellcasting_ability: 'intelligence',
  quest_flags: {},
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'serious',
  verbose: false,
};

describe('CombatActionDeck submit contract', () => {
  it('lets the player voluntarily end a fresh combat turn', () => {
    const onAction = vi.fn();
    renderDeck(
      <CombatActionDeck character={wizard} spells={spells} busy={false} onAction={onAction} />,
    );

    const endTurn = screen.getByRole('button', { name: /End turn/i });
    expect(endTurn).toBeEnabled();
    fireEvent.click(endTurn);
    expect(onAction).toHaveBeenCalledWith('end turn');
  });

  it('keeps the target, distance, movement, weapon range, and action budget with the controls', () => {
    localStorage.setItem('app_locale', 'en');
    const character: Character = {
      ...wizard,
      combat_flags: { action_used: true },
      combat_tactics: {
        distance_ft: 15,
        movement_remaining_ft: 15,
        speed_ft: 30,
        weapon_range: {
          can_attack: true,
          weapon_key: 'longsword',
          weapon_type: 'melee',
          normal_ft: 5,
        },
      },
    };
    renderDeck(
      <CombatActionDeck character={character} spells={spells} busy={false} onAction={vi.fn()} />,
    );

    const decisionContext = screen.getByTestId('combat-decision-context');
    expect(decisionContext).toHaveTextContent('Target: Goblin scout');
    expect(decisionContext).toHaveTextContent('Distance: 15 ft.');
    expect(decisionContext).toHaveTextContent('Movement left: 15 ft.');
    expect(decisionContext).toHaveTextContent('Weapon: longsword');
    expect(decisionContext).toHaveTextContent('Range: 5 ft.');
    expect(decisionContext).toHaveTextContent(/Main action.*spent/);
    expect(decisionContext.querySelector('[data-testid="combat-action-target-context"]')).not.toHaveTextContent('6/6 HP');
    expect(screen.getByTestId('combat-action-deck')).toContainElement(decisionContext);
    expect(screen.getByRole('button', { name: /^Advance/i })).toBeEnabled();
    expect(screen.getByRole('button', { name: /^Attack/i })).toBeDisabled();
  });

  it('localizes pinned opponent details and converts feet to metres in Czech', () => {
    localStorage.setItem('app_locale', 'cs');
    const character: Character = {
      ...wizard,
      combat_tactics: { distance_ft: 15, movement_remaining_ft: 30, speed_ft: 30 },
    };
    renderDeck(
      <CombatActionDeck character={character} spells={spells} busy={false} onAction={vi.fn()} />,
    );

    const context = screen.getByTestId('combat-action-target-context');
    expect(context).toHaveTextContent(/Cíl: Gobliní zvěd/);
    expect(context).toHaveTextContent(/Vzdálenost: 4,5\s*m/);
    expect(screen.getByTestId('combat-decision-context')).toHaveTextContent(/Zbývá pohybu: 9\s*m/);
  });

  it('omits stale target context outside combat', () => {
    renderDeck(
      <CombatActionDeck
        character={{ ...wizard, in_combat: false }}
        spells={spells}
        busy={false}
        onAction={vi.fn()}
      />,
    );

    expect(screen.queryByTestId('combat-action-target-context')).not.toBeInTheDocument();
  });

  it('sends canonical cast string and disables while busy', () => {
    const onAction = vi.fn();
    const { rerender } = renderDeck(
      <CombatActionDeck character={wizard} spells={spells} busy={false} onAction={onAction} />,
    );
    fireEvent.click(screen.getByRole('button', { name: /Cast spell/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Fire Bolt' }));
    expect(onAction).toHaveBeenCalledWith('cast Fire Bolt at Goblin scout');

    rerender(
      <LocaleProvider>
        <CombatActionDeck character={wizard} spells={spells} busy onAction={onAction} />
      </LocaleProvider>,
    );
    expect(screen.getByRole('button', { name: /Cast spell/i })).toBeDisabled();
  });

  it('ignores a second rapid combat click before busy propagates', () => {
    const onAction = vi.fn();
    renderDeck(
      <CombatActionDeck character={wizard} spells={spells} busy={false} onAction={onAction} />,
    );
    const attack = screen.getByRole('button', { name: /^Attack/i });
    fireEvent.click(attack);
    fireEvent.click(attack);
    expect(onAction).toHaveBeenCalledTimes(1);
  });

  it('marks attack as aria-busy and pins deck pending id while resolving', () => {
    const onAction = vi.fn();
    const { rerender } = renderDeck(
      <CombatActionDeck character={wizard} spells={spells} busy={false} onAction={onAction} />,
    );
    fireEvent.click(screen.getByRole('button', { name: /^Attack/i }));
    expect(onAction).toHaveBeenCalled();
    rerender(
      <LocaleProvider>
        <CombatActionDeck character={wizard} spells={spells} busy onAction={onAction} />
      </LocaleProvider>,
    );
    const deck = screen.getByTestId('combat-action-deck');
    expect(deck).toHaveAttribute('data-busy', 'true');
    expect(deck).toHaveAttribute('data-pending-action-id', 'attack');
    expect(screen.getByRole('button', { name: /^Attack/i })).toHaveAttribute('aria-busy', 'true');
  });

  it('shows end turn pending affordance while busy', () => {
    const fighter: Character = {
      ...wizard,
      character_class: 'fighter',
      combat_flags: { action_used: true },
    };
    const onAction = vi.fn();
    const { rerender } = renderDeck(
      <CombatActionDeck character={fighter} spells={[]} busy={false} onAction={onAction} />,
    );
  const endTurn = screen.getByRole('button', { name: /End turn/i });
    fireEvent.click(endTurn);
    rerender(
      <LocaleProvider>
        <CombatActionDeck character={fighter} spells={[]} busy onAction={onAction} />
      </LocaleProvider>,
    );
    expect(endTurn).toHaveClass('combat-end-turn-pending');
    expect(endTurn).toHaveAttribute('aria-busy', 'true');
  });
});
