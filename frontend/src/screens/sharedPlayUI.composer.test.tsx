import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import { ActionComposer, PlayCharacterStatusRail } from './sharedPlayUI';
import type { Character, JournalEvent, Spell } from '../types';

const hero: Character = {
  id: '1',
  name: 'Lira',
  race: 'human',
  character_class: 'wizard',
  level: 1,
  abilities: { strength: 10, dexterity: 14, constitution: 12, intelligence: 16, wisdom: 10, charisma: 10 },
  hp: 8,
  max_hp: 8,
  armor_class: 12,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 5,
  inventory: [],
  item_instances: [],
  location: 'The Whispering Cellar',
  in_combat: false,
  spell_slots: {},
  max_spell_slots: { '1': 2 },
  known_spells: ['Magic Missile'],
  prepared_spells: ['Magic Missile'],
  spellcasting_ability: 'int',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
};

const spells: Spell[] = [
  {
    name: 'Magic Missile',
    level: 1,
    text: 'Three darts',
    effect_modeled: true,
    school: 'evocation',
    casting_time: '1 action',
    range: '120 ft',
  },
];

const composerBase = {
  error: null,
  narrationStatus: null as 'narrated' | 'fallback' | null,
};

function renderComposer(character: Character = { ...hero, spell_slots: { '1': 2 } }, availableSpells: Spell[] = spells) {
  return render(
    <LocaleProvider>
      <ActionComposer
        {...composerBase}
        character={character}
        spells={availableSpells}
        events={[]}
        locations={[]}
        busy={false}
        onAction={() => {}}
        onOpenSheet={() => {}}
      />
    </LocaleProvider>,
  );
}

describe('Adventure resource status', () => {
  it('shows exhausted and remaining slots for a prepared-only caster', () => {
    const cleric: Character = {
      ...hero,
      character_class: 'cleric',
      known_spells: [],
      prepared_spells: ['Bless'],
      spell_slots: { '1': 0, '2': 1 },
      max_spell_slots: { '1': 4, '2': 2 },
    };
    render(<LocaleProvider><PlayCharacterStatusRail character={cleric} /></LocaleProvider>);
    expect(screen.getByTestId('play-character-rail')).toHaveTextContent('L1: 0/4 · L2: 1/2');
  });

  it('does not show a slot counter for a cantrip-only hero without slot capacity', () => {
    render(<LocaleProvider><PlayCharacterStatusRail character={{
      ...hero, known_spells: ['Fire Bolt'], prepared_spells: [], max_spell_slots: {},
    }} /></LocaleProvider>);
    expect(screen.getByTestId('play-character-rail').querySelector('.play-character-rail-slots')).toBeNull();
  });
});

describe('ActionComposer mobile UX', () => {
  it('opens help from action sheet and closes with Close help', () => {
    renderComposer();
    fireEvent.click(screen.getByRole('button', { name: /Play actions/i }));
    fireEvent.click(screen.getByRole('button', { name: /How to play/i }));
    const help = screen.getByRole('dialog', { name: /How to play/i });
    expect(help).toBeInTheDocument();
    expect(help).toHaveTextContent(/own words|vlastními slovy/i);
    expect(help).not.toHaveTextContent(/six-sided die|šestistrannou kostkou/i);
    fireEvent.click(within(help).getByRole('button', { name: /Close help/i }));
    expect(screen.queryByRole('dialog', { name: /How to play/i })).not.toBeInTheDocument();
  });

  it('closes action sheet on Escape', () => {
    renderComposer();
    fireEvent.click(screen.getByRole('button', { name: /Play actions/i }));
    expect(screen.getByRole('dialog', { name: /Play actions/i })).toBeInTheDocument();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(screen.queryByRole('dialog', { name: /Play actions/i })).not.toBeInTheDocument();
  });

  it('explains exhausted slots while leaving known cantrips selectable', () => {
    const cantrip: Spell = { ...spells[0], name: 'Fire Bolt', level: 0 };
    renderComposer(
      {
        ...hero,
        known_spells: ['Magic Missile', 'Fire Bolt'],
        prepared_spells: ['Magic Missile', 'Fire Bolt'],
        spell_slots: {},
      },
      [...spells, cantrip],
    );
    fireEvent.click(screen.getByRole('button', { name: /Play actions/i }));
    fireEvent.click(screen.getByRole('button', { name: /Cast spell/i }));
    const sheet = screen.getByRole('dialog', { name: /Pick a spell/i });
    const blocked = within(sheet).getByRole('button', { name: /Magic Missile/i });
    expect(blocked).toBeDisabled();
    expect(blocked).toHaveTextContent('You have no spell slots available for this spell level.');
    fireEvent.click(within(sheet).getByRole('button', { name: /Fire Bolt/i }));
    expect(screen.getByLabelText(/Your action/i)).toHaveValue('cast Fire Bolt');
  });

  it('picks a spell from the visible sheet', () => {
    renderComposer();
    fireEvent.click(screen.getByRole('button', { name: /Play actions/i }));
    fireEvent.click(screen.getByRole('button', { name: /Cast spell/i }));
    const sheet = screen.getByRole('dialog', { name: /Pick a spell/i });
    fireEvent.click(within(sheet).getByRole('button', { name: /Magic Missile/i }));
    expect(screen.getByLabelText(/Your action/i)).toHaveValue('cast Magic Missile');
  });

  it('does not open an empty spell sheet when main action is spent in combat', () => {
    renderComposer({
      ...hero,
      in_combat: true,
      combat_turn: 'player',
      combat_flags: { action_used: true },
      spell_slots: { '1': 2 },
      combatant: { name: 'Goblin', hp: 5, max_hp: 7, armor_class: 13 },
    });
    fireEvent.click(screen.getByRole('button', { name: /Play actions/i }));
    const castButton = screen.getByRole('button', { name: /Cast spell/i });
    expect(castButton).toBeDisabled();
    fireEvent.click(castButton);
    expect(screen.queryByRole('dialog', { name: /Pick a spell/i })).not.toBeInTheDocument();
  });

  it('pins explore.survey and submits immediately without a delayed second action', () => {
    vi.useFakeTimers();
    const heroWithSurvey: Character = {
      ...hero,
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_slice_v1',
        scene_id: 'cellar_test',
        location_id: 'The Whispering Cellar',
        ui_suggestions: [
          {
            interaction_id: 'explore.survey',
            label_key: 'Survey the area',
            action: 'search The Whispering Cellar',
            priority: 10,
          },
          {
            interaction_id: 'cellar.inspect_panel',
            label_key: 'Inspect the stone panel',
            action: 'inspect the stone panel',
            priority: 40,
          },
        ],
      },
    };
    const actions: string[] = [];
    const { rerender } = render(
      <LocaleProvider>
        <ActionComposer
          {...composerBase}
          character={heroWithSurvey}
          spells={spells}
          events={[]}
          locations={[]}
          busy={false}
          onAction={text => actions.push(text)}
          onOpenSheet={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByRole('button', { name: /Inspect the stone panel/i })).toBeInTheDocument();
    const explore = screen.getByTestId('explore-dice-chip');
    expect(explore).toHaveClass('explore-dice-chip');
    expect(explore).toHaveAttribute('data-interaction-id', 'explore.survey');
    expect(explore).toHaveTextContent(/Roll explore d6|Hod průzkum 1d6/i);
    fireEvent.click(explore);
    expect(actions).toEqual(['search The Whispering Cellar']);
    rerender(
      <LocaleProvider>
        <ActionComposer
          {...composerBase}
          character={heroWithSurvey}
          spells={spells}
          events={[]}
          locations={[]}
          busy
          onAction={text => actions.push(text)}
          onOpenSheet={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('explore-dice-chip')).toHaveClass('explore-dice-chip--active');
    fireEvent.click(screen.getByTestId('explore-dice-chip'));
    vi.advanceTimersByTime(500);
    expect(actions).toEqual(['search The Whispering Cellar']);
    vi.useRealTimers();
  });

  it('lands the d6 face when a new Exploration roll journal line arrives', () => {
    vi.useFakeTimers();
    const actions: string[] = [];
    const heroWithSurvey: Character = {
      ...hero,
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_slice_v1',
        scene_id: 'cellar_test',
        location_id: 'The Whispering Cellar',
        ui_suggestions: [
          {
            interaction_id: 'explore.survey',
            label_key: 'Survey the area',
            action: 'search The Whispering Cellar',
            priority: 10,
          },
        ],
      },
    };
    const journalEvent: JournalEvent = {
      id: 1,
      created_at: '2026-01-01T00:00:00.000Z',
      action: 'search The Whispering Cellar',
      result: 'Cold stone.\n\nExploration roll: 4 on a six-sided die.',
    };
    const { rerender } = render(
      <LocaleProvider>
        <ActionComposer
          {...composerBase}
          character={heroWithSurvey}
          spells={spells}
          events={[]}
          locations={[]}
          busy={false}
          onAction={text => actions.push(text)}
          onOpenSheet={() => {}}
        />
      </LocaleProvider>,
    );
    fireEvent.click(screen.getByTestId('explore-dice-chip'));
    rerender(
      <LocaleProvider>
        <ActionComposer
          {...composerBase}
          character={heroWithSurvey}
          spells={spells}
          events={[journalEvent]}
          locations={[]}
          busy
          onAction={text => actions.push(text)}
          onOpenSheet={() => {}}
        />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('explore-dice-chip')).toHaveAttribute('data-explore-phase', 'spinning');
    act(() => {
      vi.advanceTimersByTime(400);
    });
    const explore = screen.getByTestId('explore-dice-chip');
    expect(explore.querySelector('.explore-dice-face')?.getAttribute('data-face')).toBe('4');
    expect(explore).toHaveClass('explore-dice-chip--landed');
    expect(explore).toHaveAttribute('data-explore-phase', 'landed');
    expect(explore).toHaveTextContent(/Explore roll: 4|Průzkum: 4/i);
    rerender(
      <LocaleProvider>
        <ActionComposer
          {...composerBase}
          character={heroWithSurvey}
          spells={spells}
          events={[journalEvent]}
          locations={[]}
          busy={false}
          onAction={text => actions.push(text)}
          onOpenSheet={() => {}}
        />
      </LocaleProvider>,
    );
    const completedExplore = screen.getByTestId('explore-dice-chip');
    expect(completedExplore.querySelector('.explore-dice-face')?.getAttribute('data-face')).toBe('4');
    expect(completedExplore).toHaveClass('explore-dice-chip--landed');
    expect(completedExplore).toHaveAccessibleName(/Last exploration roll: 4/i);
  });

  afterEach(() => {
    vi.useRealTimers();
  });
});
