import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi, beforeEach } from 'vitest';
import { LocaleProvider } from '../i18n';
import { AdventureScreen } from './AdventureScreen';
import type { Character } from '../types';
import '../styles.css';

const cellarHero: Character = {
  id: 'coach-1',
  name: 'Novice',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: { strength: 10, dexterity: 10, constitution: 10, intelligence: 10, wisdom: 10, charisma: 10 },
  hp: 10,
  max_hp: 10,
  armor_class: 10,
  mana: 0,
  max_mana: 0,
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

describe('explore dice onboarding coach', () => {
  const defaultInnerHeight = window.innerHeight;

  beforeEach(() => {
    Object.defineProperty(window, 'innerHeight', { writable: true, configurable: true, value: 720 });
  });

  afterEach(() => {
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: defaultInnerHeight,
    });
  });

  it('surfaces d6 coach copy before the first exploration roll', () => {
    render(
      <LocaleProvider>
        <AdventureScreen
          character={cellarHero}
          events={[]}
          spells={[]}
          locations={[]}
          busy={false}
          error={null}
          narrationStatus={null}
          onAction={vi.fn()}
          onOpenSheet={vi.fn()}
        />
      </LocaleProvider>,
    );
    const tip = screen.getByTestId('explore-dice-onboarding');
    expect(tip).toContainElement(screen.getByTestId('play-first-turn-hint'));
    expect(tip.textContent?.match(/d6/gi)).toHaveLength(1);
    expect(tip.closest('.play-chapter-main')).not.toBeNull();
    expect(tip.closest('.play-chapter-foot')).toBeNull();
    fireEvent.click(tip.querySelector('button')!);
    expect(screen.queryByTestId('explore-dice-onboarding')).not.toBeInTheDocument();
    expect(screen.queryByTestId('play-first-turn-hint')).not.toBeInTheDocument();
    expect(screen.getByTestId('explore-dice-chip')).toBeInTheDocument();
  });
});
