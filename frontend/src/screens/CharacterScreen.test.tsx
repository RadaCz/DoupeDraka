import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import { CharacterScreen } from './CharacterScreen';
import type { Character, Spell } from '../types';

const hero: Character = {
  id: '1',
  name: 'Grath',
  race: 'half_orc',
  character_class: 'barbarian',
  level: 2,
  abilities: { strength: 16, dexterity: 12, constitution: 14, intelligence: 8, wisdom: 10, charisma: 10 },
  hp: 18,
  max_hp: 22,
  armor_class: 15,
  mana: 0,
  max_mana: 0,
  xp: 40,
  gold: 12,
  inventory: ['Mace'],
  item_instances: [{ instance_id: '1', definition_id: 'mace', name: 'Mace', equipped: true, attack_bonus: 0 }],
  location: 'The Underground River',
  in_combat: false,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'int',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
  saving_throw_proficiencies: ['strength', 'constitution'],
  speed: 30,
};

const spells: Spell[] = [];

describe('CharacterScreen V2', () => {
  it('jumps from the hero card to the real inventory and shows its item count', () => {
    render(
      <LocaleProvider>
        <CharacterScreen
          character={hero}
          characters={[hero]}
          spells={spells}
          onSelect={() => {}}
          onCreate={() => {}}
        />
      </LocaleProvider>,
    );

    const inventoryHeading = screen.getByRole('heading', { name: /Inventory|Inventář/i });
    const scrollIntoView = vi.fn();
    const focus = vi.fn();
    inventoryHeading.scrollIntoView = scrollIntoView;
    inventoryHeading.focus = focus;

    const shortcut = screen.getByTestId('character-inventory-shortcut');
    expect(shortcut).toHaveAttribute('aria-controls', 'char-inventory-section');
    expect(shortcut).toHaveAccessibleName(/Open inventory \(1\)|Zobrazit inventář \(1\)/i);
    fireEvent.click(shortcut);

    expect(scrollIntoView).toHaveBeenCalledWith({ block: 'start' });
    expect(focus).toHaveBeenCalledWith({ preventScroll: true });
  });

  it('renders identity, abilities, equipment, and progress', () => {
    render(
      <LocaleProvider>
        <CharacterScreen
          character={hero}
          characters={[hero]}
          spells={spells}
          maxLevel={3}
          xpPerLevel={100}
          onSelect={() => {}}
          onCreate={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByRole('heading', { name: 'Grath' })).toBeInTheDocument();
    expect(screen.getByText(/The Underground River/)).toBeInTheDocument();
    expect(screen.getByTestId('character-still-open-objective')).toHaveAttribute('data-still-open', 'true');
    expect(screen.getByTestId('character-still-open-objective')).toHaveTextContent(
      /Find out what happened to the shrine bell/i,
    );
    expect(screen.getByText(/ability scores/i)).toBeInTheDocument();
    expect(screen.getAllByText('Mace').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/^40 \/ 100$/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText('Defense (AC)')).toBeInTheDocument();
    expect(screen.getByText('Experience (XP)')).toBeInTheDocument();
    expect(screen.getAllByText(/40 \/ 100 ZK/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Combat basics/i)).toBeInTheDocument();
    expect(screen.getByText(/Proficiency bonus/i)).toBeInTheDocument();
    expect(screen.getByText(/Strength · Constitution/)).toBeInTheDocument();
    expect(screen.getByText(/30 ft\./)).toBeInTheDocument();
  });

  it('keeps still-open objective after combat interrupt on Character', () => {
    const onContinue = vi.fn();
    const midFight: Character = {
      ...hero,
      in_combat: true,
      combat_turn: 'player',
      combatant: {
        name: 'Goblin scout',
        hp: 7,
        max_hp: 7,
        armor_class: 13,
      },
      quest_flags: { bell_quest_accepted: true, bell_acquired: true },
    };
    render(
      <LocaleProvider>
        <CharacterScreen
          character={midFight}
          characters={[midFight]}
          spells={spells}
          maxLevel={3}
          xpPerLevel={100}
          onSelect={() => {}}
          onCreate={() => {}}
          onContinueAdventure={onContinue}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('character-combat-interrupt')).toHaveAttribute('data-in-combat', 'true');
    expect(screen.getByTestId('character-combat-interrupt')).toHaveTextContent(/Goblin scout/i);
    expect(screen.getByTestId('character-combat-interrupt')).toHaveTextContent(/7\/7/);
    expect(screen.getByTestId('character-return-to-fight')).toHaveTextContent(/Return to the fight|Vrátit se do boje/i);
    expect(screen.getByTestId('character-still-open-objective')).toHaveTextContent(
      /Return the bell to Caldus/i,
    );
    const identity = screen.getByTestId('character-combat-interrupt').parentElement;
    expect(identity).toBeTruthy();
    const interruptIdx = Array.from(identity!.children).indexOf(
      screen.getByTestId('character-combat-interrupt'),
    );
    const stillOpenIdx = Array.from(identity!.children).indexOf(
      screen.getByTestId('character-still-open-objective'),
    );
    expect(interruptIdx).toBeGreaterThanOrEqual(0);
    expect(stillOpenIdx).toBeGreaterThan(interruptIdx);
    fireEvent.click(screen.getByTestId('character-return-to-fight'));
    expect(onContinue).toHaveBeenCalledTimes(1);
  });

  it('keeps hook order when character changes between null and a loaded hero', () => {
    const shell = (
      <LocaleProvider>
        <CharacterScreen
          character={null}
          characters={[]}
          spells={spells}
          onSelect={() => {}}
          onCreate={() => {}}
        />
      </LocaleProvider>
    );
    const { rerender: rtlRerender, unmount } = render(shell);
    expect(screen.getByRole('heading', { name: /Your adventurers/i })).toBeInTheDocument();

    rtlRerender(
      <LocaleProvider>
        <CharacterScreen
          character={hero}
          characters={[hero]}
          spells={spells}
          maxLevel={3}
          xpPerLevel={100}
          onSelect={() => {}}
          onCreate={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByRole('heading', { name: 'Grath' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Inventory/i })).toBeInTheDocument();
    expect(screen.getByText(/ability scores/i)).toBeInTheDocument();

    rtlRerender(
      <LocaleProvider>
        <CharacterScreen
          character={null}
          characters={[]}
          spells={spells}
          onSelect={() => {}}
          onCreate={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByRole('heading', { name: /Your adventurers/i })).toBeInTheDocument();
    unmount();
  });

  it('shows darkvision range in meters and narrative hint on the character sheet (cs)', () => {
    localStorage.setItem('app_locale', 'cs');
    const elf: Character = {
      ...hero,
      race: 'elf',
      race_features: {
        race: 'elf',
        darkvision_ft: 60,
        traits: [{ id: 'darkvision', name: 'Darkvision', modeled: true, deferred: false }],
      },
    };
    render(
      <LocaleProvider>
        <CharacterScreen character={elf} characters={[elf]} spells={spells} onSelect={() => {}} onCreate={() => {}} />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('char-darkvision-lead')).toHaveTextContent(
      'Vidění ve tmě: 18 m. Zatím se projevuje jen v příběhu.',
    );
  });
});
