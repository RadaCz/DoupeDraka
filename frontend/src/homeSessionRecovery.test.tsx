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

const liteBetaEconomy = {
  balance: 0,
  balance_tenths: 0,
  tier: 'lite',
  tiers: [{ key: 'lite', label: 'Lite', cost: 0, description: 'Built-in offline storyteller; free changed turns.' }],
  packages: [],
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
          economy={liteBetaEconomy}
          events={[]}
          freshHeroThisSession={false}
          onContinue={vi.fn()}
          onCreate={vi.fn()}
          onPreset={vi.fn()}
        />
      </LocaleProvider>,
    );
    expect(screen.getByRole('heading', { name: /Your adventure begins, Rada/i })).toBeInTheDocument();
    expect(screen.getByTestId('overview-location')).toHaveTextContent('The Whispering Cellar');
    const banner = screen.getByTestId('overview-fantasy-screen').querySelector('.home-fantasy-banner');
    expect(banner).not.toHaveTextContent('The Whispering Cellar');
    expect(banner?.querySelector('.banner-mark')).toBeNull();
    expect(screen.getByTestId('home-first-session-hint')).toBeInTheDocument();
    expect(screen.getByText(/Lite storyteller is free/i)).toBeInTheDocument();
    expect(screen.getByText(/d6|Adventure tab/i)).toBeInTheDocument();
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

    expect(screen.getByTestId('overview-location')).toHaveTextContent('Šeptající sklep');
    const banner = screen.getByTestId('overview-fantasy-screen').querySelector('.home-fantasy-banner');
    expect(banner).not.toHaveTextContent('Šeptající sklep');
    expect(banner?.querySelector('.banner-mark')).toBeNull();
    expect(screen.getByTestId('home-unfinished-turn')).toBeInTheDocument();
    expect(screen.getByText(/Vrátil ses uprostřed nedokončeného tahu/i)).toBeInTheDocument();
    const shortcuts = screen.getAllByRole('button', { name: /Pokračovat v dobrodružství/i });
    fireEvent.click(shortcuts[0]);
    expect(onContinue).toHaveBeenCalled();
  });

  it('surfaces living campaign recall on overview continue path', () => {
    localStorage.setItem('app_locale', 'cs');
    const withRecall: Character = {
      ...hero,
      location: 'The Goblin Market',
      quest_flags: { green_hand_pressed_on_nib: true, bell_market_rumor: true },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'the_goblin_market.default',
        location_id: 'The Goblin Market',
        description_facts: [],
        npcs_present: [],
        objects: [],
        interactions: [],
        clues: [],
        quest_context: {},
        risks: [],
        ui_suggestions: [],
        campaign_recall: [
          {
            fact_id: 'bargain:nib:green_hand_brand_pressed',
            summary:
              'You pressed Nib with the green hand fence brand — he admitted shrine brass crates move through his stalls.',
          },
        ],
      },
    };
    render(
      <LocaleProvider>
        <HomeScreen
          character={withRecall}
          characters={[withRecall]}
          presets={[]}
          economy={null}
          events={[
            {
              id: 1,
              action: 'confront Nib with the green hand brand',
              result: 'Nib goes pale at the fence mark.',
              created_at: '2026-01-01T00:00:00Z',
            },
          ]}
          onContinue={vi.fn()}
          onCreate={vi.fn()}
          onPreset={vi.fn()}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('overview-resume-echo')).toHaveTextContent(/Přitlačil jsi Niba důkazem zelené ruky/);
    expect(screen.getByTestId('overview-resume-echo')).toHaveTextContent('Pamatují si');
  });
});
