import React from 'react';
import { createRoot } from 'react-dom/client';
import { LocaleProvider } from './i18n';
import { AdventureScreen } from './screens/AdventureScreen';
import { characterStub } from './test/characterStub';
import type { Character, JournalEvent, ScenePackage } from './types';
import './styles.css';
import './styles/play.css';

function pkg(
  location: string,
  overrides: Partial<ScenePackage> = {},
): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_v1',
    scene_id: `${location.toLowerCase().replace(/\s+/g, '_')}.default`,
    location_id: location,
    description_facts: [],
    campaign_recall: [],
    npcs_present: [],
    objects: [],
    interactions: [],
    clues: [],
    quest_context: { main_quest_step_id: 'bell_quest_accepted' },
    risks: [],
    ui_suggestions: [
      {
        interaction_id: 'explore.survey',
        label_key: 'Survey the area',
        action: `search ${location}`,
        priority: 40,
      },
      {
        interaction_id: 'travel.map',
        label_key: 'Travel',
        action: 'open map',
        priority: 20,
      },
    ],
    ...overrides,
  };
}

const afterTurn: JournalEvent[] = [
  {
    id: 11,
    action: 'search The Whispering Cellar',
    result: 'Scratches ring a heavy stone panel set into the wall.',
    created_at: '2026-03-21T12:00:00Z',
  },
];

const openIntentEvents: JournalEvent[] = [
  {
    id: 21,
    action: 'Prohlédnu si škrábance kolem desky.',
    result: 'New discovery: Scratches around a stone panel mark the cellar\'s hidden passage.',
    created_at: '2026-03-21T12:05:00Z',
  },
  {
    id: 22,
    action: 'Přiložím ucho ke škvíře.',
    result: 'You press an ear to the crack. Beyond the stone: hollow space, a faint draft, and distant dripping.',
    created_at: '2026-03-21T12:06:00Z',
  },
];

const fixtures: Array<{ id: string; label: string; character: Character; events: JournalEvent[] }> = [
  {
    id: 'cellar-open-intent',
    label: 'Cellar after open-intent inspect + listen',
    events: openIntentEvents,
    character: characterStub({
      id: 'open-intent',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Whispering Cellar',
      inventory: ['dagger', "thieves' tools"],
      quest_flags: { cellar_panel_marked: true, bell_quest_accepted: true },
      scene_package: pkg('The Whispering Cellar', {
        description_facts: [
          'Zpoza kamenné desky táhne chlad. Ve spáře zahlédneš čerstvé škrábance.',
          'Něco ji drží zevnitř.',
        ],
        objects: [
          {
            object_id: 'cellar_stone_panel',
            label: 'Stone panel',
            inspectable: true,
            state: 'sealed',
          },
        ],
        interactions: [
          {
            interaction_id: 'cellar.panel_force',
            label: 'Force the stone panel',
            category: 'manipulate',
            suggested_action_text: 'force open the stone panel',
          },
          {
            interaction_id: 'cellar.panel_dex',
            label: 'Work the panel mechanism',
            category: 'manipulate',
            suggested_action_text: 'work the panel mechanism',
          },
        ],
        risks: [
          {
            risk_id: 'cellar_panel_force_noise',
            summary: 'Forcing the panel may alert nearby threats on your next explore.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'cellar.panel_dex',
            label_key: 'Work the panel mechanism',
            action: 'work the panel mechanism',
            priority: 80,
          },
          {
            interaction_id: 'cellar.panel_force',
            label_key: 'Force the stone panel',
            action: 'force open the stone panel',
            priority: 70,
          },
        ],
      }),
    }),
  },
  {
    id: 'cellar-after-turn',
    label: 'Whispering Cellar after first turn',
    events: afterTurn,
    character: characterStub({
      id: 'cellar',
      name: 'Mira',
      character_class: 'rogue',
      location: 'The Whispering Cellar',
      quest_flags: { cellar_panel_marked: true },
      scene_package: pkg('The Whispering Cellar', {
        description_facts: [
          'Damp stone breathes cold air through the Whispering Cellar.',
          'Scratches ring a heavy stone panel set into the wall.',
        ],
        objects: [
          {
            object_id: 'cellar_stone_panel',
            label: 'Stone panel',
            inspectable: true,
            state: 'sealed',
          },
        ],
        interactions: [
          {
            interaction_id: 'cellar.inspect_panel',
            label: 'Inspect the stone panel',
            category: 'inspect',
            suggested_action_text: 'inspect the stone panel',
          },
        ],
        risks: [
          {
            risk_id: 'cellar_panel_force_noise',
            summary: 'Forcing the panel may alert nearby threats on your next explore.',
          },
        ],
      }),
    }),
  },
  {
    id: 'corridor-scenic',
    label: 'Sunken Corridor scenic SVG plate (no painted WebP)',
    events: [
      {
        id: 31,
        action: 'study the wet footprints',
        result: 'Fresh tracks cross the wet stone toward the shrine light ahead.',
        created_at: '2026-03-21T12:10:00Z',
      },
    ],
    character: characterStub({
      id: 'corridor',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Sunken Corridor',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkg('The Sunken Corridor', {
        description_facts: [
          'Black water whispers past echoing stone.',
          'Wet footprints trail toward the shrine light ahead.',
        ],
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
      }),
    }),
  },
  {
    id: 'shrine-caldus',
    label: 'Shrine of the Forgotten with Caldus',
    events: afterTurn,
    character: characterStub({
      id: 'shrine',
      name: 'Mira',
      character_class: 'rogue',
      location: 'The Shrine of the Forgotten',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkg('The Shrine of the Forgotten', {
        description_facts: [
          'Caldus waits by the cracked altar, listening for news of the stolen shrine bell.',
        ],
        npcs_present: [
          {
            npc_id: 'caldus',
            display_name: 'Caldus',
            role: 'caretaker',
            talk_available: true,
            talk_action_hint: 'talk to Caldus about the shrine bell',
          },
        ],
        interactions: [
          {
            interaction_id: 'shrine.talk_caldus_bell',
            label: 'Talk to Caldus about the bell',
            category: 'quest',
            suggested_action_text: 'talk to Caldus about the shrine bell',
          },
        ],
        quest_context: { main_quest_step_id: 'bell_acquired' },
        ui_suggestions: [
          {
            interaction_id: 'shrine.talk_caldus_bell',
            label_key: 'Talk to Caldus about the bell',
            action: 'talk to Caldus about the shrine bell',
            priority: 90,
          },
        ],
      }),
    }),
  },
  {
    id: 'market-nib',
    label: 'Goblin Market with Nib',
    events: afterTurn,
    character: characterStub({
      id: 'market',
      name: 'Mira',
      character_class: 'rogue',
      location: 'The Goblin Market',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkg('The Goblin Market', {
        description_facts: [
          'Stall lanterns spit green sparks over mismatched charms.',
        ],
        npcs_present: [
          {
            npc_id: 'nib',
            display_name: 'Nib',
            role: 'trader',
            talk_available: true,
            talk_action_hint: 'ask Nib about the shrine bell',
          },
        ],
        interactions: [
          {
            interaction_id: 'market.ask_nib_bell',
            label: 'Ask Nib about the shrine bell',
            category: 'quest',
            suggested_action_text: 'ask Nib about the shrine bell',
          },
        ],
        quest_context: { main_quest_step_id: 'bell_acquired' },
        ui_suggestions: [
          {
            interaction_id: 'market.ask_nib_bell',
            label_key: 'Ask Nib about the shrine bell',
            action: 'ask Nib about the shrine bell',
            priority: 90,
          },
        ],
      }),
    }),
  },
  {
    id: 'cellar-reload',
    label: 'Cellar after reload (same package state)',
    events: afterTurn,
    character: characterStub({
      id: 'reload',
      name: 'Mira',
      character_class: 'rogue',
      location: 'The Whispering Cellar',
      quest_flags: { cellar_panel_marked: true },
      scene_package: pkg('The Whispering Cellar', {
        description_facts: [
          'Damp stone breathes cold air through the Whispering Cellar.',
          'Scratches ring a heavy stone panel set into the wall.',
        ],
        objects: [
          {
            object_id: 'cellar_stone_panel',
            label: 'Stone panel',
            inspectable: true,
            state: 'sealed',
          },
        ],
        interactions: [
          {
            interaction_id: 'cellar.inspect_panel',
            label: 'Inspect the stone panel',
            category: 'inspect',
            suggested_action_text: 'inspect the stone panel',
          },
        ],
        risks: [
          {
            risk_id: 'cellar_panel_force_noise',
            summary: 'Forcing the panel may alert nearby threats on your next explore.',
          },
        ],
      }),
    }),
  },
];

function PreviewApp() {
  const params = new URLSearchParams(window.location.search);
  const id = params.get('fixture') || 'cellar-after-turn';
  const fixture = fixtures.find(item => item.id === id) ?? fixtures[0];
  localStorage.setItem('app_locale', 'cs');

  return (
    <LocaleProvider>
      <div className="app-shell play-active" data-testid="fantasy-play-preview">
        <main className="main-content">
          <AdventureScreen
            character={fixture.character}
            events={fixture.events}
            spells={[]}
            locations={[]}
            busy={false}
            error={null}
            narrationStatus={null}
            onAction={() => undefined}
            onOpenSheet={() => undefined}
            onOpenMap={() => undefined}
            onOpenQuests={() => undefined}
          />
        </main>
        <nav className="bottom-nav" aria-label="Main navigation">
          <button type="button"><span aria-hidden="true">⌂</span><small>Přehled</small></button>
          <button type="button" className="active" aria-current="page"><span aria-hidden="true">⚔</span><small>Příběh</small></button>
          <button type="button"><span aria-hidden="true">♙</span><small>Postava</small></button>
          <button type="button"><span aria-hidden="true">•••</span><small>Více</small></button>
        </nav>
      </div>
    </LocaleProvider>
  );
}

createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <PreviewApp />
  </React.StrictMode>,
);
