import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { Character } from '../types';
import { CombatBattlefieldTrack } from './CombatBattlefieldTrack';
import { CombatArena } from './CombatUI';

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
    render(<CombatArena character={fighterAtRange} busy={false} />);
    const strip = screen.getByRole('status', { name: 'Battlefield' });
    expect(strip).toHaveTextContent('Distance');
    expect(strip).toHaveTextContent('18 m');
    expect(strip).toHaveTextContent('9 m');
    expect(strip).toHaveTextContent('1,5 m');
    expect(strip.textContent).not.toMatch(/\d+\s*ft/);
  });

  it('hides movement left when paralyzed', () => {
    const paralyzed = {
      ...fighterAtRange,
      conditions: [{ condition_id: 'paralyzed', source_id: 'ghoul' }],
    };
    render(<CombatArena character={paralyzed} busy={false} />);
    const strip = screen.getByRole('status', { name: 'Battlefield' });
    expect(strip).toHaveTextContent('18 m');
    expect(strip).not.toHaveTextContent('Movement left');
    expect(strip).not.toHaveTextContent('9 m');
  });

  it('renders battlefield track ticks and caption in metres', () => {
    const { container } = render(<CombatBattlefieldTrack character={fighterAtRange} />);
    expect(container.querySelector('.combat-battlefield-caption strong')?.textContent).toBe('18 m');
    const rail = document.querySelector('.combat-battlefield-tick-end');
    expect(rail?.textContent).toBe('18 m');
  });
});