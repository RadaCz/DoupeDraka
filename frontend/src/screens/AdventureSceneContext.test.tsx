import type { ReactElement } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { LocaleProvider } from '../i18n';
import { characterStub } from '../test/characterStub';
import type { ScenePackage } from '../types';
import { AdventureSceneContext } from './AdventureSceneContext';
import { AdventureScreen } from './AdventureScreen';
import type { PlayScreenProps } from './sharedPlayUI';

function renderCs(ui: ReactElement) {
  localStorage.setItem('app_locale', 'cs');
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

afterEach(() => cleanup());

function shrinePkg(): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'the_shrine_of_the_forgotten.default',
    location_id: 'The Shrine of the Forgotten',
    description_facts: ['Caldus waits by the cracked altar, listening for news of the stolen shrine bell.'],
    npcs_present: [
      {
        npc_id: 'caldus',
        display_name: 'Caldus',
        role: 'caretaker',
        talk_available: true,
        talk_action_hint: 'talk to Caldus about the shrine bell',
      },
    ],
    objects: [],
    interactions: [
      {
        interaction_id: 'shrine.talk_caldus_bell',
        label: 'Talk to Caldus about the bell',
        category: 'quest',
        suggested_action_text: 'talk to Caldus about the shrine bell',
      },
    ],
    clues: [],
    quest_context: { main_quest_step_id: 'bell_quest_accepted' },
    risks: [],
    ui_suggestions: [],
  };
}

function cellarPkg(): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: 'the_whispering_cellar.default',
    location_id: 'The Whispering Cellar',
    description_facts: ['Damp stone and a sealed panel wait in the dark.'],
    npcs_present: [],
    objects: [
      {
        object_id: 'cellar_stone_panel',
        label: 'Stone panel',
        state: 'sealed',
        inspectable: true,
      },
    ],
    interactions: [
      {
        interaction_id: 'cellar.inspect_panel',
        label: 'Inspect the stone panel',
        category: 'explore',
        suggested_action_text: 'inspect the stone panel',
      },
    ],
    clues: [],
    quest_context: { main_quest_step_id: 'bell_quest_accepted' },
    risks: [
      {
        risk_id: 'cellar_panel_noise',
        summary: 'Forcing the panel may draw attention from deeper tunnels.',
      },
    ],
    ui_suggestions: [],
  };
}

describe('AdventureSceneContext', () => {
  it('auto-opens place furniture after arrive so Inspect is not buried', () => {
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Whispering Cellar',
      scene_package: cellarPkg(),
    });

    renderCs(
      <AdventureSceneContext
        character={character}
        onAction={vi.fn()}
      />,
    );

    const root = screen.getByTestId('adventure-scene-context');
    expect(root).toHaveClass('is-open');
    expect(screen.getByTestId('play-situation-title')).toHaveTextContent(/Stone panel|Kamenná deska/i);
    expect(screen.getByRole('button', { name: /Inspect|Prozkoumat/i })).toBeInTheDocument();
  });

  it('keeps the complete atmosphere and a single object accessible in compact scene details', () => {
    const onAction = vi.fn();
    const pkg = cellarPkg();
    pkg.risks = [];
    pkg.quest_context = { main_quest_step_id: 'bell_quest_accepted' };
    const character = characterStub({
      id: 'compact-cellar',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Whispering Cellar',
      scene_package: pkg,
    });
    localStorage.setItem('app_locale', 'en');
    render(
      <LocaleProvider>
        <AdventureSceneContext character={character} playerFacingCompact
          autoExpandOnArrive={false} atmosphereOnIllustration onAction={onAction} />
      </LocaleProvider>,
    );
    expect(screen.queryByTestId('scene-full-atmosphere')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Scene details' }));
    expect(screen.getByTestId('scene-full-atmosphere')).toHaveTextContent('Damp stone and a sealed panel wait in the dark.');
    fireEvent.click(screen.getByRole('button', { name: 'Inspect' }));
    expect(onAction).toHaveBeenCalledWith('inspect the stone panel');
    fireEvent.click(screen.getByRole('button', { name: 'Hide details' }));
    expect(screen.queryByTestId('scene-full-atmosphere')).toBeNull();
  });

  it('shows remembered campaign consequences in Czech inside the Play scene', () => {
    const pkg: ScenePackage = {
      ...shrinePkg(),
      description_facts: [],
      campaign_recall: [
        {
          fact_id: 'moral:vault:freed_chained_scribe',
          summary: 'You freed the chained vault scribe — chalk arrows, Mara\'s lantern, and Nib\'s softer potions still mark that quiet mercy.',
        },
      ],
    };
    const character = characterStub({
      id: 'memory-in-scene',
      name: 'Hero',
      character_class: 'cleric',
      location: 'The Shrine of the Forgotten',
      scene_package: pkg,
    });

    renderCs(
      <AdventureSceneContext
        character={character}
        playerFacingCompact
        autoExpandOnArrive={false}
      />,
    );

    const echo = screen.getByTestId('adventure-scene-echo');
    expect(echo).toHaveTextContent('Svět si pamatuje');
    expect(echo).toHaveTextContent(/Osvobodil jsi spoutaného písaře/);
    expect(echo).not.toHaveTextContent(/You freed the chained vault scribe/);
  });

  it('labels vault captive Free and routes free-the-prisoner through onAction', () => {
    const onAction = vi.fn();
    const character = characterStub({
      id: '2',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Vault of Echoes',
      scene_package: {
        schema_version: 1,
        content_version: 'chapter_one_v1',
        scene_id: 'the_vault_of_echoes.default',
        location_id: 'The Vault of Echoes',
        description_facts: ['Falling stones have already shaken this stretch of the vault.'],
        npcs_present: [],
        objects: [
          {
            object_id: 'vault_captive',
            label: 'Chained prisoner',
            state: 'chained',
            inspectable: true,
          },
        ],
        interactions: [
          {
            interaction_id: 'vault.free_prisoner',
            label: 'Free the prisoner',
            category: 'manipulate',
            suggested_action_text: 'free the prisoner',
          },
        ],
        clues: [],
        quest_context: { main_quest_step_id: 'vault_unlocked' },
        risks: [],
        ui_suggestions: [],
      },
    });

    renderCs(
      <AdventureSceneContext character={character} expandedByDefault onAction={onAction} />,
    );

    fireEvent.click(screen.getByRole('button', { name: /Free|Osvobodit/i }));
    expect(onAction).toHaveBeenCalledWith('free the prisoner');
  });

  it('stays available after journal events and routes Talk through onAction', () => {
    const onAction = vi.fn();
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Shrine of the Forgotten',
      scene_package: shrinePkg(),
    });

    renderCs(
      <AdventureSceneContext
        character={character}
        expandedByDefault
        onAction={onAction}
      />,
    );

    expect(screen.getByTestId('adventure-scene-context')).toHaveAttribute(
      'data-location',
      'The Shrine of the Forgotten',
    );
    expect(screen.getByTestId('play-situation-title')).toHaveTextContent('Caldus');
    fireEvent.click(screen.getByRole('button', { name: /Mluvit|Talk/i }));
    expect(onAction).toHaveBeenCalledWith('talk to Caldus about the shrine bell');
  });

  it('keeps scene context on AdventureScreen after the first journal event', () => {
    const character = characterStub({
      id: '1',
      name: 'Hero',
      character_class: 'fighter',
      location: 'The Shrine of the Forgotten',
      scene_package: shrinePkg(),
    });
    const props: PlayScreenProps = {
      character,
      events: [
        {
          id: 1,
          action: 'look around',
          result: 'The cracked altar waits in silence.',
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
    expect(screen.getByTestId('adventure-scene-context')).toBeInTheDocument();
    expect(screen.queryByText(/Kde jsi a co chceš|Where you are and what you want/i)).not.toBeInTheDocument();
  });
});
