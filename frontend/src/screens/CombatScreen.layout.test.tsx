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

  it('shows hero identity once and keeps place and foe in their own regions', () => {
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

    expect(screen.queryByTestId('play-hero-name')).not.toBeInTheDocument();
    expect(screen.getByTestId('combat-hero-name')).toHaveTextContent('A');
    expect(screen.getByTestId('combat-hero-hp')).toHaveTextContent('10/12');
    expect(screen.getAllByTestId('play-world-location')).toHaveLength(1);
    expect(container.querySelectorAll('#play-combat-title')).toHaveLength(1);
    expect(screen.getByTestId('combat-immersive-turn-banner')).toBeInTheDocument();
  });

  it('scrolls the newest combat outcome above the pinned action deck', () => {
    const firstBeat = { id: 1, action: 'attack', result: 'Attack roll 18 hits.', created_at: '2026-01-01T00:00:00Z' };
    const nextBeat = { id: 2, action: 'attack', result: 'Attack roll 20 hits.', created_at: '2026-01-01T00:01:00Z' };
    const { container, rerender } = render(
      <CombatScreen
        character={character}
        events={[firstBeat]}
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
    const story = screen.getByTestId('combat-latest-story');
    const combatScreen = screen.getByTestId('combat-fantasy-screen');
    Object.defineProperty(combatScreen, 'scrollTop', { configurable: true, writable: true, value: 200 });
    const box = (top: number, height: number) => new DOMRect(0, top, 320, height);
    vi.spyOn(combatScreen, 'getBoundingClientRect').mockReturnValue(box(0, 700));
    vi.spyOn(container.querySelector('.play-immersive-bar')!, 'getBoundingClientRect').mockReturnValue(box(0, 40));
    vi.spyOn(screen.getByTestId('combat-action-deck'), 'getBoundingClientRect').mockReturnValue(box(560, 140));
    vi.spyOn(screen.getByTestId('combat-latest-outcome'), 'getBoundingClientRect').mockReturnValue(box(500, 100));

    rerender(
      <CombatScreen
        character={character}
        events={[firstBeat, nextBeat]}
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

    expect(story).toHaveAttribute('data-latest-beat-id', '2');
    expect(combatScreen.scrollTop).toBe(240);
    expect(story.querySelector('[data-testid="combat-latest-outcome"]')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Turn outcome' })).toBeInTheDocument();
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
