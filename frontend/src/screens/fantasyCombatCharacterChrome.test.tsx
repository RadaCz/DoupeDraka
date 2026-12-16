import type { ReactElement } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { LocaleProvider } from '../i18n';
import { characterStub } from '../test/characterStub';
import type { JournalEvent } from '../types';
import { CombatScreen } from './CombatScreen';
import { CharacterScreen } from './CharacterScreen';
import type { PlayScreenProps } from './sharedPlayUI';

function renderCs(ui: ReactElement) {
  localStorage.setItem('app_locale', 'cs');
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

afterEach(() => cleanup());

const combatEvents: JournalEvent[] = [
  {
    id: 1,
    action: 'attack',
    result: 'Your blade finds the scout.',
    created_at: '2026-01-01T00:00:00Z',
  },
];

describe('Fantasy Combat + Character chrome', () => {
  it('binds combat hero/enemy vitals on fantasy combat screen', () => {
    const character = characterStub({
      id: '1',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      armor_class: 16,
      location: 'The Whispering Cellar',
      in_combat: true,
      combat_turn: 'player',
      combatant: { name: 'Goblin scout', hp: 2, max_hp: 7, armor_class: 13 },
      combat_tactics: {
        distance_ft: 5,
        movement_remaining_ft: 30,
        speed_ft: 30,
        weapon_range: {
          can_attack: true,
          weapon_key: 'longsword',
          weapon_type: 'melee',
          normal_ft: 5,
        },
      },
    });
    const props: PlayScreenProps = {
      character,
      events: combatEvents,
      spells: [],
      locations: [],
      busy: false,
      error: null,
      narrationStatus: null,
      onAction: vi.fn(),
      onOpenSheet: vi.fn(),
    };

    renderCs(<CombatScreen {...props} />);

    expect(screen.getByTestId('combat-fantasy-screen')).toBeInTheDocument();
    expect(screen.getByTestId('combat-hero-name')).toHaveTextContent('Chulimanga');
    expect(screen.getByTestId('combat-hero-hp')).toHaveTextContent(/18\s*\/\s*22/);
    expect(screen.getByText('Obrana (OČ)')).toBeInTheDocument();
    expect(screen.getByTestId('combat-enemy-name')).toHaveTextContent(/Goblin|skaut|Skřet/i);
    expect(screen.getByTestId('combat-enemy-hp')).toHaveTextContent(/2\s*\/\s*7/);
    expect(screen.getByTestId('combat-enemy-portrait')).toBeInTheDocument();
    expect(screen.getByTestId('combat-enemy-portrait-pending')).toHaveTextContent(
      'Konečná malba ještě není hotová',
    );
    expect(document.querySelector('svg.combat-enemy-portrait-art')).toBeNull();
    expect(screen.getByRole('button', { name: /^Attack|^Útok/i })).toBeInTheDocument();
  });

  it('binds character sheet identity vitals on fantasy character screen', () => {
    const character = characterStub({
      id: '1',
      name: 'Chulimanga',
      character_class: 'fighter',
      race: 'human',
      level: 2,
      hp: 18,
      max_hp: 22,
      armor_class: 16,
      xp: 40,
      location: 'The Whispering Cellar',
    });

    renderCs(
      <CharacterScreen
        character={character}
        characters={[character]}
        spells={[]}
        maxLevel={3}
        xpPerLevel={100}
        onSelect={vi.fn()}
        onCreate={vi.fn()}
      />,
    );

    expect(screen.getByTestId('character-fantasy-screen')).toBeInTheDocument();
    expect(screen.getByTestId('character-hero-name')).toHaveTextContent('Chulimanga');
    expect(screen.getByTestId('character-hero-hp')).toHaveTextContent(/18\s*\/\s*22/);
    expect(screen.getByText('Obrana (OČ)')).toBeInTheDocument();
    expect(screen.getByText('Zkušenosti (ZK)')).toBeInTheDocument();
    expect(screen.getByTestId('character-hero-location')).toHaveTextContent(/Šeptající sklep|Whispering Cellar/i);
  });
});
