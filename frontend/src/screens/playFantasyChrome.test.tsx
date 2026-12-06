import type { ReactElement } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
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
    };

    renderCs(<AdventureScreen {...props} />);

    expect(screen.getByTestId('play-hero-name')).toHaveTextContent('Chulimanga');
    expect(screen.getByTestId('play-hero-hp')).toHaveTextContent(/18\s*\/\s*22/);
    const location = screen.getByRole('heading', { level: 1 });
    expect(location).toHaveTextContent(/Šeptající sklep|Whispering Cellar/i);
    expect(location).toHaveClass('play-location-badge');
    expect(screen.getByTestId('play-scene-illustration')).toHaveAttribute(
      'data-location',
      'The Whispering Cellar',
    );
    const scene = screen.getByTestId('adventure-scene-context');
    expect(scene).toHaveClass('adventure-scene-parchment');
    expect(scene).toHaveTextContent(/Kamenná deska|Stone panel/i);
    expect(scene).toHaveTextContent(/Noise may draw|hluk|hroz/i);
    expect(
      screen.getByPlaceholderText(/Co uděláš\? Popiš to vlastními slovy|What will you do\? Describe it in your own words/i),
    ).toBeInTheDocument();
    expect(screen.getByTestId('play-scene-illustration')).toHaveAttribute('data-scene-kind', 'cellar');
    expect(screen.getByTestId('play-scene-atmosphere')).toBeInTheDocument();
    expect(screen.getByTestId('play-story-peek')).toBeInTheDocument();
    expect(document.querySelector('[data-play-composition="scene-dominant"]')).toBeTruthy();
  });
});
