import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from './App';
import { resetAppInitForTests } from './authSession';
import { __resetAppSessionForTests } from './App';
import type { Character, JournalEvent } from './types';

const mockCharacter: Character = {
  id: 'hero-1',
  name: 'Rada',
  race: 'human',
  character_class: 'ranger',
  level: 1,
  abilities: { strength: 10, dexterity: 15, constitution: 14, intelligence: 8, wisdom: 13, charisma: 12 },
  hp: 12,
  max_hp: 12,
  armor_class: 14,
  mana: 3,
  max_mana: 3,
  xp: 0,
  gold: 0,
  inventory: ['Traveler’s clothes', 'Longbow'],
  location: 'The Whispering Cellar',
  in_combat: false,
  combatant: null,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: '',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: true,
};

const presetList = [
  { key: 'tank', name: 'Grath', race: 'half_orc', character_class: 'barbarian', role: 'Tank' },
  { key: 'skirmisher', name: 'Vela', race: 'human', character_class: 'rogue', role: 'Skirmisher' },
];

const referenceData = {
  races: [
    { key: 'human', name: 'Human', speed: 30, ability_increase: { strength: 1 }, subraces: [], traits: [{ name: 'Versatile', text: 'Extra language.' }], mvp_playable: true },
    { key: 'elf', name: 'Elf', speed: 30, ability_increase: { dexterity: 2 }, subraces: ['high_elf'], traits: [{ name: 'Keen Senses', text: 'Perception training.' }], mvp_playable: true },
    { key: 'halfling', name: 'Halfling', speed: 25, ability_increase: { dexterity: 2 }, subraces: [], traits: [{ name: 'Lucky', text: 'Reroll 1s.' }], mvp_playable: true },
  ],
  classes: [
    { key: 'fighter', name: 'Fighter', hit_die: 10, primary: 'strength', saving_throws: ['strength', 'constitution'], armor: ['light', 'heavy'], weapons: ['simple', 'martial'], subclasses: [{ name: 'Champion', text: 'A focused martial path.' }], mvp_playable: true },
    { key: 'rogue', name: 'Rogue', hit_die: 8, primary: 'dexterity', saving_throws: ['dexterity', 'intelligence'], armor: ['light'], weapons: ['simple'], subclasses: [{ name: 'Thief', text: 'Fast hands.' }], mvp_playable: true },
    { key: 'cleric', name: 'Cleric', hit_die: 8, primary: 'wisdom', saving_throws: ['wisdom', 'charisma'], armor: ['light'], weapons: ['simple'], subclasses: [{ name: 'Life', text: 'Healing.' }], mvp_playable: true },
    { key: 'wizard', name: 'Wizard', hit_die: 6, primary: 'intelligence', saving_throws: ['intelligence', 'wisdom'], armor: [], weapons: ['daggers'], subclasses: [{ name: 'School of Evocation', text: 'Shape your spells.' }], mvp_playable: true },
  ],
  feats: [{ name: 'Grappler', prerequisite: 'Strength 13', benefits: ['Pin a foe.'] }],
  backgrounds: [
    { key: 'acolyte', mvp_playable: true, name: 'Acolyte', skill_proficiencies: ['Insight', 'Religion'], languages: 2, equipment: [], feature: { name: 'Shelter', text: 'Help from temples.' } },
  ],
  character_creation: {
    standard_array: [15, 14, 13, 12, 10, 8],
    ability_order: ['strength', 'dexterity', 'constitution', 'intelligence', 'wisdom', 'charisma'],
    skill_abilities: { Stealth: 'dexterity', Arcana: 'intelligence' },
    backgrounds: [
      { key: 'acolyte', mvp_playable: true, name: 'Acolyte', skill_proficiencies: ['Insight', 'Religion'], languages: 2, equipment: [], feature: { name: 'Shelter', text: 'Help from temples.' } },
      { key: 'folk_hero', mvp_playable: true, name: 'Folk Hero', skill_proficiencies: ['Animal Handling', 'Survival'], languages: 0, equipment: [], feature: { name: 'Hospitality', text: 'Common folk help you.' } },
      { key: 'sage', mvp_playable: true, name: 'Sage', skill_proficiencies: ['Arcana', 'History'], languages: 2, equipment: [], feature: { name: 'Researcher', text: 'Libraries grant lore.' } },
      { key: 'criminal', mvp_playable: true, name: 'Criminal', skill_proficiencies: ['Deception', 'Stealth'], languages: 0, equipment: [], feature: { name: 'Contact', text: 'Underworld contact.' } },
    ],
    class_skill_picks: {
      wizard: { options: ['Arcana', 'History', 'Investigation'], count: 2 },
      fighter: { options: ['Athletics', 'Perception'], count: 2 },
      rogue: { options: ['Stealth', 'Perception', 'Acrobatics', 'Deception'], count: 4 },
      cleric: { options: ['Insight', 'Medicine', 'Religion'], count: 2 },
    },
    equipment_packages: {
      wizard: { scholar: ['dagger', 'spellbook'] },
      fighter: { guardian: ['shortsword'] },
      rogue: { scout: ['shortsword', 'dagger'] },
      cleric: { warpriest: ['mace'] },
    },
    spell_pick_limits: {
      wizard: { cantrips: 3, level_one_known: 4 },
      cleric: { cantrips: 3, level_one_prepared: 4 },
    },
    spell_options: {
      wizard: {
        cantrips: ['Fire Bolt', 'Light', 'Mage Hand'],
        level_one: ['Magic Missile', 'Shield', 'Burning Hands', 'Mage Armor'],
      },
      cleric: {
        cantrips: ['Guidance', 'Sacred Flame', 'Spare the Dying'],
        level_one: ['Cure Wounds', 'Bless', 'Shield of Faith', 'Guiding Bolt'],
      },
    },
    personality_fields: ['alignment', 'ideal', 'bond', 'flaw', 'backstory'],
  },
  draconic_ancestry: {},
  locations: [
    { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
    { name: 'The Sunken Corridor', connections: ['The Whispering Cellar', 'The Shrine of the Forgotten'] },
    { name: 'The Shrine of the Forgotten', connections: ['The Sunken Corridor', 'The Goblin Market'] },
    { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'] },
  ],
};

const economyData = {
  balance: 100,
  balance_tenths: 1000,
  tier: 'lite',
  tiers: [
    { key: 'lite', label: 'Lite', cost: 0, description: 'Built-in offline storyteller; free changed turns.' },
  ],
  packages: [{ key: 'starter', label: 'Starter', mana: 50, price_rub: 100 }],
};

const spellList = [
  { name: 'Light', level: 0, school: 'evocation', range: 'Touch', text: 'An object shines.', effect_modeled: false },
  { name: 'Fire Bolt', level: 0, school: 'evocation', range: '120 feet', text: 'A mote of fire.', effect_modeled: true },
  { name: 'Cure Wounds', level: 1, school: 'evocation', range: 'Touch', text: 'Restore hit points.', effect_modeled: true },
  { name: 'Magic Missile', level: 1, school: 'evocation', range: '120 feet', text: 'Darts of force.', effect_modeled: true },
  { name: 'Shield', level: 1, school: 'abjuration', range: 'Self', text: 'A magical barrier.', effect_modeled: false },
  { name: 'Fireball', level: 3, school: 'evocation', range: '150 feet', text: 'A bright streak flashes.', effect_modeled: false },
];

function ensureBottomNav() {
  if (!screen.queryByRole('button', { name: 'More' })) {
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));
  }
}

function openMoreSubscreen(label: string | RegExp) {
  ensureBottomNav();
  fireEvent.click(screen.getByRole('button', { name: 'More' }));
  const pattern = typeof label === 'string'
    ? new RegExp(`^${label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i')
    : label;
  fireEvent.click(screen.getByRole('button', { name: pattern }));
}

function jsonResponse(body: unknown, status = 200) {
  return Promise.resolve({
    ok: status >= 200 && status < 300,
    status,
    statusText: status === 402 ? 'Payment Required' : 'Error',
    json: () => Promise.resolve(body),
  } as Response);
}

function setupApp(
  initialCharacters: Character[] = [],
  initialHistory: Record<string, JournalEvent[]> = {},
  options?: {
    streamStatus?: number;
    streamFailures?: number;
    truncateStream?: boolean;
    firstCharacterReadGate?: Promise<void>;
    streamCharacterUpdate?: Partial<Character>;
    settingsPatchGate?: Promise<void>;
    settingsPatchStatus?: number;
  },
) {
  let characters = [...initialCharacters];
  const history = { ...initialHistory };
  const requests: Array<{
    url: string;
    method: string;
    body: Record<string, unknown> | null;
    headers: Record<string, string>;
  }> = [];
  let streamAttempts = 0;
  let characterReads = 0;
  vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = new URL(String(input), 'http://localhost');
    const method = init?.method ?? 'GET';
    const body = typeof init?.body === 'string' ? JSON.parse(init.body) as Record<string, unknown> : null;
    const headers: Record<string, string> = {};
    if (init?.headers) {
      new Headers(init.headers as HeadersInit).forEach((value, key) => {
        headers[key.toLowerCase()] = value;
      });
    }
    requests.push({ url: `${url.pathname}${url.search}`, method, body, headers });

    if (url.pathname === '/api/auth/telegram') return jsonResponse({ access_token: 'memory-only-token' });
    if (url.pathname === '/api/characters' && method === 'GET') return jsonResponse(characters);
    if (url.pathname === '/api/characters/presets' && method === 'GET') return jsonResponse(presetList);
    if (url.pathname === '/api/reference') return jsonResponse(referenceData);
    if (url.pathname === '/api/reference/spells') return jsonResponse(spellList);
    if (url.pathname === '/api/economy' && method === 'GET') return jsonResponse(economyData);
    if (url.pathname === '/api/legal/privacy' && method === 'GET') {
      return jsonResponse({
        draft: true,
        contact: { label: 'Operator', url: 'https://example.com/contact' },
        locales: {
          en: {
            title: 'Privacy policy (draft)',
            updated: '2026-12-06',
            sections: [{ heading: 'What this is', body: 'Playtest draft.' }],
          },
          cs: {
            title: 'Zásady ochrany soukromí (návrh)',
            updated: '2026-12-06',
            sections: [{ heading: 'Co to je', body: 'Návrh pro playtest.' }],
          },
        },
      });
    }

    const eventMatch = url.pathname.match(/^\/api\/characters\/([^/]+)\/events$/);
    if (eventMatch && method === 'GET') return jsonResponse(history[eventMatch[1]] ?? []);

    const characterMatch = url.pathname.match(/^\/api\/characters\/([^/]+)$/);
    if (characterMatch && method === 'GET') {
      const current = characters.find(item => item.id === characterMatch[1]);
      if (!current) return jsonResponse({ detail: 'missing' }, 404);
      characterReads += 1;
      if (characterReads === 1 && options?.firstCharacterReadGate) {
        const snapshot = current;
        await options.firstCharacterReadGate;
        return jsonResponse(snapshot);
      }
      return jsonResponse(current);
    }
    if (characterMatch && method === 'DELETE') {
      const targetId = characterMatch[1];
      const exists = characters.some(item => item.id === targetId);
      if (!exists) return jsonResponse({ detail: 'missing' }, 404);
      characters = characters.filter(item => item.id !== targetId);
      return jsonResponse({ deleted: true, character_id: targetId });
    }

    if (url.pathname === '/api/account/game-data' && method === 'DELETE') {
      const count = characters.length;
      characters = [];
      return jsonResponse({ deleted_characters: count });
    }

    if (url.pathname === '/api/characters' && method === 'POST') {
      const created = {
        ...mockCharacter,
        ...body,
        id: 'created-hero',
        abilities: mockCharacter.abilities,
        max_hp: 12,
        hp: 12,
        location: 'The Whispering Cellar',
      } as Character;
      characters = [...characters, created];
      return jsonResponse(created, 201);
    }

    const presetMatch = url.pathname.match(/^\/api\/characters\/presets\/([^/]+)$/);
    if (presetMatch && method === 'POST') {
      const preset = presetList.find(item => item.key === presetMatch[1]);
      const created = { ...mockCharacter, id: `preset-${presetMatch[1]}`, ...preset } as Character;
      characters = [...characters, created];
      return jsonResponse(created, 201);
    }

    const reviveMatch = url.pathname.match(/^\/api\/characters\/([^/]+)\/revive$/);
    if (reviveMatch && method === 'POST') {
      const current = characters.find(item => item.id === reviveMatch[1])!;
      const lost = Math.min(current.gold, Math.max(1, Math.floor(current.gold / 10)));
      const updated = { ...current, hp: 1, gold: current.gold - lost, in_combat: false, combatant: null };
      characters = characters.map(item => item.id === updated.id ? updated : item);
      return jsonResponse({ character: updated, gold_lost: lost });
    }

    const settingsMatch = url.pathname.match(/^\/api\/characters\/([^/]+)\/settings$/);
    if (settingsMatch && method === 'PATCH') {
      if (options?.settingsPatchGate) await options.settingsPatchGate;
      if (options?.settingsPatchStatus) {
        return jsonResponse({ detail: 'Could not save your language setting.' }, options.settingsPatchStatus);
      }
      const base = characters.find(item => item.id === settingsMatch[1])!;
      const updated = {
        ...base,
        ...body,
        narration_language: typeof body?.language === 'string' ? body.language : base.narration_language,
      } as Character;
      characters = characters.map(item => item.id === updated.id ? updated : item);
      return jsonResponse(updated);
    }

    if (url.pathname === '/api/economy/tier' && method === 'POST') return jsonResponse({ tier: body?.tier });
    if (url.pathname === '/api/tools/combat-calculator' && method === 'POST') {
      return jsonResponse({ base_xp: 50, adjusted_xp: 50, multiplier: 1, band: 'medium', thresholds: { easy: 25, medium: 50, hard: 75, deadly: 100 } });
    }

    const actionMatch = url.pathname.match(/^\/api\/characters\/([^/]+)\/actions\/stream$/);
    if (actionMatch && method === 'POST') {
      streamAttempts += 1;
      if (options?.streamFailures && streamAttempts <= options.streamFailures) {
        return jsonResponse(
          { detail: 'Concurrent idempotency conflict; retry' },
          options.streamStatus ?? 409,
        );
      }
      if (options?.streamStatus === 402) {
        return jsonResponse(
          { detail: 'Not enough narrator credits for this turn. Top up to continue.' },
          402,
        );
      }
      const current = characters.find(item => item.id === actionMatch[1])!;
      const updated = { ...current, hp: current.hp - 1, ...options?.streamCharacterUpdate };
      characters = characters.map(item => item.id === updated.id ? updated : item);
      const nextEvent = { id: (history[updated.id]?.length ?? 0) + 1, action: String(body?.action), result: 'Steel rings.\n\nAttack roll: hit.', created_at: new Date().toISOString() };
      history[updated.id] = [...(history[updated.id] ?? []), nextEvent];
      const payload = {
        events: ['Attack roll: hit.'],
        narration: 'Steel rings.',
        journal_event_id: nextEvent.id,
        narration_status: 'fallback',
        character: updated,
        energy: 99,
        energy_tenths: 990,
        tier: 'normal',
      };
      const encoder = new TextEncoder();
      const frames = [
        `event: turn\ndata: ${JSON.stringify(payload)}\n\n`,
        'event: delta\ndata: {"text":"Steel "}\n\n',
        'event: delta\ndata: {"text":"rings."}\n\n',
        'event: complete\ndata: {"narration":"Steel rings.","narration_status":"fallback"}\n\n',
      ];
      return new Response(new ReadableStream({
        start(controller) {
          void (async () => {
            controller.enqueue(encoder.encode(frames[0]));
            controller.enqueue(encoder.encode(frames[1]));
            await new Promise(resolve => setTimeout(resolve, 80));
            if (!options?.truncateStream) {
              frames.slice(2).forEach(frame => controller.enqueue(encoder.encode(frame)));
            }
            controller.close();
          })();
        },
      }), { headers: { 'Content-Type': 'text/event-stream' } });
    }
    return jsonResponse({ detail: `Unhandled mock route ${method} ${url.pathname}` }, 404);
  }));
  window.Telegram = { WebApp: { initData: 'signed-init-data', ready: vi.fn(), expand: vi.fn() } };
  return requests;
}

describe('Telegram Mini App', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    resetAppInitForTests();
    __resetAppSessionForTests();
    localStorage.clear();
    sessionStorage.clear();
    vi.stubGlobal('fetch', vi.fn());
    window.Telegram = { WebApp: { initData: 'signed-init-data' } };
  });

  it('shows browser sign-in when Telegram initData is absent', async () => {
    window.Telegram = undefined;
    render(<App />);
    expect(await screen.findByRole('heading', { name: /sign in to continue/i })).toBeInTheDocument();
    expect(fetch).not.toHaveBeenCalled();
  });

  it('loads the real home hub and keeps the access token out of localStorage', async () => {
    const requests = setupApp();
    render(<App />);
    expect(await screen.findByRole('heading', { name: /an adventure awaits/i })).toBeInTheDocument();
    expect(screen.queryByRole('navigation', { name: 'Main navigation' })).not.toBeInTheDocument();
    expect(screen.getByText(/Story turns use the free offline narrator/i)).toBeInTheDocument();
    expect(requests.map(item => item.url)).toContain('/api/reference');
    expect(localStorage.getItem('api_token')).toBeNull();
    expect(localStorage.getItem('active_character_id')).toBeNull();
  });

  it('keeps a Chapter One fresh hero on Overview with the begins-here greeting when the journal is empty', async () => {
    localStorage.setItem('active_character_id', mockCharacter.id);
    const requests = setupApp([mockCharacter]);
    render(<App />);
    expect(await screen.findByRole('heading', { name: /your adventure begins, rada/i })).toBeInTheDocument();
    expect(screen.getByTestId('overview-fantasy-screen')).toBeInTheDocument();
    await waitFor(() => expect(requests.some(item => item.url === `/api/characters/${mockCharacter.id}/events`)).toBe(true));
    expect(screen.getByText(/ranger/i)).toBeInTheDocument();
  });

  it('shows the returning-player greeting once the bell quest has started', async () => {
    localStorage.setItem('active_character_id', mockCharacter.id);
    setupApp([{ ...mockCharacter, quest_flags: { bell_quest_accepted: true } }]);
    render(<App />);
    expect(await screen.findByRole('heading', { name: /welcome back, rada/i })).toBeInTheDocument();
  });

  it('refreshes combat conditions from the server when entering adventure play', async () => {
    localStorage.setItem('active_character_id', mockCharacter.id);
    const paralyzed: Character = {
      ...mockCharacter,
      in_combat: true,
      combatant: { name: 'Cellar ghoul', hp: 12, max_hp: 22, armor_class: 12 },
      conditions: [{ condition_id: 'paralyzed' }],
    };
    const requests = setupApp([paralyzed]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    const resumeFight = screen.getByRole('button', { name: /continue adventure|return to the fight/i });
    expect(resumeFight).toHaveAttribute('data-action', 'return-to-fight');
    fireEvent.click(resumeFight);
    await waitFor(() => {
      expect(requests.some(
        item => item.url === `/api/characters/${mockCharacter.id}` && item.method === 'GET',
      )).toBe(true);
    });
    expect((await screen.findAllByText(/paralyz/i)).length).toBeGreaterThan(0);
  });

  it('does not let a delayed pre-turn character snapshot erase a newly pending level-up choice', async () => {
    localStorage.setItem('active_character_id', mockCharacter.id);
    let releaseFirstRead!: () => void;
    const firstCharacterReadGate = new Promise<void>(resolve => { releaseFirstRead = resolve; });
    const requests = setupApp([mockCharacter], {}, {
      firstCharacterReadGate,
      streamCharacterUpdate: {
        level: 4,
        pending_ability_score_improvement: true,
        abilities: { ...mockCharacter.abilities, strength: 16 },
      },
    });
    const { unmount } = render(<App />);

    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));
    await waitFor(() => expect(requests.filter(item => (
      item.url === `/api/characters/${mockCharacter.id}` && item.method === 'GET'
    ))).toHaveLength(1));

    fireEvent.change(await screen.findByRole('textbox', { name: 'Your action' }), {
      target: { value: 'study the sealed inscription' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Send action' }));

    const growthDialog = await screen.findByRole('dialog');
    expect(within(growthDialog).getByRole('heading', { name: 'Level 4' })).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole('textbox', { name: 'Your action' })).toBeEnabled());
    expect(within(growthDialog).getByRole('button', { name: /strength, score 16/i })).toBeEnabled();
    expect(requests.filter(item => (
      item.url === `/api/characters/${mockCharacter.id}` && item.method === 'GET'
    ))).toHaveLength(2);

    await act(async () => {
      releaseFirstRead();
      await new Promise(resolve => setTimeout(resolve, 0));
    });

    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Level 4' })).toBeInTheDocument();
    expect(requests.filter(item => item.url.endsWith('/actions/stream'))).toHaveLength(1);
    unmount();
  });

  it('shows the active enemy and only relevant combat choices during a fight', async () => {
    const combatant = { name: 'Goblin scout', hp: 4, max_hp: 7, armor_class: 13 };
    setupApp([{ ...mockCharacter, in_combat: true, combatant }]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    const resumeFight = screen.getByRole('button', { name: /continue adventure|return to the fight/i });
    expect(resumeFight).toHaveAttribute('data-action', 'return-to-fight');
    fireEvent.click(resumeFight);

    expect(await screen.findByRole('heading', { name: 'Goblin scout' })).toBeInTheDocument();
    expect(screen.getByText(/HP.*4\/7/)).toBeInTheDocument();
    const combatActions = screen.getByRole('group', { name: 'Combat actions' });
    expect(within(combatActions).getByRole('button', { name: /^Attack\b/ })).toBeInTheDocument();
    expect(within(combatActions).getByRole('button', { name: /^Flee\b/i })).toBeInTheDocument();
    expect(screen.queryByLabelText('Suggested actions')).not.toBeInTheDocument();
  });

  it('shows known spells, slot counts, and blocks an unmodeled spell before submit', async () => {
    const wizard: Character = {
      ...mockCharacter,
      character_class: 'wizard',
      in_combat: true,
      combatant: { name: 'Goblin scout', hp: 7, max_hp: 7, armor_class: 13 },
      spell_slots: { '1': 2 },
      max_spell_slots: { '1': 2 },
      known_spells: ['Fire Bolt', 'Magic Missile', 'Shield'],
      spellcasting_ability: 'int',
    };
    const requests = setupApp([wizard]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    const resumeFight = screen.getByRole('button', { name: /continue adventure|return to the fight/i });
    expect(resumeFight).toHaveAttribute('data-action', 'return-to-fight');
    fireEvent.click(resumeFight);

    expect(await screen.getByText('L1: 2/2')).toBeInTheDocument();
    const combatActions = screen.getByRole('group', { name: 'Combat actions' });
    fireEvent.click(within(combatActions).getByRole('button', { name: /^Cast spell\b/i }));
    expect(screen.getByRole('button', { name: 'Fire Bolt' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Magic Missile' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Cure Wounds' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Shield' })).not.toBeInTheDocument();
    expect(requests.some(item => item.url.endsWith('/actions'))).toBe(false);
  });

  it('suggests recovery and responds to the latest discovery outside combat', async () => {
    const injured = { ...mockCharacter, hp: 5 };
    const discovery = {
      id: 1,
      action: 'search',
      result: 'You find fresh tracks leading deeper into the cellar.',
      created_at: new Date().toISOString(),
    };
    setupApp([injured], { [injured.id]: [discovery] });
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));

    fireEvent.click(await screen.findByRole('button', { name: 'Study the fresh tracks' }));
    expect(screen.queryByRole('button', { name: /^Attack\b/ })).not.toBeInTheDocument();
  });

  it('keeps the first-session greeting until a committed journal turn', async () => {
    const requests = setupApp();
    render(<App />);
    fireEvent.click(await screen.findByRole('button', { name: /create your character/i }));
    fireEvent.click(screen.getByRole('button', { name: /quick generate/i }));
    fireEvent.change(screen.getByLabelText('Character name'), { target: { value: 'Rada' } });
    fireEvent.click(screen.getByRole('button', { name: /continue/i }));
    expect(await screen.findByRole('heading', { name: /meet your adventurer/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /enter the adventure/i }));
    expect(await screen.findByRole('heading', { name: /the whispering cellar/i })).toBeInTheDocument();
    fireEvent.click(within(screen.getByRole('navigation', { name: 'Main navigation' })).getByRole('button', { name: 'Overview' }));
    expect(await screen.findByRole('heading', { name: /your adventure begins, rada/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));
    const action = screen.getByLabelText('Your action');
    fireEvent.change(action, { target: { value: 'look around the cellar' } });
    fireEvent.click(screen.getByRole('button', { name: 'Send action' }));
    await screen.findByText('Steel rings.');
    await waitFor(() => expect(requests.some(item =>
      item.url.endsWith('/actions/stream') && item.body?.action === 'look around the cellar',
    )).toBe(true));
    fireEvent.click(within(screen.getByRole('navigation', { name: 'Main navigation' })).getByRole('button', { name: 'Overview' }));
    expect(await screen.findByRole('heading', { name: /welcome back, rada/i })).toBeInTheDocument();

    const createRequest = requests.find(item => item.url === '/api/characters' && item.method === 'POST');
    expect(createRequest?.body).toMatchObject({ name: 'Rada', difficulty: 'normal', abilities: expect.any(Object) });
    const klass = createRequest?.body?.character_class as string | undefined;
    if (klass === 'wizard' || klass === 'cleric') {
      const cantrips = createRequest?.body?.cantrips as string[] | undefined;
      const levelOne = createRequest?.body?.level_one_spells as string[] | undefined;
      expect(cantrips).toHaveLength(3);
      expect(levelOne?.length).toBeGreaterThanOrEqual(3);
      const allowed = referenceData.character_creation.spell_options![klass].cantrips;
      for (const spell of cantrips ?? []) {
        expect(allowed).toContain(spell);
      }
    }
  });

  it('creates a ready-made hero from the quick start cards', async () => {
    const requests = setupApp();
    render(<App />);
    fireEvent.click(await screen.findByRole('button', { name: /grath.*tank.*barbarian/i }));
    expect(await screen.findByRole('heading', { name: /the whispering cellar/i })).toBeInTheDocument();
    expect(requests.some(item => item.url === '/api/characters/presets/tank' && item.method === 'POST')).toBe(true);
  });

  it('shows the character sheet and navigates to the spell library', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    ensureBottomNav();
    fireEvent.click(screen.getByRole('button', { name: /^(Character|Postava)$/ }));
    expect(await screen.findByRole('heading', { name: /^Rada$/i })).toBeInTheDocument();
    expect(screen.getByText(/ability scores/i)).toBeInTheDocument();
    expect(screen.getByText('Longbow')).toBeInTheDocument();
    expect(screen.queryByText('LEGACY CHARACTER MANA')).not.toBeInTheDocument();
    expect(screen.queryByText('Mana (historical)')).not.toBeInTheDocument();
    openMoreSubscreen('Settings');
    fireEvent.click(screen.getByRole('button', { name: /rules and spell reference/i }));
    expect(await screen.findByRole('heading', { name: /adventurer's tools/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('tab', { name: /SRD reference/i }));
    fireEvent.click(screen.getByRole('button', { name: /Full SRD reference/i }));
    expect(screen.getByText('Cure Wounds')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('textbox', { name: /search spell library/i }), { target: { value: 'light' } });
    expect(screen.getByText('Light')).toBeInTheDocument();
    expect(screen.queryByText('Cure Wounds')).not.toBeInTheDocument();
  });

  it('limits the default spell reference to the character level', async () => {
    const wizard = { ...mockCharacter, character_class: 'wizard', level: 1 };
    setupApp([wizard]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');
    fireEvent.click(screen.getByRole('button', { name: /rules and spell reference/i }));
    fireEvent.click(await screen.findByRole('tab', { name: /SRD reference/i }));
    expect(screen.getByText('Cure Wounds')).toBeInTheDocument();
    expect(screen.queryByText('Fireball')).not.toBeInTheDocument();
    expect(screen.getByText(/through level/i)).toBeInTheDocument();
  });

  it('runs the encounter calculator against the game API', async () => {
    const requests = setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');
    fireEvent.click(screen.getByRole('button', { name: /rules and spell reference/i }));
    fireEvent.click(await screen.findByRole('tab', { name: /combat balance/i }));
    fireEvent.click(screen.getByRole('button', { name: /rate this encounter/i }));
    expect(await screen.findByText('Medium')).toBeInTheDocument();
    expect(requests.some(item => item.url === '/api/tools/combat-calculator' && item.method === 'POST')).toBe(true);
  });

  it('offers travel to a connected location from the game screen', async () => {
    const requests = setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));

    const travelButtons = screen.getAllByRole('button', { name: 'Travel' });
    fireEvent.click(travelButtons[travelButtons.length - 1]);
    fireEvent.click(await screen.findByRole('button', { name: /The Sunken Corridor · Available route/i }));
    // Adjacent legal hops travel on one map tap — no separate confirm sheet.
    await waitFor(() => {
      expect(requests.some(item =>
        item.url.endsWith('/actions/stream') && item.body?.action === 'travel to The Sunken Corridor',
      )).toBe(true);
    });
    await waitFor(() => expect(screen.getByLabelText('Your action')).toBeEnabled());
  });

  it('offers the shrine quest at the correct location', async () => {
    const requests = setupApp([{
      ...mockCharacter,
      location: 'The Shrine of the Forgotten',
      quest_flags: {},
    }]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));

    const input = screen.getByLabelText('Your action');
    fireEvent.change(input, { target: { value: 'talk to Caldus about the shrine bell' } });
    fireEvent.click(screen.getByRole('button', { name: 'Send action' }));

    await waitFor(() => {
      expect(requests.some(item =>
        item.url.endsWith('/actions/stream') && item.body?.action === 'talk to Caldus about the shrine bell',
      )).toBe(true);
    });
    await waitFor(() => expect(screen.getByLabelText('Your action')).toBeEnabled());
  });

  it('saves campaign settings and shows persistent journal events', async () => {
    const requests = setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    ensureBottomNav();
    openMoreSubscreen('Settings');
    expect(await screen.findByRole('heading', { name: /campaign mood and tone/i })).toBeInTheDocument();
    expect(screen.getByText('Enemies are tougher, hit harder, and reward more XP.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /dangerous.*reward more XP/i }));
    await waitFor(() => expect(requests.some(item => item.url === `/api/characters/${mockCharacter.id}/settings` && item.body?.difficulty === 'hard')).toBe(true));
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    fireEvent.change(screen.getByRole('textbox', { name: 'Your action' }), { target: { value: 'attack goblin' } });
    fireEvent.click(screen.getByRole('button', { name: 'Send action' }));
    await waitFor(() => expect(requests.some(item => item.url.endsWith('/actions/stream'))).toBe(true));
    const journal = screen.getByRole('log', { name: 'Adventure journal' });
    await waitFor(() => expect(journal.querySelector('.journal-narration')).toHaveTextContent('Steel rings.'));
    expect(await screen.findByText(/Attack roll: hit\./)).toBeInTheDocument();
    expect(within(journal).getByText('attack goblin')).toBeInTheDocument();
    expect(journal.querySelectorAll('.journal-beat')).toHaveLength(1);
    expect(screen.queryByText(/built-in offline storyteller is narrating/i)).not.toBeInTheDocument();
    expect(requests.some(item => item.url.endsWith('/actions/stream') && item.method === 'POST')).toBe(true);
    await waitFor(() => expect(screen.getByLabelText('Your action')).toBeEnabled());
  });

  it('explains campaign style choices in English and Czech without raw setting keys', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');

    const english = await screen.findByRole('region', { name: 'Campaign mood and tone' });
    for (const detail of [
      'Enemies have less health, lower defense, and weaker attacks.',
      'Standard enemy strength.',
      'Enemies are tougher, hit harder, and reward more XP.',
      'Hopeful adventures; danger feels survivable.',
      'Balance wonder and danger with believable stakes.',
      'Leans into dread and moral compromise.',
      'An unforgiving world of decay, fear, and hard choices.',
      'No jokes; scenes stay straight.',
      'Rare dry asides; no slapstick.',
      'Light banter and wry observations.',
      'Comedic timing and absurd situations.',
    ]) {
      expect(within(english).getByText(detail)).toBeInTheDocument();
    }
    for (const key of ['easy', 'normal', 'hard', 'light', 'balanced', 'dark', 'grimdark', 'serious', 'rare', 'frequent', 'comedy']) {
      expect(within(english).queryByText(key, { exact: true })).not.toBeInTheDocument();
    }

    fireEvent.change(screen.getByRole('combobox', { name: 'Language' }), { target: { value: 'cs' } });
    const czech = await screen.findByRole('region', { name: 'Nálada a tón kampaně' });
    for (const detail of [
      'Nepřátelé mají méně životů, nižší obranu a slabší útoky.',
      'Základní síla nepřátel.',
      'Nepřátelé jsou odolnější, víc zraňují a přinesou více ZK.',
      'Dobrodružný, nadějeplný tón; nebezpečí lze překonat.',
      'Vyvažuje úžas a nebezpečí; sázky působí uvěřitelně.',
      'Zdůrazňuje děs a morální kompromisy.',
      'Krutý svět plný zmaru, strachu a těžkých rozhodnutí.',
      'Bez vtipů; scény se berou vážně.',
      'Vzácné suché poznámky, bez grotesky.',
      'Lehké žertování a ironické poznámky.',
      'Komediální načasování i absurdní situace.',
    ]) {
      expect(within(czech).getByText(detail)).toBeInTheDocument();
    }
    expect(within(czech).getByText('STYL DOBRODRUŽSTVÍ')).toBeInTheDocument();
  });

  it('does not PATCH narration language when UI locale already matches the character', async () => {
    localStorage.setItem('app_locale', 'cs');
    const csHero = { ...mockCharacter, id: 'cs-hero', name: 'Mila', narration_language: 'cs' };
    const requests = setupApp([csHero]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:Tvoje dobrodružství začíná|Vítej zpět), mila/i });
    fireEvent.click(screen.getByRole('button', { name: /Pokračovat/i }));
    await screen.findByRole('heading', { name: /šeptající sklep/i });
    expect(requests.filter(item => item.url.endsWith('/settings') && item.body?.language)).toHaveLength(0);
  });

  it('syncs narration language to UI locale when the saved character differs', async () => {
    localStorage.setItem('app_locale', 'cs');
    const enHero = { ...mockCharacter, id: 'en-hero', name: 'Olek', narration_language: 'en' };
    const requests = setupApp([enHero]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:Tvoje dobrodružství začíná|Vítej zpět), olek/i });
    fireEvent.click(screen.getByRole('button', { name: /Pokračovat/i }));
    await screen.findByRole('heading', { name: /šeptající sklep/i });
    await waitFor(() => {
      expect(requests.some(
        item => item.url.endsWith('/settings') && item.body?.language === 'cs',
      )).toBe(true);
    });
  });

  it('waits for the saved narration language before sending the first action', async () => {
    localStorage.setItem('app_locale', 'cs');
    const enHero = { ...mockCharacter, id: 'en-hero', name: 'Olek', narration_language: 'en' };
    let releaseSettingsPatch!: () => void;
    const settingsPatchGate = new Promise<void>(resolve => { releaseSettingsPatch = resolve; });
    const requests = setupApp([enHero], {}, { settingsPatchGate });
    render(<App />);

    await waitFor(() => expect(requests.some(
      item => item.url.endsWith('/settings') && item.body?.language === 'cs',
    )).toBe(true));
    fireEvent.click(await screen.findByRole('button', { name: /pokračovat/i }));
    await screen.findByRole('heading', { name: /šeptající sklep/i });
    fireEvent.change(screen.getByLabelText(/tvoje akce/i), { target: { value: 'promluvím s Kladusem' } });
    fireEvent.click(screen.getByRole('button', { name: /odeslat akci/i }));

    expect(requests.some(item => item.url.endsWith('/actions/stream'))).toBe(false);
    releaseSettingsPatch();
    await waitFor(() => expect(requests.some(item => item.url.endsWith('/actions/stream'))).toBe(true));
    const languagePatchIndex = requests.findIndex(item => item.url.endsWith('/settings') && item.body?.language === 'cs');
    const actionIndex = requests.findIndex(item => item.url.endsWith('/actions/stream'));
    expect(languagePatchIndex).toBeGreaterThanOrEqual(0);
    expect(actionIndex).toBeGreaterThan(languagePatchIndex);
  });

  it('does not send an action when saving the narration language fails', async () => {
    localStorage.setItem('app_locale', 'cs');
    const enHero = { ...mockCharacter, id: 'en-hero', name: 'Olek', narration_language: 'en' };
    const requests = setupApp([enHero], {}, { settingsPatchStatus: 503 });
    render(<App />);
    fireEvent.click(await screen.findByRole('button', { name: /pokračovat/i }));
    await screen.findByRole('heading', { name: /šeptající sklep/i });
    fireEvent.change(screen.getByLabelText(/tvoje akce/i), { target: { value: 'promluvím s Kladusem' } });
    fireEvent.click(screen.getByRole('button', { name: /odeslat akci/i }));

    expect(await screen.findByText('Jazyk se nepodařilo uložit. Zkus to znovu.')).toBeInTheDocument();
    expect(requests.some(item => item.url.endsWith('/actions/stream'))).toBe(false);
  });

  it('does not render Normal or Pro narrator tier options in Settings', async () => {
    const requests = setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');
    expect(await screen.findByRole('heading', { name: 'Settings' })).toBeInTheDocument();
    const tierButtons = screen.getAllByRole('button').filter(
      button => button.className.includes('tier-card'),
    );
    expect(tierButtons).toHaveLength(1);
    expect(tierButtons[0]).toHaveTextContent(/lite/i);
    expect(tierButtons[0]).not.toHaveTextContent(/normal/i);
    expect(requests.filter(item => item.url === '/api/economy')).toHaveLength(1);
  });

  it('keeps play on 402, shows Lite switch modal without payment wording', async () => {
    localStorage.setItem('app_locale', 'cs');
    localStorage.setItem('active_character_id', mockCharacter.id);
    const requests = setupApp([mockCharacter], {}, { streamStatus: 402 });
    render(<App />);
    await screen.findByRole('heading', { name: /(?:Tvoje dobrodružství začíná|Vítej zpět), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /Pokračovat/i }));
    await screen.findByRole('heading', { name: /Šeptající sklep/i });

    fireEvent.change(screen.getByLabelText(/tvoje akce/i), { target: { value: 'prozkoumat chodbu' } });
    fireEvent.click(screen.getByRole('button', { name: /odeslat akci/i }));

    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText('Došla energie pro tento režim vypravěče.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Přepnout na Lite' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Šeptající sklep/i })).toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: /Nastavení/i })).not.toBeInTheDocument();
    expect(screen.queryByText(/dobij/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/payment/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/top up/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Na tento tah nemáš dost kreditů vypravěče/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Not enough narrator credits for this turn/i)).not.toBeInTheDocument();
    expect(document.querySelector('.error-panel')).toBeNull();
    expect(
      screen.queryByRole('alert', { name: /thread of the weave|nitka/i }),
    ).not.toBeInTheDocument();
    expect(requests.some(item => item.url.endsWith('/actions/stream'))).toBe(true);

    await waitFor(() => expect(screen.getByLabelText(/tvoje akce/i)).toBeEnabled());
    fireEvent.click(screen.getByRole('button', { name: 'Přepnout na Lite' }));
    await waitFor(() => expect(requests.some(item => item.url === '/api/economy/tier' && item.body?.tier === 'lite')).toBe(true));
  });

  it('changes narrator tier but makes no false promise of payments', async () => {
    const requests = setupApp([mockCharacter]);
    const { container } = render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    expect(container.querySelector('.header-balance')).toBeNull();
    openMoreSubscreen('Settings');
    expect(await screen.findByRole('heading', { name: 'Settings' })).toBeInTheDocument();
    expect(container.querySelector('.balance-card')).toBeNull();
    expect(screen.getByText('Free offline storyteller (Lite)')).toBeInTheDocument();
    expect(screen.getByText('Paid narration and purchases are disabled in this beta. Narrator credits are unused; spell slots only power spellcasting.')).toBeInTheDocument();
    expect(screen.queryByText('Top-ups are not available yet')).not.toBeInTheDocument();
    expect(screen.queryByText('HOW IT WORKS')).not.toBeInTheDocument();
    expect(screen.getByText('No cost')).toBeInTheDocument();
    expect(screen.queryByText('/ changed turn')).not.toBeInTheDocument();
    expect(screen.queryByText(/spell effects are not implemented yet/i)).not.toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox', { name: 'Language' }), { target: { value: 'cs' } });
    expect(screen.getByText('Bezplatný offline vypravěč (Lite)')).toBeInTheDocument();
    expect(screen.getByText('Placené vyprávění a nákupy jsou v této betě vypnuté. Kredity vypravěče se nepoužívají; kouzelné sloty slouží jen k sesílání kouzel.')).toBeInTheDocument();
    expect(screen.queryByText('KREDITY ZA PLACENÉ VYPRÁVĚNÍ')).not.toBeInTheDocument();
    expect(screen.queryByText('Dobití zatím není dostupné')).not.toBeInTheDocument();
    expect(screen.getByText('Zdarma')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox', { name: 'Jazyk' }), { target: { value: 'en' } });
    expect(screen.queryByText(/SRD 5\.1 · Creative Commons/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByText('Show attribution and license'));
    expect(screen.getByRole('link', { name: /official srd page/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /lite built-in offline storyteller/i })).toBeDisabled();
    expect(screen.queryByText(/top-ups are not available yet/i, { selector: 'p' })).not.toBeInTheDocument();
  });

  it('shows revive flow for a fallen hero instead of the narrator error panel', async () => {
    const fallen = { ...mockCharacter, hp: 0, in_combat: false, combatant: null, gold: 10 };
    const requests = setupApp([fallen]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue to revive/i }));
    expect(await screen.findByRole('heading', { name: 'You have fallen' })).toBeInTheDocument();
    expect(screen.queryByText(/thread of the weave/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Revive hero' }));
    await waitFor(() => expect(requests.some(item => item.url.endsWith('/revive'))).toBe(true));
    await waitFor(() => expect(screen.getByRole('heading', { name: 'The Whispering Cellar' })).toBeInTheDocument());
  });

  const pitReadyFlags = {
    bell_quest_accepted: true,
    bell_acquired: true,
    bell_found: true,
    bell_quest_complete: true,
    vault_hint_given: true,
    vault_unlocked: true,
    vault_first_descent_story_awarded: true,
  };

  it('shows first-turn guidance on Adventure for a new hero in the Whispering Cellar', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    expect(
      await screen.findByTestId('play-first-turn-hint'),
    ).toHaveTextContent(/shrine|chip/i);
  });

  it('opens the Map screen from play world shortcuts on Adventure', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    fireEvent.click(await screen.findByRole('button', { name: /^Map$/i }));
    expect(await screen.findByRole('heading', { name: /^Map$/i })).toBeInTheDocument();
  });

  it('opens the Quests screen from View current quest on Adventure', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    fireEvent.click(await screen.findByRole('button', { name: 'View current quest' }));
    expect(await screen.findByRole('heading', { name: 'Quests' })).toBeInTheDocument();
  });

  it('warns below level 3 when the Bell Warden quest is active', async () => {
    const preBoss = {
      ...mockCharacter,
      level: 2,
      quest_flags: { ...pitReadyFlags },
    };
    setupApp([preBoss]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    expect(await screen.findByText(/Bell Warden requires at least level 3/i)).toBeInTheDocument();
    expect(screen.getByText(/You are level 2/i)).toBeInTheDocument();
  });

  it('hides the Bell Warden level warning at level 3', async () => {
    const ready = {
      ...mockCharacter,
      level: 3,
      quest_flags: { ...pitReadyFlags },
    };
    setupApp([ready]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: 'Adventure' }));
    await screen.findByRole('button', { name: 'View current quest' });
    expect(screen.queryByText(/Bell Warden requires at least level 3/i)).not.toBeInTheDocument();
  });

  it('opens the draft privacy policy from Settings', async () => {
    setupApp([mockCharacter]);
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');
    fireEvent.click(screen.getByRole('button', { name: /open privacy policy/i }));
    expect(await screen.findByRole('heading', { name: /privacy policy \(draft\)/i })).toBeInTheDocument();
    expect(screen.getByText(/playtest draft/i)).toBeInTheDocument();
  });

  it('switches the interface to Czech and saves the preference', async () => {
    setupApp([mockCharacter]);
    const { container } = render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    openMoreSubscreen('Settings');
    fireEvent.change(screen.getByRole('combobox', { name: 'Language' }), { target: { value: 'cs' } });

    expect(await screen.findByRole('heading', { name: 'Nastavení' })).toBeInTheDocument();
    expect(screen.getByRole('navigation', { name: 'Hlavní navigace' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Přehled' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Hra' })).toBeInTheDocument();
    expect(localStorage.getItem('app_locale')).toBe('cs');
    expect(document.documentElement.lang).toBe('cs');
    fireEvent.click(screen.getByRole('button', { name: 'Hra' }));
    expect(await screen.findByRole('heading', { name: 'Šeptající sklep' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Přehled' }));
    fireEvent.click(screen.getByRole('button', { name: 'Více' }));
    fireEvent.click(await screen.findByRole('button', { name: /dalsiho dobrodruha|dalšího dobrodruha/i }));
    expect(document.getElementById('wizard-title')).toHaveTextContent(/begin|zacit|začít/i);
  });

  it('retries a failed turn with the same Idempotency-Key and mints a new key after success', async () => {
    localStorage.setItem('app_locale', 'cs');
    localStorage.setItem('active_character_id', mockCharacter.id);
    const requests = setupApp([mockCharacter], {}, { streamFailures: 1, streamStatus: 500 });
    render(<App />);
    await screen.findByRole('heading', { name: /(?:Tvoje dobrodružství začíná|Vítej zpět), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /Pokračovat/i }));
    await screen.findByRole('heading', { name: /Šeptající sklep/i });

    fireEvent.change(screen.getByLabelText(/tvoje akce/i), { target: { value: 'prozkoumat chodbu' } });
    fireEvent.click(screen.getByRole('button', { name: /odeslat akci/i }));
    await waitFor(() => {
      expect(requests.filter(item => item.url.endsWith('/actions/stream'))).toHaveLength(1);
    });

    const idemHeader = (item: (typeof requests)[number]) => item.headers['idempotency-key'];
    const firstKey = requests.find(item => item.url.endsWith('/actions/stream') && idemHeader(item));
    expect(firstKey).toBeTruthy();

    expect(screen.getAllByRole('button', { name: 'Zkusit znovu' }).length).toBeGreaterThanOrEqual(1);
    expect(screen.queryByText(/stejným klíčem|stejnym klicem|idempotenc/i)).not.toBeInTheDocument();
    expect(screen.getByText('Poslední akce se možná nedokončila. Zkus to znovu – nic se nezapočítá dvakrát.')).toBeInTheDocument();

    fireEvent.click(screen.getAllByRole('button', { name: 'Zkusit znovu' })[0]);
    await waitFor(() => {
      expect(requests.filter(item => item.url.endsWith('/actions/stream'))).toHaveLength(2);
    });
    await waitFor(() => expect(screen.getByLabelText(/tvoje akce/i)).toBeEnabled());
    const streamPosts = requests.filter(item => item.url.endsWith('/actions/stream'));
    expect(idemHeader(streamPosts[0])).toBe(idemHeader(streamPosts[1]));
    expect(streamPosts[0].body?.action).toBe('prozkoumat chodbu');
    expect(streamPosts[1].body?.action).toBe('prozkoumat chodbu');

    await waitFor(() => expect(
      screen.queryByText('Poslední akce se možná nedokončila. Zkus to znovu – nic se nezapočítá dvakrát.'),
    ).not.toBeInTheDocument());
  });

  it('recovers a committed turn when narration ends without a complete frame', async () => {
    const requests = setupApp([mockCharacter], {}, { truncateStream: true });
    render(<App />);
    await screen.findByRole('heading', { name: /(?:your adventure begins|welcome back), rada/i });
    fireEvent.click(screen.getByRole('button', { name: /continue adventure/i }));
    const input = screen.getByLabelText('Your action');
    fireEvent.change(input, { target: { value: 'inspect the room' } });
    const readsBefore = requests.filter(item => item.url === `/api/characters/${mockCharacter.id}` && item.method === 'GET').length;
    fireEvent.click(screen.getByRole('button', { name: 'Send action' }));
    await waitFor(() => expect(requests.filter(item => item.url.endsWith('/actions/stream'))).toHaveLength(1));
    await waitFor(() => expect(screen.getByLabelText('Your action')).toBeEnabled());
    expect(requests.filter(item => item.url === `/api/characters/${mockCharacter.id}` && item.method === 'GET').length).toBeGreaterThan(readsBefore);
    expect(requests.filter(item => item.url.endsWith('/actions/stream'))).toHaveLength(1);
    expect(sessionStorage.getItem('pending_action_v1')).toBeNull();
    const journal = screen.getByRole('log', { name: 'Adventure journal' });
    expect(within(journal).getByText('inspect the room')).toBeInTheDocument();
    expect(journal.querySelectorAll('.journal-beat')).toHaveLength(1);
  });

});
