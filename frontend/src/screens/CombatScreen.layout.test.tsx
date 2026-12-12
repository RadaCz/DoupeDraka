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
  level: 3,
  hp: 10,
  max_hp: 12,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: [],
  location: "The Bell Warden's Pit",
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
  it('places story chronicle region before action deck in DOM order', () => {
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
    expect(storyIndex).toBeLessThan(deckIndex);
  });

  it('keeps Pit world stage visible during Bell Warden combat', () => {
    const pitCharacter: Character = {
      ...character,
      combatant: {
        name: 'Bell Warden',
        template_key: 'bell_warden',
        hp: 20,
        max_hp: 38,
        armor_class: 16,
        boss_phase: 1,
      },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: "The Bell Warden's Pit.default",
        location_id: "The Bell Warden's Pit",
        description_facts: ['Shackled bells rattle on rusted chains across the pit.'],
        campaign_recall: [],
        npcs_present: [],
        objects: [],
        interactions: [],
        clues: [],
        quest_context: {
          main_quest_step_id: 'bell_quest_accepted',
          active_side_quests: [],
          completed_flags: [],
        },
        risks: [
          {
            risk_id: 'pit_bell_warden_fight',
            summary: 'The Bell Warden tolls when you step too close.',
          },
        ],
        ui_suggestions: [],
      },
    };
    render(
      <CombatScreen
        character={pitCharacter}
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
    expect(screen.getByTestId('play-world-stage')).toBeInTheDocument();
    expect(screen.getByTestId('play-world-location')).toHaveTextContent(/Bell Warden|Pit/i);
    expect(screen.getByTestId('adventure-scene-context')).toHaveAttribute('data-combat-readonly', 'true');
  });

  it('shows Bell Chorus label when boss_phase is 2 without template_key', () => {
    const pitCharacter: Character = {
      ...character,
      combatant: {
        name: 'Bell Warden',
        hp: 14,
        max_hp: 38,
        armor_class: 16,
        boss_phase: 2,
      },
    };
    render(
      <CombatScreen
        character={pitCharacter}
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
    expect(screen.getByText('The Bell Chorus')).toBeInTheDocument();
  });
});