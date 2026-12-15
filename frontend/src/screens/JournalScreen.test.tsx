import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import { characterStub } from '../test/characterStub';
import type { JournalEvent, ScenePackage } from '../types';
import { JournalScreen } from '../GameScreens';

afterEach(() => cleanup());

function shrinePkg(): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'the_shrine_of_the_forgotten.default',
    location_id: 'The Shrine of the Forgotten',
    description_facts: ['Caldus waits by the cracked altar.'],
    npcs_present: [],
    objects: [],
    interactions: [],
    clues: [],
    quest_context: { main_quest_step_id: 'bell_quest_accepted' },
    risks: [],
    ui_suggestions: [],
    campaign_recall: [
      {
        fact_id: 'clue:bandit:bounty_market_fence',
        summary: 'A singed Bandit Camp bounty still points at Nib.',
      },
    ],
  };
}

describe('JournalScreen interrupt resume', () => {
  it('orients after interrupt with place, Still open, memory, last beat, and Continue', () => {
    localStorage.setItem('app_locale', 'cs');
    const onContinue = vi.fn();
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Shrine of the Forgotten',
      quest_flags: { bell_quest_accepted: true },
      scene_package: shrinePkg(),
    });
    const events: JournalEvent[] = [
      {
        id: 1,
        action: 'talk to Caldus',
        result: 'Caldus lowers his voice about the stolen shrine bell.',
        created_at: '2026-01-01T00:00:00Z',
      },
      {
        id: 2,
        action: 'listen below the shrine',
        result: 'A bell answers from somewhere below.',
        created_at: '2026-01-01T00:01:00Z',
      },
    ];

    render(
      <LocaleProvider>
        <JournalScreen
          events={events}
          character={character}
          onContinueAdventure={onContinue}
        />
      </LocaleProvider>,
    );

    expect(screen.getByTestId('journal-resume-card')).toBeInTheDocument();
    expect(screen.getByTestId('journal-resume-location')).toHaveTextContent(
      /Shrine of the Forgotten|Zapomenut/i,
    );
    expect(screen.getByTestId('journal-still-open-objective')).toHaveAttribute('data-still-open', 'true');
    expect(screen.getByTestId('journal-still-open-objective')).toHaveTextContent(
      /Recover the stolen shrine bell|Ziskej.*zvon|Caldus|Shrine of the Forgotten/i,
    );
    expect(screen.getByTestId('journal-resume-echo')).toHaveTextContent(/Ohořelý plakát v Táboře banditů/);
    expect(screen.getByTestId('journal-resume-echo')).toHaveTextContent('Svět si pamatuje');
    expect(screen.getByTestId('journal-resume-echo')).toHaveTextContent(/bounty|odměn|Nib/i);
    expect(screen.getByTestId('journal-resume-last-beat')).toHaveTextContent(/bell|zvon/i);
    const latestLink = screen.getByRole('link', { name: /přejít na nejnovější záznam/i });
    expect(latestLink).toHaveAttribute('href', '#journal-latest-entry');
    expect(document.getElementById('journal-latest-entry')).toHaveTextContent('listen below the shrine');
    fireEvent.click(screen.getByTestId('journal-continue-adventure'));
    expect(onContinue).toHaveBeenCalledTimes(1);
  });

  it('orients mid-fight interrupt with Return to the fight', () => {
    const onContinue = vi.fn();
    const fighting = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Whispering Cellar',
      in_combat: true,
      combat_turn: 'player',
      combatant: { name: 'Goblin scout', hp: 7, max_hp: 7, armor_class: 13 },
      quest_flags: { bell_quest_accepted: true },
    });
    render(
      <LocaleProvider>
        <JournalScreen
          events={[]}
          character={fighting}
          onContinueAdventure={onContinue}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('journal-combat-interrupt')).toHaveAttribute('data-in-combat', 'true');
    expect(screen.getByTestId('journal-combat-interrupt')).toHaveTextContent(/Goblin scout/i);
    expect(screen.getByTestId('journal-continue-adventure')).toHaveAttribute('data-action', 'return-to-fight');
    fireEvent.click(screen.getByTestId('journal-continue-adventure'));
    expect(onContinue).toHaveBeenCalledTimes(1);
  });

  it('omits the latest-entry jump when there is no player-visible history', () => {
    const character = characterStub({ id: '1', name: 'Hero', character_class: 'fighter' });
    const events: JournalEvent[] = [
      {
        id: 1,
        action: 'system:combat_opened',
        result: 'combat_started',
        created_at: '2026-01-01T00:00:00Z',
      },
    ];
    render(
      <LocaleProvider>
        <JournalScreen events={events} character={character} />
      </LocaleProvider>,
    );
    expect(screen.queryByRole('link', { name: /latest entry|nejnovější záznam/i })).toBeNull();
    expect(document.getElementById('journal-latest-entry')).toBeNull();
  });
});
