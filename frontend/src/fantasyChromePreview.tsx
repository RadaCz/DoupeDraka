import React from 'react';
import { createRoot } from 'react-dom/client';
import { LocaleProvider } from './i18n';
import { CombatScreen } from './screens/CombatScreen';
import { CharacterScreen } from './screens/CharacterScreen';
import { characterStub } from './test/characterStub';
import type { Character, JournalEvent } from './types';
import './styles.css';
import './styles/play.css';

const combatEvents: JournalEvent[] = [
  {
    id: 31,
    action: 'attack',
    result: 'Your blade finds the scout. Steel rings off damp stone.\nHit for 5 damage.',
    created_at: '2026-03-21T12:10:00Z',
    resolution: {
      schema_version: 1,
      status: 'resolved',
      beats: [
        {
          kind: 'attack',
          actor: 'hero',
          outcome: 'hit',
          damage: 5,
          enemy: { hp_current: 2, hp_max: 7, name: 'Goblin scout' },
          hero: { hp_current: 18, hp_max: 22, name: 'Chulimanga' },
        },
      ],
    },
  },
];

const combatHero: Character = characterStub({
  id: 'combat-fantasy',
  name: 'Chulimanga',
  character_class: 'fighter',
  race: 'human',
  level: 2,
  hp: 18,
  max_hp: 22,
  armor_class: 16,
  location: 'The Whispering Cellar',
  inventory: ['longsword', 'Healing potion'],
  in_combat: true,
  combat_turn: 'player',
  combatant: { name: 'Goblin scout', hp: 2, max_hp: 7, armor_class: 13 },
  combat_tactics: {
    distance_ft: 5,
    movement_remaining_ft: 30,
    speed_ft: 30,
    weapon_range: {
      can_attack: true,
      weapon_key: 'longsword',
      weapon_type: 'melee',
      normal_ft: 5,
    },
  },
  quest_flags: { bell_quest_accepted: true },
});

const sheetHero: Character = characterStub({
  id: 'character-fantasy',
  name: 'Chulimanga',
  character_class: 'fighter',
  race: 'human',
  background: 'soldier',
  level: 2,
  hp: 18,
  max_hp: 22,
  armor_class: 16,
  xp: 40,
  gold: 12,
  location: 'The Whispering Cellar',
  inventory: ['longsword', 'shield'],
  item_instances: [
    {
      instance_id: 'w1',
      definition_id: 'longsword',
      name: 'Longsword',
      equipped: true,
      attack_bonus: 0,
      item_kind: 'weapon',
      equipped_slot: 'weapon',
    },
    {
      instance_id: 'a1',
      definition_id: 'chain_mail',
      name: 'Chain mail',
      equipped: true,
      attack_bonus: 0,
      item_kind: 'armor',
      equipped_slot: 'armor',
    },
  ],
  saving_throw_proficiencies: ['strength', 'constitution'],
  speed: 30,
  quest_flags: { bell_quest_accepted: true },
});

function PreviewApp() {
  const params = new URLSearchParams(window.location.search);
  const screen = params.get('screen') === 'character' ? 'character' : 'combat';
  localStorage.setItem('app_locale', 'cs');

  return (
    <LocaleProvider>
      <div
        className={`app-shell play-active${screen === 'combat' ? ' combat-active' : ' character-active'}`}
        data-testid="fantasy-chrome-preview"
        data-screen={screen}
      >
        <main className="main-content">
          {screen === 'combat' ? (
            <CombatScreen
              character={combatHero}
              events={combatEvents}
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
          ) : (
            <CharacterScreen
              character={sheetHero}
              characters={[sheetHero]}
              spells={[]}
              maxLevel={3}
              xpPerLevel={100}
              onSelect={() => undefined}
              onCreate={() => undefined}
            />
          )}
        </main>
        <nav className="bottom-nav" aria-label="Main navigation">
          <button type="button"><span aria-hidden="true">⌂</span><small>Přehled</small></button>
          <button type="button"><span aria-hidden="true">⚔</span><small>Příběh</small></button>
          <button
            type="button"
            className={screen === 'character' ? 'active' : undefined}
            aria-current={screen === 'character' ? 'page' : undefined}
          >
            <span aria-hidden="true">♙</span><small>Postava</small>
          </button>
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
