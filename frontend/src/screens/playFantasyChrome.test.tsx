import type { ReactElement } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { LocaleProvider } from '../i18n';
import { characterStub } from '../test/characterStub';
import type { ScenePackage } from '../types';
import { AdventureScreen } from './AdventureScreen';
import type { PlayScreenProps } from './sharedPlayUI';

function renderCs(ui: ReactElement) {
  localStorage.setItem('app_locale', 'cs');
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

afterEach(() => cleanup());

function cellarPkg(): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'the_whispering_cellar.default',
    location_id: 'The Whispering Cellar',
    description_facts: [
      'Cold air slips from behind the sealed stone panel.',
      'Fresh scratches mark the seam.',
    ],
    npcs_present: [],
    objects: [
      {
        object_id: 'cellar_stone_panel',
        label: 'Stone panel',
        inspectable: true,
        state: 'sealed',
      },
    ],
    interactions: [],
    clues: [],
    quest_context: { main_quest_step_id: 'bell_quest_accepted' },
    risks: [
      {
        risk_id: 'cellar_panel_force_noise',
        summary: 'Noise may draw nearby threats.',
      },
    ],
    ui_suggestions: [],
  };
}

describe('Fantasy Play chrome hierarchy', () => {
  it('binds hero, HP, location, illustration, and parchment scene context', () => {
    const character = characterStub({
      id: '1',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Whispering Cellar',
      quest_flags: { bell_quest_accepted: true },
      scene_package: cellarPkg(),
    });
    const props: PlayScreenProps = {
      character,
      events: [
        {
          id: 1,
          action: 'look around',
          result: 'Cold air slips from behind the sealed stone panel.',
          created_at: '2026-01-01T00:00:00Z',
        },
      ],
      spells: [],
      locations: [],
      busy: false,
      error: null,
      narrationStatus: null,
      onAction: vi.fn(),
      onOpenSheet: vi.fn(),
      onOpenQuests: vi.fn(),
      onOpenMap: vi.fn(),
    };

    renderCs(<AdventureScreen {...props} />);

    expect(screen.getByTestId('play-hero-name')).toHaveTextContent('Chulimanga');
    expect(screen.getByTestId('play-hero-hp')).toHaveTextContent(/18\s*\/\s*22/);
    const location = screen.getByTestId('play-world-location');
    expect(location).toHaveTextContent(/Šeptající sklep|Whispering Cellar/i);
    expect(location).not.toHaveClass('play-location-badge');
    expect(screen.getByTestId('play-world-stage')).toBeInTheDocument();
    expect(screen.getByTestId('play-world-shortcuts')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Úkoly|Quests/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Mapa|Map/i })).toBeInTheDocument();
    expect(screen.getByTestId('play-scene-illustration')).toHaveAttribute(
      'data-location',
      'The Whispering Cellar',
    );
    const scene = screen.getByTestId('adventure-scene-context');
    expect(scene).toHaveClass('play-situation');
    expect(scene).toHaveTextContent(/Kamenná deska|Stone panel/i);
    expect(scene).toHaveTextContent(/Noise may draw|hluk|hroz/i);
    expect(screen.getByPlaceholderText(/Co uděláš\?|What will you do\?/i)).toBeInTheDocument();
    expect(screen.getByTestId('play-scene-illustration')).toHaveAttribute('data-scene-kind', 'cellar');
    expect(screen.getByTestId('play-scene-atmosphere')).toBeInTheDocument();
    expect(screen.getByTestId('play-story-peek')).toBeInTheDocument();
    expect(document.querySelector('[data-play-composition="scene-dominant"]')).toBeTruthy();
    expect(screen.queryByTestId('journal-opening-beat')).toBeNull();
  });

  it('uses the Corridor painted plate without changing its scene-first context', () => {
    const character = characterStub({
      id: 'corridor-1',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Sunken Corridor',
      quest_flags: { bell_quest_accepted: true },
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'the_sunken_corridor.default',
        location_id: 'The Sunken Corridor',
        description_facts: [
          'Black water whispers past echoing stone.',
          'Wet footprints trail toward the shrine light ahead.',
        ],
        npcs_present: [],
        objects: [
          {
            object_id: 'corridor_wet_tracks',
            label: 'Wet footprints',
            inspectable: true,
            state: 'fresh',
          },
        ],
        interactions: [
          {
            interaction_id: 'corridor.study_tracks',
            label: 'Study the wet footprints',
            category: 'inspect',
            suggested_action_text: 'study the wet footprints',
          },
        ],
        clues: [],
        quest_context: { main_quest_step_id: 'bell_quest_accepted' },
        risks: [
          {
            risk_id: 'corridor_slippery_stone',
            summary: 'Rushing the wet stone may cost footing.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'corridor.study_tracks',
            label_key: 'Study the wet footprints',
            action: 'study the wet footprints',
            priority: 80,
          },
        ],
      },
    });
    const props: PlayScreenProps = {
      character,
      events: [],
      spells: [],
      locations: [],
      busy: false,
      error: null,
      narrationStatus: null,
      onAction: vi.fn(),
      onOpenSheet: vi.fn(),
      onOpenQuests: vi.fn(),
      onOpenMap: vi.fn(),
    };
    renderCs(<AdventureScreen {...props} />);
    const plate = screen.getByTestId('play-scene-illustration');
    expect(plate).toHaveAttribute('data-scene-kind', 'river');
    expect(plate).toHaveAttribute('data-has-photo', 'true');
    expect(plate.querySelector('img')?.getAttribute('src')).toBe('/locations/sunken-corridor.webp');
    expect(document.querySelector('[data-play-composition="scene-dominant"]')).toBeTruthy();
    expect(screen.getByTestId('adventure-scene-context')).toHaveTextContent(/Mokré stopy/i);
    expect(screen.getByRole('button', { name: /Prozkoumat mokré stopy/i })).toBeInTheDocument();
  });

  it('scene-first first Cellar visit keeps world stage primary and a modest journal peek', () => {
    const character = characterStub({
      id: '2',
      name: 'Novice',
      character_class: 'fighter',
      level: 1,
      hp: 12,
      max_hp: 12,
      location: 'The Whispering Cellar',
      quest_flags: { bell_quest_accepted: true },
      scene_package: cellarPkg(),
    });
    const props: PlayScreenProps = {
      character,
      events: [],
      spells: [],
      locations: [],
      busy: false,
      error: null,
      narrationStatus: null,
      onAction: vi.fn(),
      onOpenSheet: vi.fn(),
      onOpenQuests: vi.fn(),
      onOpenMap: vi.fn(),
    };
    renderCs(<AdventureScreen {...props} />);
    expect(screen.queryByTestId('journal-opening-beat')).toBeNull();
    expect(screen.getByTestId('play-story-peek')).toBeInTheDocument();
    expect(screen.queryByRole('log', { name: /Adventure journal|Dobrodružný deník/i })).toBeNull();
    expect(screen.getByTestId('play-world-location')).toBeInTheDocument();
    expect(screen.getByTestId('adventure-scene-context')).toBeInTheDocument();
    expect(screen.getByTestId('play-top-quest')).toBeInTheDocument();
    expect(screen.getByTestId('play-first-turn-hint')).toBeInTheDocument();
    expect(screen.getByTestId('play-first-turn-hint').textContent).toMatch(/čip|chip/i);
    expect(screen.getByRole('button', { name: /Úkoly|Quests/i })).toBeInTheDocument();
  });

  it('opens the full journal directly from the adventure shortcut rail', () => {
    const onOpenJournal = vi.fn();
    const character = characterStub({
      id: 'journal-shortcut',
      name: 'Novice',
      character_class: 'fighter',
      level: 1,
      hp: 12,
      max_hp: 12,
      location: 'The Whispering Cellar',
      quest_flags: { bell_quest_accepted: true },
      scene_package: cellarPkg(),
    });
    const props: PlayScreenProps = {
      character,
      events: [
        {
          id: 1,
          action: 'inspect stone panel',
          result: 'Cold air slips from behind the sealed stone panel.',
          created_at: '2026-01-01T12:00:00Z',
        },
      ],
      spells: [],
      locations: [],
      busy: false,
      error: null,
      narrationStatus: null,
      onAction: vi.fn(),
      onOpenSheet: vi.fn(),
      onOpenQuests: vi.fn(),
      onOpenMap: vi.fn(),
      onOpenJournal,
    };

    renderCs(<AdventureScreen {...props} />);
    fireEvent.click(screen.getByTestId('play-journal-shortcut'));
    expect(onOpenJournal).toHaveBeenCalledTimes(1);
  });
});
