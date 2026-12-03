import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { Character, JournalEvent } from '../types';
import { CombatScreen } from './CombatScreen';

vi.mock('../i18n', () => ({
  useI18n: () => ({
    t: (key: string) => key,
    locale: 'en' as const,
  }),
}));

const character: Character = {
  id: '1',
  name: 'A',
  race: 'human',
  character_class: 'fighter',
  abilities: {},
  level: 1,
  hp: 10,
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
  combatant: { name: 'Kobold', hp: 5, max_hp: 5, armor_class: 12 },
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

const events: JournalEvent[] = [];

describe('CombatScreen layout P0', () => {
  it('places action deck before story chronicle region', () => {
    const { container } = render(
      <CombatScreen
        character={character}
        events={events}
        busy={false}
        spells={[]}
        locations={[]}
        error={null}
        narrationStatus={null}
        onAction={vi.fn()}
        onOpenSheet={vi.fn()}
        onOpenQuests={vi.fn()}
        onOpenSettings={vi.fn()}
        onRetryError={vi.fn()}
      />,
    );
    const deck = screen.getByRole('group', { name: 'Combat actions' });
    const story = container.querySelector('.combat-v2-story');
    expect(deck).toBeInTheDocument();
    expect(story).toBeInTheDocument();
    const deckIndex = Array.from(container.querySelectorAll('.combat-screen > *')).indexOf(
      deck.closest('.combat-action-deck')!,
    );
    const storyIndex = Array.from(container.querySelectorAll('.combat-screen > *')).indexOf(story!);
    expect(deckIndex).toBeLessThan(storyIndex);
  });
});