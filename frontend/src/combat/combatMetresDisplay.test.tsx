import { render, screen, within } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { Character } from '../types';
import { CS_METRE_SUFFIX } from '../character/wizardDisplay';
import { CombatBattlefieldTrack } from './CombatBattlefieldTrack';
import { CombatActionDeck } from './CombatUI';

vi.mock('../i18n', () => ({
  useI18n: () => ({
    t: (key: string) => key,
    locale: 'cs' as const,
  }),
}));

const fighterAtRange: Character = {
  id: '1',
  name: 'Alden',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: {},
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'Cellar',
  in_combat: true,
  combat_turn: 'player',
  combatant: { name: 'Kobold skirmisher', hp: 5, max_hp: 5, armor_class: 12 },
  combat_tactics: {
    distance_ft: 60,
    movement_remaining_ft: 30,
    weapon_range: { normal_ft: 5, long_ft: null, can_attack: false, weapon_key: 'longsword' },
  },
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'strength',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
};

describe('Combat metres display (cs)', () => {
  it('shows 18 m distance, weapon 1,5 m, and 9 m movement left', () => {
    render(<CombatActionDeck character={fighterAtRange} busy={false} spells={[]} onAction={vi.fn()} />);
    const context = screen.getByTestId('combat-decision-context');
    expect(context).toHaveTextContent(/Distance: 18\s*m/);
    const strip = within(context).getByRole('status', { name: 'Movement and defense' });
    const lines = strip.querySelectorAll('.combat-tactics-line');
    const distanceStrongs = lines[0]?.querySelectorAll('strong') ?? [];
    expect(distanceStrongs[0]?.textContent).toBe(`9${CS_METRE_SUFFIX}`);
    const rangeStrong = lines[1]?.querySelectorAll('strong')[1];
    expect(rangeStrong?.textContent).toBe(`1,5${CS_METRE_SUFFIX}`);
    expect(context.textContent).not.toMatch(/\d+\s*ft/);
  });

  it('hides movement left when paralyzed', () => {
    const paralyzed = {
      ...fighterAtRange,
      conditions: [{ condition_id: 'paralyzed', source_id: 'ghoul' }],
    };
    render(<CombatActionDeck character={paralyzed} busy={false} spells={[]} onAction={vi.fn()} />);
    const context = screen.getByTestId('combat-decision-context');
    expect(context).toHaveTextContent(/Distance: 18\s*m/);
    expect(context).not.toHaveTextContent('Movement left');
    expect(context).not.toHaveTextContent(/9\s*m/);
    expect(screen.getByText(/paralyzed/i)).toHaveTextContent(/paralyzed/i);
  });

  it('renders battlefield track ticks and caption in metres', () => {
    const { container } = render(<CombatBattlefieldTrack character={fighterAtRange} />);
    expect(container.querySelector('.combat-battlefield-caption strong')?.textContent).toBe(`18${CS_METRE_SUFFIX}`);
    const rail = document.querySelector('.combat-battlefield-tick-end');
    expect(rail?.textContent).toBe(`18${CS_METRE_SUFFIX}`);
  });
});
