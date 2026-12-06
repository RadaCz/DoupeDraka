import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { HomeScreen } from './GameScreens';
import { LocaleProvider } from './i18n';
import type { Character } from './types';
import './styles.css';

const hero: Character = {
  id: 'hero-1',
  name: 'Rada',
  race: 'human',
  character_class: 'ranger',
  level: 1,
  abilities: { strength: 10, dexterity: 15, constitution: 14, intelligence: 8, wisdom: 13, charisma: 12 },
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 3,
  max_mana: 3,
  xp: 0,
  gold: 0,
  inventory: [],
  location: 'The Whispering Cellar',
  in_combat: false,
  combatant: null,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: '',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: true,
};

describe('HomeScreen session recovery hint', () => {
  it('surfaces first-session hint when the journal is still empty', () => {
    localStorage.setItem('app_locale', 'en');
    render(
      <LocaleProvider>
        <HomeScreen
          character={hero}
          characters={[hero]}
          presets={[]}
          economy={null}
          events={[]}
          onContinue={vi.fn()}
          onCreate={vi.fn()}
          onPreset={vi.fn()}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('home-first-session-hint')).toBeInTheDocument();
    expect(screen.getByText(/Adventure tab/i)).toBeInTheDocument();
  });

  it('surfaces unfinished turn on overview in Czech', () => {
    localStorage.setItem('app_locale', 'cs');
    const onContinue = vi.fn();
    render(
      <LocaleProvider>
        <HomeScreen
          character={hero}
          characters={[hero]}
          presets={[]}
          economy={null}
          events={[]}
          unfinishedTurn
          onContinue={onContinue}
          onCreate={vi.fn()}
          onPreset={vi.fn()}
        />
      </LocaleProvider>,
    );

    expect(screen.getByTestId('home-unfinished-turn')).toBeInTheDocument();
    expect(screen.getByText(/Vrátil ses uprostřed nedokončeného tahu/i)).toBeInTheDocument();
    const shortcuts = screen.getAllByRole('button', { name: /Pokračovat v dobrodružství/i });
    fireEvent.click(shortcuts[0]);
    expect(onContinue).toHaveBeenCalled();
  });
});