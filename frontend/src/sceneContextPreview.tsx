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
    events: [
      {
        id: 41,
        action: 'talk to Caldus about the shrine bell',
        result: 'Caldus waits by the cracked altar, listening for news of the stolen shrine bell.',
        created_at: '2026-03-21T12:20:00Z',
      },
    ],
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
    events: [
      {
        id: 51,
        action: 'ask Nib about the shrine bell',
        result: 'Stall lanterns spit green sparks over mismatched charms.',
        created_at: '2026-03-21T12:30:00Z',
      },
    ],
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
  {
    id: 'bandit-scenic',
    label: 'Bandit Camp scenic SVG plate (no painted WebP)',
    events: [
      {
        id: 61,
        action: 'survey The Bandit Camp',
        result: 'Cookfire smoke hangs under the cave lip; a ledger scrap flutters by a crate.',
        created_at: '2026-03-21T12:40:00Z',
      },
    ],
    character: characterStub({
      id: 'bandit',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Bandit Camp',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkg('The Bandit Camp', {
        description_facts: [
          'Cookfire smoke hangs under the cave lip.',
          'A wounded runner watches from the shadows.',
        ],
        objects: [
          {
            object_id: 'bandit_cookfire',
            label: 'Cookfire',
            inspectable: true,
            state: 'lit',
          },
        ],
        interactions: [
          {
            interaction_id: 'bandit.survey_camp',
            label: 'Survey the camp',
            category: 'inspect',
            suggested_action_text: 'survey the camp',
          },
        ],
        risks: [
          {
            risk_id: 'bandit_patrol',
            summary: 'A loud approach may wake the captain.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'bandit.survey_camp',
            label_key: 'Survey the camp',
            action: 'survey the camp',
            priority: 80,
          },
        ],
      }),
    }),
  },
  {
    id: 'river-scenic',
    label: 'Underground River scenic SVG plate (no painted WebP)',
    events: [
      {
        id: 91,
        action: 'survey The Underground River',
        result: 'Black water whispers past echoing stone; the current tugs at your boots.',
        created_at: '2026-03-21T13:10:00Z',
      },
    ],
    character: characterStub({
      id: 'river',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Underground River',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkg('The Underground River', {
        description_facts: [
          'Black water whispers past echoing stone; the current tugs at your boots.',
          'Moss slick stones mark a ford toward the crypt.',
        ],
        objects: [
          {
            object_id: 'river_ford',
            label: 'Mossy ford',
            inspectable: true,
            state: 'open',
          },
        ],
        interactions: [
          {
            interaction_id: 'river.study_current',
            label: 'Study the current',
            category: 'inspect',
            suggested_action_text: 'study the current',
          },
        ],
        risks: [
          {
            risk_id: 'river_slip',
            summary: 'A wrong step on the ford may dunk you into the black water.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'river.study_current',
            label_key: 'Study the current',
            action: 'study the current',
            priority: 80,
          },
        ],
      }),
    }),
  },
  {
    id: 'crypt-scenic',
    label: 'Forgotten Crypt scenic SVG plate (no painted WebP)',
    events: [
      {
        id: 81,
        action: 'survey The Forgotten Crypt',
        result: 'Collapsed biers and cracked skulls remember a burial rite gone wrong.',
        created_at: '2026-03-21T13:00:00Z',
      },
    ],
    character: characterStub({
      id: 'crypt',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 2,
      hp: 18,
      max_hp: 22,
      location: 'The Forgotten Crypt',
      quest_flags: { bell_quest_accepted: true, vault_unlocked: true },
      scene_package: pkg('The Forgotten Crypt', {
        description_facts: [
          'Collapsed biers lean toward the vault route.',
          'Cold draft from the unlocked echo chamber stirs bone dust across the floor.',
        ],
        objects: [
          {
            object_id: 'crypt_bier',
            label: 'Collapsed bier',
            inspectable: true,
            state: 'broken',
          },
        ],
        interactions: [
          {
            interaction_id: 'crypt.study_biers',
            label: 'Study the collapsed biers',
            category: 'inspect',
            suggested_action_text: 'study the collapsed biers',
          },
        ],
        risks: [
          {
            risk_id: 'crypt_bone_dust',
            summary: 'Disturbing the biers may choke the chamber with bone dust.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'crypt.study_biers',
            label_key: 'Study the collapsed biers',
            action: 'study the collapsed biers',
            priority: 80,
          },
        ],
      }),
    }),
  },
  {
    id: 'pit-scenic',
    label: "Bell Warden's Pit scenic SVG plate (no painted WebP)",
    events: [
      {
        id: 101,
        action: "travel to The Bell Warden's Pit",
        result: 'Chalk scrapes mark a frantic route down the pit rim — the freed vault scribe passed this way.',
        created_at: '2026-03-21T13:20:00Z',
      },
    ],
    character: characterStub({
      id: 'pit',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 3,
      hp: 22,
      max_hp: 28,
      location: "The Bell Warden's Pit",
      quest_flags: {
        bell_quest_accepted: true,
        vault_unlocked: true,
        mc_freed_prisoner: true,
      },
      scene_package: pkg("The Bell Warden's Pit", {
        description_facts: [
          'Chalk scrapes mark a frantic route down the pit rim.',
          'Below, shackled bells rattle as the Warden stirs.',
        ],
        objects: [
          {
            object_id: 'pit_rim',
            label: 'Pit rim',
            inspectable: true,
            state: 'open',
          },
        ],
        interactions: [
          {
            interaction_id: 'pit.study_rim',
            label: 'Study the pit rim',
            category: 'inspect',
            suggested_action_text: 'study the pit rim',
          },
        ],
        risks: [
          {
            risk_id: 'pit_warden_stir',
            summary: 'Lingering on the rim may draw the Warden upward.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'pit.study_rim',
            label_key: 'Study the pit rim',
            action: 'study the pit rim',
            priority: 80,
          },
        ],
      }),
    }),
  },
  {
    id: 'vault-scenic',
    label: 'Vault of Echoes scenic SVG plate (no painted WebP)',
    events: [
      {
        id: 71,
        action: 'survey The Vault of Echoes',
        result: 'Hanging bells shiver above a cold spiral pit.',
        created_at: '2026-03-21T12:50:00Z',
      },
    ],
    character: characterStub({
      id: 'vault',
      name: 'Chulimanga',
      character_class: 'fighter',
      level: 3,
      hp: 22,
      max_hp: 28,
      location: 'The Vault of Echoes',
      quest_flags: { bell_quest_accepted: true, vault_unlocked: true },
      scene_package: pkg('The Vault of Echoes', {
        description_facts: [
          'Hanging bells shiver above a cold spiral pit.',
          'Echoes answer every footfall twice.',
        ],
        objects: [
          {
            object_id: 'vault_bell_row',
            label: 'Hanging bells',
            inspectable: true,
            state: 'still',
          },
        ],
        interactions: [
          {
            interaction_id: 'vault.survey_bells',
            label: 'Study the hanging bells',
            category: 'inspect',
            suggested_action_text: 'study the hanging bells',
          },
        ],
        risks: [
          {
            risk_id: 'vault_echo_alert',
            summary: 'Loud noise may wake what sleeps below.',
          },
        ],
        ui_suggestions: [
          {
            interaction_id: 'vault.survey_bells',
            label_key: 'Study the hanging bells',
            action: 'study the hanging bells',
            priority: 80,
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
