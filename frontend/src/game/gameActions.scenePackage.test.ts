import { describe, expect, it } from 'vitest';
import {
  echoCharmPresentationPending,
  echoDeeperPulseNamingPending,
  echoPilgrimPierPending,
  waterwayFenceLinePending,
  waterwaySiltHeartReportPending,
  playActionChips,
  preferredBanditSocialAction,
  preferredCryptRelicStudyAction,
  resolveBanditCampChips,
  resolveCryptRelicChips,
  resolveQuestTravelAction,
} from './gameActions';
import type { Character, LocationReference, ScenePackage } from '../types';
// LocationReference used by quest-priority graph fixtures below.
import { characterStub } from '../test/characterStub';

const t = (s: string) => s;

function stub(overrides: Partial<Character> = {}): Character {
  return characterStub({
    ...overrides,
    id: overrides.id ?? '1',
    name: overrides.name ?? 'Hero',
    character_class: overrides.character_class ?? 'fighter',
  });
}

function pkgFor(location: string, suggestions: ScenePackage['ui_suggestions']): ScenePackage {
  return {
    schema_version: 1,
    content_version: 'chapter_one_slice_v1',
    scene_id: 'test',
    location_id: location,
    ui_suggestions: suggestions,
  };
}

describe('playActionChips scene package slice', () => {
  const vaultSuggestions = [
    {
      interaction_id: 'vault.free_prisoner',
      label_key: 'Free the prisoner',
      action: 'free the prisoner',
      priority: 90,
    },
    {
      interaction_id: 'explore.survey',
      label_key: 'Survey the area',
      action: 'search The Vault of Echoes',
      priority: 10,
    },
  ];

  it('prefers scene package suggestions over legacy explore-first chips at vault', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', vaultSuggestions),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips[0]?.key).toBe('vault.free_prisoner');
    expect(chips.some(c => c.action === 'free the prisoner')).toBe(true);
    expect(chips.some(c => c.key === 'explore')).toBe(false);
    expect(chips.some(c => c.action?.startsWith('search '))).toBe(true);
  });

  it('orders suggestions by priority descending', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', [
        vaultSuggestions[1]!,
        vaultSuggestions[0]!,
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const prisonerIdx = chips.findIndex(c => c.key === 'vault.free_prisoner');
    const surveyIdx = chips.findIndex(c => c.key === 'explore.survey');
    expect(prisonerIdx).toBeGreaterThanOrEqual(0);
    expect(surveyIdx).toBeGreaterThanOrEqual(0);
    expect(prisonerIdx).toBeLessThan(surveyIdx);
  });

  it('localizes river action chips when the general dictionary has no entry', () => {
    const character = stub({
      location: 'The Underground River',
      scene_package: pkgFor('The Underground River', [
        {
          interaction_id: 'river.secure_chain',
          label_key: 'Secure the ferry chain',
          action: 'secure the ferry chain',
          priority: 80,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Underground River',
          priority: 5,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false, 'cs');

    expect(chips.find(chip => chip.key === 'river.secure_chain')?.label).toBe('Zajistit přívozní řetěz');
  });

  it('deduplicates identical actions', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      scene_package: pkgFor('The Vault of Echoes', [
        vaultSuggestions[0]!,
        { ...vaultSuggestions[0]!, interaction_id: 'vault.free_prisoner_dup' },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const free = chips.filter(c => c.action === 'free the prisoner');
    expect(free.length).toBe(1);
  });

  it('falls back to legacy chips when scene package is missing', () => {
    const character = stub({
      location: 'The Forgotten Crypt',
      quest_flags: { crypt_sarcophagus_inspected: false },
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.action === 'inspect the cracked sarcophagus')).toBe(true);
  });

  it('keeps legacy behavior on unsupported locations', () => {
    const character = stub({
      location: 'The Whispering Cellar',
      scene_package: pkgFor('The Vault of Echoes', vaultSuggestions),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'explore')).toBe(true);
    expect(chips.some(c => c.key === 'vault.free_prisoner')).toBe(false);
  });

  const shrineCorridorGraph: LocationReference[] = [
    { name: 'The Shrine of the Forgotten', connections: ['The Goblin Market', 'The Sunken Corridor'] },
    { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'] },
  ];

  const vaultCryptGraph: LocationReference[] = [
    { name: 'The Forgotten Crypt', connections: ['The Vault of Echoes', 'The Underground River'] },
    {
      name: 'The Vault of Echoes',
      connections: ['The Sunken Corridor', "The Bell Warden's Pit", 'The Forgotten Crypt'],
    },
    {
      name: 'The Sunken Corridor',
      connections: ['The Shrine of the Forgotten', 'The Vault of Echoes', 'The Underground River'],
    },
  ];

  const cryptPkg = pkgFor('The Forgotten Crypt', [
    {
      interaction_id: 'crypt.inspect_sarcophagus',
      label_key: 'Inspect the sarcophagus',
      action: 'inspect the cracked sarcophagus',
      priority: 80,
    },
    {
      interaction_id: 'explore.survey',
      label_key: 'Survey the area',
      action: 'search The Forgotten Crypt',
      priority: 10,
    },
  ]);

  it('includes quest travel to Goblin Market while scene package is active at shrine', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 60,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineCorridorGraph, t, false, false);
    expect(chips.some(c => c.action === 'travel to The Goblin Market')).toBe(true);
    expect(chips.some(c => c.key === 'travel')).toBe(true);
  });

  it('does not duplicate Caldus talk when scene package already offers it', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.talk_caldus_bell',
          label_key: 'Talk to Caldus',
          action: 'talk to Caldus about the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineCorridorGraph, t, false, false);
    const caldus = chips.filter(c => c.action === 'talk to Caldus about the shrine bell');
    expect(caldus.length).toBe(1);
  });

  it('keeps crypt scene package chips without spurious NPC talk during bell quest', () => {
    const character = stub({
      location: 'The Forgotten Crypt',
      quest_flags: { bell_quest_accepted: true },
      scene_package: cryptPkg,
    });
    const chips = playActionChips(character, [], vaultCryptGraph, t, false, false);
    expect(chips.some(c => c.key === 'crypt.inspect_sarcophagus')).toBe(true);
    expect(chips.some(c => c.action === 'inspect the cracked sarcophagus')).toBe(true);
    expect(chips.filter(c => /talk to Caldus|ask Nib/i.test(c.action ?? '')).length).toBe(0);
    expect(chips.some(c => c.key === 'travel')).toBe(true);
  });

  it('keeps refuse IOU market travel when prep shares the same hop action', () => {
    const character = stub({
      level: 2,
      location: 'The Bandit Camp',
      quest_flags: {
        vault_unlocked: true,
        mc_refused_bandit: true,
        mc_bandit_refuse_scrap_taken: true,
      },
      scene_package: pkgFor('The Bandit Camp', [
        {
          interaction_id: 'prep.seek_crypt_relic_via_route',
          label_key: 'Seek the crypt relic via Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 80,
        },
        {
          interaction_id: 'bandit.press_iou_at_market',
          label_key: 'Press Nib with the bloodstained IOU',
          action: 'travel to The Goblin Market',
          priority: 75,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Bandit Camp',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineCorridorGraph, t, false, false);
    expect(chips.some(c => c.key === 'bandit.press_iou_at_market')).toBe(true);
    expect(chips.some(c => c.key === 'prep.seek_crypt_relic_via_route')).toBe(true);
  });

  it('pins under-level prep via_route chips above the Play row cap at the shrine', () => {
    const character = stub({
      level: 1,
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        bell_quest_complete: true,
        vault_hint_given: true,
        vault_unlocked: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'prep.seek_crypt_relic_via_route',
          label_key: 'Seek the crypt relic via Vault of Echoes',
          action: 'travel to The Vault of Echoes',
          priority: 80,
        },
        {
          interaction_id: 'prep.seek_bandit_camp_via_route',
          label_key: 'Press the Bandit Camp via Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 80,
        },
        {
          interaction_id: 'shrine.descend_to_vault',
          label_key: 'Descend into the Vault of Echoes',
          action: 'travel to The Vault of Echoes',
          priority: 75,
        },
        {
          interaction_id: 'shrine.altar_take',
          label_key: 'Take the altar offering',
          action: 'take the altar offering',
          priority: 70,
        },
        {
          interaction_id: 'shrine.altar_respect',
          label_key: 'Respect the altar',
          action: 'respect the altar',
          priority: 69,
        },
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 68,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 67,
        },
        {
          interaction_id: 'travel.to_goblin_market',
          label_key: 'Travel to Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 50,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineCorridorGraph, t, false, false);
    expect(chips.some(c => c.key === 'prep.seek_crypt_relic_via_route')).toBe(true);
    expect(chips.some(c => c.key === 'prep.seek_bandit_camp_via_route')).toBe(true);
  });

  it('keeps vault scene package chips when quest objective is already at the vault', () => {
    const character = stub({
      location: 'The Vault of Echoes',
      quest_flags: {
        bell_quest_complete: true,
        vault_hint_given: true,
        vault_unlocked: true,
      },
      scene_package: pkgFor('The Vault of Echoes', [
        {
          interaction_id: 'vault.echo_shard_weakness',
          label_key: 'Use echo shard on the bells',
          action: 'use echo shard on the bells',
          priority: 80,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Vault of Echoes',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], vaultCryptGraph, t, false, false);
    expect(chips.some(c => c.action === 'use echo shard on the bells')).toBe(true);
    expect(chips.some(c => c.action === 'search The Vault of Echoes')).toBe(true);
    expect(chips.filter(c => c.action === 'travel to The Vault of Echoes').length).toBe(0);
    expect(chips.filter(c => /talk to Caldus/i.test(c.action ?? '')).length).toBe(0);
    expect(chips.some(c => c.key === 'travel')).toBe(true);
  });

  it('shows bandit ledger chip before generic Caldus talk and hides after briefing', () => {
    const ready = pkgFor('The Shrine of the Forgotten', [
      {
        interaction_id: 'shrine.talk_caldus_vault',
        label_key: 'Ask Caldus about the Vault',
        action: 'talk to Caldus about the vault of echoes',
        priority: 100,
      },
      {
        interaction_id: 'shrine.present_bandit_ledger',
        label_key: 'Show the bandit ledger to Caldus',
        action: 'talk to Caldus about the bandit ledger',
        priority: 72,
      },
      {
        interaction_id: 'shrine.speak_caldus',
        label_key: 'Speak with Caldus',
        action: 'talk to Caldus',
        priority: 68,
      },
      {
        interaction_id: 'explore.survey',
        label_key: 'Survey the area',
        action: 'search The Shrine of the Forgotten',
        priority: 10,
      },
    ]);
    const character = stub({
      location: 'The Shrine of the Forgotten',
      scene_package: ready,
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const ledgerIdx = chips.findIndex(c => c.key === 'shrine.present_bandit_ledger');
    const speakIdx = chips.findIndex(c => c.key === 'shrine.speak_caldus');
    expect(ledgerIdx).toBeGreaterThanOrEqual(0);
    expect(speakIdx).toBeGreaterThan(ledgerIdx);

    const afterBrief = stub({
      location: 'The Shrine of the Forgotten',
      scene_package: pkgFor('The Shrine of the Forgotten', [
        ready.ui_suggestions[0]!,
        ready.ui_suggestions[2]!,
        ready.ui_suggestions[3]!,
      ]),
    });
    const chipsAfter = playActionChips(afterBrief, [], [], t, false, false);
    expect(chipsAfter.some(c => c.key === 'shrine.present_bandit_ledger')).toBe(false);
  });

  it('shows Nib ledger bargain chips before generic talk and hides after resolution', () => {
    const marketPkg = pkgFor('The Goblin Market', [
      {
        interaction_id: 'market.confront_ledger',
        label_key: 'Confront Nib with the bandit ledger',
        action: 'confront Nib with the bandit ledger',
        priority: 95,
      },
      {
        interaction_id: 'market.ledger_demand_gold',
        label_key: 'Demand 5 gp compensation',
        action: 'demand 5 gp compensation from Nib for the ledger',
        priority: 90,
      },
      {
        interaction_id: 'market.ledger_potion_discount',
        label_key: 'Negotiate 5 gp potion discount',
        action: 'negotiate a 5 gp healing potion discount with Nib',
        priority: 85,
      },
      {
        interaction_id: 'market.speak_nib',
        label_key: 'Speak with Nib',
        action: 'talk to Nib',
        priority: 70,
      },
      {
        interaction_id: 'explore.survey',
        label_key: 'Survey the area',
        action: 'search The Goblin Market',
        priority: 10,
      },
    ]);
    const character = stub({
      location: 'The Goblin Market',
      scene_package: marketPkg,
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const confrontIdx = chips.findIndex(c => c.key === 'market.confront_ledger');
    const speakIdx = chips.findIndex(c => c.key === 'market.speak_nib');
    expect(chips.some(c => c.key === 'market.ledger_demand_gold')).toBe(true);
    expect(chips.some(c => c.key === 'market.ledger_potion_discount')).toBe(true);
    expect(confrontIdx).toBeGreaterThanOrEqual(0);
    expect(speakIdx).toBeGreaterThan(confrontIdx);
    const after = stub({
      location: 'The Goblin Market',
      scene_package: pkgFor('The Goblin Market', [
        marketPkg.ui_suggestions[3]!,
        marketPkg.ui_suggestions[4]!,
      ]),
    });
    const chipsAfter = playActionChips(after, [], [], t, false, false);
    expect(chipsAfter.some(c => c.key === 'market.confront_ledger')).toBe(false);
  });

  it('keeps bandit mercy fence-board search above Speak/Inspect clutter', () => {
    const marketPkg = pkgFor('The Goblin Market', [
      {
        interaction_id: 'market.search_runner_cache',
        label_key: "Search the loose fence board behind Nib's stall",
        action: "search the loose fence board behind Nib's stall",
        priority: 50,
      },
      {
        interaction_id: 'market.speak_nib',
        label_key: 'Speak with Nib',
        action: 'talk to Nib',
        priority: 45,
      },
      {
        interaction_id: 'market.inspect_stall',
        label_key: "Inspect Nib's stall",
        action: "inspect Nib's stall",
        priority: 40,
      },
      {
        interaction_id: 'travel.to_shrine_of_the_forgotten',
        label_key: 'Travel to Shrine of the Forgotten',
        action: 'travel to The Shrine of the Forgotten',
        priority: 35,
      },
      {
        interaction_id: 'explore.survey',
        label_key: 'Survey the area',
        action: 'search The Goblin Market',
        priority: 10,
      },
    ]);
    const character = stub({
      location: 'The Goblin Market',
      quest_flags: { mc_helped_bandit: true, mc_bandit_owed: true },
      scene_package: marketPkg,
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'market.search_runner_cache')).toBe(true);
    const searchIdx = chips.findIndex(c => c.key === 'market.search_runner_cache');
    const speakIdx = chips.findIndex(c => c.key === 'market.speak_nib');
    expect(searchIdx).toBeGreaterThanOrEqual(0);
    if (speakIdx >= 0) expect(searchIdx).toBeLessThan(speakIdx);
  });

  it('keeps altar pilgrim favor / coin wash above Speak clutter', () => {
    const favorPkg = pkgFor('The Goblin Market', [
      {
        interaction_id: 'market.claim_pilgrim_favor',
        label_key: 'Claim the shrine pilgrim favor from Nib',
        action: 'claim the shrine pilgrim favor',
        priority: 50,
      },
      {
        interaction_id: 'market.speak_nib',
        label_key: 'Speak with Nib',
        action: 'talk to Nib',
        priority: 45,
      },
    ]);
    const favorHero = stub({
      location: 'The Goblin Market',
      quest_flags: { mc_respected_altar: true },
      scene_package: favorPkg,
    });
    const favorChips = playActionChips(favorHero, [], [], t, false, false);
    const favorIdx = favorChips.findIndex(c => c.key === 'market.claim_pilgrim_favor');
    const speakFavor = favorChips.findIndex(c => c.key === 'market.speak_nib');
    expect(favorIdx).toBeGreaterThanOrEqual(0);
    if (speakFavor >= 0) expect(favorIdx).toBeLessThan(speakFavor);

    const washPkg = pkgFor('The Goblin Market', [
      {
        interaction_id: 'market.wash_pilgrim_coins',
        label_key: 'Pay Nib to wash the pilgrim-marked coins',
        action: 'pay Nib to wash the pilgrim coins',
        priority: 50,
      },
      {
        interaction_id: 'market.speak_nib',
        label_key: 'Speak with Nib',
        action: 'talk to Nib',
        priority: 45,
      },
    ]);
    const washHero = stub({
      location: 'The Goblin Market',
      quest_flags: { mc_took_altar_gold: true },
      scene_package: washPkg,
    });
    const washChips = playActionChips(washHero, [], [], t, false, false);
    const washIdx = washChips.findIndex(c => c.key === 'market.wash_pilgrim_coins');
    const speakWash = washChips.findIndex(c => c.key === 'market.speak_nib');
    expect(washIdx).toBeGreaterThanOrEqual(0);
    if (speakWash >= 0) expect(washIdx).toBeLessThan(speakWash);
  });

  it('prefers cellar panel inspect over survey when scene package is present', () => {
    const character = stub({
      location: 'The Whispering Cellar',
      scene_package: pkgFor('The Whispering Cellar', [
        {
          interaction_id: 'cellar.inspect_panel',
          label_key: 'Inspect the stone panel',
          action: 'inspect the stone panel',
          priority: 90,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Whispering Cellar',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips[0]?.key).toBe('cellar.inspect_panel');
    expect(chips.some(c => c.key === 'explore')).toBe(false);
  });

  it('still exposes travel after scene package suggestions', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.talk_caldus_bell',
          label_key: 'Talk to Caldus',
          action: 'talk to Caldus about the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'travel')).toBe(true);
  });
});

const shrineGraph: LocationReference[] = [
  {
    name: 'The Shrine of the Forgotten',
    connections: ['The Sunken Corridor', 'The Goblin Market', 'The Vault of Echoes'],
  },
  { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'] },
  { name: 'The Sunken Corridor', connections: ['The Whispering Cellar', 'The Shrine of the Forgotten'] },
  { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
  { name: 'The Vault of Echoes', connections: ['The Shrine of the Forgotten'] },
];

const echoCharmCorridorGraph: LocationReference[] = [
  {
    name: 'The Sunken Corridor',
    connections: ['The Shrine of the Forgotten', 'The Underground River', 'The Vault of Echoes'],
  },
  { name: 'The Shrine of the Forgotten', connections: ['The Sunken Corridor'] },
  {
    name: 'The Underground River',
    connections: ['The Sunken Corridor', 'The Forgotten Crypt'],
  },
  {
    name: 'The Forgotten Crypt',
    connections: ['The Underground River', 'The Vault of Echoes'],
  },
];

describe('playActionChips quest priority contract', () => {
  it('post-Echo bind keeps shrine travel on Play before Mara names the silt-heart', () => {
    const character = stub({
      location: 'The Sunken Corridor',
      inventory: ['Echo warning charm', 'shortsword'],
      quest_flags: {
        echo_ward_complete: true,
        echo_ward_bound: true,
        green_hand_campaign_complete: true,
        chapter_one_complete: true,
        vault_unlocked: true,
      },
      scene_package: pkgFor('The Sunken Corridor', [
        {
          interaction_id: 'corridor.talk_mara',
          label_key: 'Talk to Mara',
          action: 'talk to Mara',
          priority: 92,
        },
        {
          interaction_id: 'corridor.ask_mara_deeper_pulse',
          label_key: 'Ask Mara about the deeper pulse',
          action: 'ask Mara about the deeper pulse',
          priority: 90,
        },
        {
          interaction_id: 'corridor.inspect_tracks',
          label_key: 'Study the wet footprints',
          action: 'inspect the wet footprints',
          priority: 72,
        },
        {
          interaction_id: 'travel.to_shrine_of_the_forgotten',
          label_key: 'Travel to Shrine of the Forgotten',
          action: 'travel to The Shrine of the Forgotten',
          priority: 48,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Sunken Corridor',
          priority: 10,
        },
      ]),
    });
    expect(echoCharmPresentationPending(character)).toBe(true);
    expect(resolveQuestTravelAction(character, echoCharmCorridorGraph, t)?.action).toBe(
      'travel to The Shrine of the Forgotten',
    );
    const chips = playActionChips(character, [], echoCharmCorridorGraph, t, false, false);
    const shrineTravelIdx = chips.findIndex(
      c =>
        c.key === 'travel.to_shrine_of_the_forgotten'
        || (c.key.startsWith('quest-travel-') && /shrine/i.test(c.key)),
    );
    const maraPulseIdx = chips.findIndex(c => c.key === 'corridor.ask_mara_deeper_pulse');
    expect(shrineTravelIdx).toBeGreaterThanOrEqual(0);
    if (maraPulseIdx >= 0) {
      expect(shrineTravelIdx).toBeLessThan(maraPulseIdx);
    }
  });

  it('promotes Sunken Corridor travel at the shrine during pilgrim pier chain', () => {
    const shrineGraph: LocationReference[] = [
      {
        name: 'The Shrine of the Forgotten',
        connections: ['The Goblin Market', 'The Sunken Corridor', 'The Vault of Echoes'],
      },
      {
        name: 'The Sunken Corridor',
        connections: ['The Shrine of the Forgotten', 'The Goblin Market'],
      },
    ];
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        echo_ward_bound: true,
        echo_charm_shrine_blessing: true,
        echo_pilgrim_hush_used: true,
        soft_ledger_pilgrim_door: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 85,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 80,
        },
        {
          interaction_id: 'travel.to_goblin_market',
          label_key: 'Travel to Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 75,
        },
        {
          interaction_id: 'travel.to_sunken_corridor',
          label_key: 'Travel to Sunken Corridor',
          action: 'travel to The Sunken Corridor',
          priority: 70,
        },
        {
          interaction_id: 'travel.to_vault_of_echoes',
          label_key: 'Travel to Vault of Echoes',
          action: 'travel to The Vault of Echoes',
          priority: 65,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 60,
        },
      ]),
    });
    expect(echoPilgrimPierPending(character)).toBe(true);
    expect(resolveQuestTravelAction(character, shrineGraph, t)?.action).toBe(
      'travel to The Sunken Corridor',
    );
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => c.key.startsWith('quest-travel-') && /sunken corridor/i.test(c.action ?? ''))).toBe(
      true,
    );
  });

  it('promotes quest-travel toward Sunken Corridor when ferry silt scout is pending at shrine', () => {
    const waterwayScoutGraph: LocationReference[] = [
      {
        name: 'The Shrine of the Forgotten',
        connections: ['The Goblin Market', 'The Sunken Corridor', 'The Vault of Echoes'],
      },
      {
        name: 'The Sunken Corridor',
        connections: [
          'The Shrine of the Forgotten',
          'The Whispering Cellar',
          'The Vault of Echoes',
          'The Underground River',
        ],
      },
      { name: 'The Underground River', connections: ['The Sunken Corridor', 'The Forgotten Crypt'] },
    ];
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        chapter_one_complete: true,
        caldus_warden_victory_reported: true,
        green_hand_quest_accepted: true,
        green_hand_quest_complete: true,
        green_hand_courier_met: true,
        green_hand_north_yard_known: true,
        green_hand_adventure_complete: true,
        broken_moon_wharf_complete: true,
        green_hand_camp_fallout_complete: true,
        river_brass_scavenge_complete: true,
        green_hand_coda_ready: true,
        green_hand_campaign_complete: true,
        echo_ward_quest_accepted: true,
        echo_ward_complete: true,
        silt_heart_echo_settled: true,
        waterway_river_ledger_closed: true,
        waterway_pilgrim_watch_complete: true,
        waterway_market_fence_line_heard: true,
        waterway_fence_chalk_secured: true,
        waterway_market_gossip_sealed: true,
        waterway_silt_breach_known: true,
      },
      scene_package: {
        ...pkgFor('The Shrine of the Forgotten', [
          {
            interaction_id: 'travel.to_sunken_corridor',
            label_key: 'Travel to Sunken Corridor',
            action: 'travel to The Sunken Corridor',
            priority: 70,
          },
          {
            interaction_id: 'travel.to_vault_of_echoes',
            label_key: 'Travel to Vault of Echoes',
            action: 'travel to The Vault of Echoes',
            priority: 65,
          },
        ]),
        quest_context: {
          objective_label: 'Scout the ferry silt breach',
          objective_hint:
            'Travel to the Underground River — listen or search under the ferry chain for the kobold tunnel the burned chalk exposed.',
          objective_location: 'The Underground River',
        },
      },
    });
    expect(resolveQuestTravelAction(character, waterwayScoutGraph, t)?.action).toBe(
      'travel to The Sunken Corridor',
    );
    const chips = playActionChips(character, [], waterwayScoutGraph, t, false, false);
    expect(
      chips.some(
        c =>
          c.key.startsWith('quest-travel-') && /sunken corridor/i.test(c.action ?? ''),
      ),
    ).toBe(true);
  });

  it('promotes quest-travel toward Goblin Market when fence-line gossip is pending', () => {
    const character = stub({
      location: 'The Sunken Corridor',
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        silt_heart_echo_settled: true,
        waterway_river_ledger_closed: true,
        waterway_pilgrim_watch_complete: true,
        chapter_one_complete: true,
      },
      scene_package: pkgFor('The Sunken Corridor', [
        {
          interaction_id: 'corridor.talk_mara',
          label_key: 'Talk to Mara',
          action: 'talk to Mara',
          priority: 92,
        },
        {
          interaction_id: 'travel.to_shrine_of_the_forgotten',
          label_key: 'Travel to Shrine of the Forgotten',
          action: 'travel to The Shrine of the Forgotten',
          priority: 70,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Sunken Corridor',
          priority: 10,
        },
      ]),
    });
    const shrineGraph: LocationReference[] = [
      { name: 'The Sunken Corridor', connections: ['The Shrine of the Forgotten'] },
      {
        name: 'The Shrine of the Forgotten',
        connections: ['The Sunken Corridor', 'The Goblin Market'],
      },
      { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'] },
    ];
    expect(waterwayFenceLinePending(character)).toBe(true);
    expect(resolveQuestTravelAction(character, shrineGraph, t)?.action).toBe(
      'travel to The Shrine of the Forgotten',
    );
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(
      chips.some(
        c =>
          (c.key.startsWith('quest-travel-') && /shrine of the forgotten/i.test(c.action ?? ''))
          || c.key === 'travel.to_shrine_of_the_forgotten',
      ),
    ).toBe(true);
  });

  it('promotes Tell Caldus the silt-heart stilled chip at the shrine on Lite', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      character_class: 'cleric',
      inventory: ['Echo warning charm'],
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        echo_ward_bound: true,
        silt_heart_echo_settled: true,
        silt_heart_echo_memory: true,
      },
      scene_package: {
        ...pkgFor('The Shrine of the Forgotten', [
          {
            interaction_id: 'shrine.talk_caldus_bell',
            label_key: 'Talk to Caldus about the shrine bell',
            action: 'talk to Caldus about the shrine bell',
            priority: 95,
          },
          {
            interaction_id: 'shrine.report_warden_victory',
            label_key: 'Tell Caldus the Warden fell',
            action: 'tell Caldus the Bell Warden fell',
            priority: 94,
          },
          {
            interaction_id: 'shrine.report_silt_heart_stilled',
            label_key: 'Tell Caldus the silt-heart stilled',
            action: 'talk to Caldus about the silt-heart stilled',
            priority: 93,
          },
          {
            interaction_id: 'shrine.inspect_bowl',
            label_key: 'Inspect the offering bowl',
            action: 'inspect the shrine offering bowl',
            priority: 50,
          },
          {
            interaction_id: 'shrine.present_echo_warning_charm',
            label_key: 'Present the Echo warning charm to Caldus',
            action: 'present the Echo warning charm to Caldus',
            priority: 92,
          },
          {
            interaction_id: 'travel.to_goblin_market',
            label_key: 'Travel to Goblin Market',
            action: 'travel to The Goblin Market',
            priority: 40,
          },
          {
            interaction_id: 'travel.to_sunken_corridor',
            label_key: 'Travel to Sunken Corridor',
            action: 'travel to The Sunken Corridor',
            priority: 39,
          },
          {
            interaction_id: 'explore.survey',
            label_key: 'Survey the area',
            action: 'search The Shrine of the Forgotten',
            priority: 10,
          },
        ]),
        quest_context: {
          objective_label: 'Tell Caldus the silt-heart stilled',
          objective_hint: 'Return to the Shrine of the Forgotten',
          objective_location: 'The Shrine of the Forgotten',
        },
      },
    });
    expect(waterwaySiltHeartReportPending(character)).toBe(true);
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'shrine.report_silt_heart_stilled')).toBe(true);
  });

  it('ranks Mara pilgrim pier ask at the corridor during the chain', () => {
    const character = stub({
      location: 'The Sunken Corridor',
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        soft_ledger_pilgrim_door: true,
      },
      scene_package: pkgFor('The Sunken Corridor', [
        {
          interaction_id: 'corridor.ask_mara_pilgrim_pier',
          label_key: 'Ask Mara about the pilgrim pier',
          action: 'ask Mara about the pilgrim pier',
          priority: 88,
        },
        {
          interaction_id: 'corridor.inspect_tracks',
          label_key: 'Study the wet footprints',
          action: 'inspect the wet footprints',
          priority: 72,
        },
        {
          interaction_id: 'travel.to_shrine_of_the_forgotten',
          label_key: 'Travel to Shrine of the Forgotten',
          action: 'travel to The Shrine of the Forgotten',
          priority: 48,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Sunken Corridor',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips[0]?.key).toBe('corridor.ask_mara_pilgrim_pier');
  });

  it('ranks Mara deeper pulse ask at the corridor after pier tip', () => {
    const character = stub({
      location: 'The Sunken Corridor',
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_complete: true,
        echo_ward_bound: true,
        mara_pilgrim_pier_tip: true,
        chapter_one_complete: true,
      },
      scene_package: pkgFor('The Sunken Corridor', [
        {
          interaction_id: 'corridor.talk_mara',
          label_key: 'Talk to Mara',
          action: 'talk to Mara',
          priority: 92,
        },
        {
          interaction_id: 'corridor.ask_mara_deeper_pulse',
          label_key: 'Ask Mara about the deeper pulse',
          action: 'ask Mara about the deeper pulse',
          priority: 88,
        },
        {
          interaction_id: 'corridor.inspect_tracks',
          label_key: 'Study the wet footprints',
          action: 'inspect the wet footprints',
          priority: 72,
        },
        {
          interaction_id: 'travel.to_underground_river',
          label_key: 'Travel to Underground River',
          action: 'travel to The Underground River',
          priority: 48,
        },
      ]),
    });
    expect(echoDeeperPulseNamingPending(character)).toBe(true);
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips[0]?.key).toBe('corridor.ask_mara_deeper_pulse');
  });

  it('Shrine before accepting keeps Talk to Caldus about the bell over travel exits', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {},
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.talk_caldus_bell',
          label_key: 'Talk to Caldus about the shrine bell',
          action: 'talk to Caldus about the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 70,
        },
        {
          interaction_id: 'shrine.travel_market',
          label_key: 'Travel to Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 55,
        },
        {
          interaction_id: 'shrine.travel_corridor',
          label_key: 'Travel to Sunken Corridor',
          action: 'travel to The Sunken Corridor',
          priority: 54,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips[0]?.action).toMatch(/talk to caldus about the shrine bell/i);
    expect(chips.some(c => /talk to caldus about the shrine bell/i.test(c.action ?? ''))).toBe(true);
    expect(chips.some(c => c.key === 'explore.survey')).toBe(true);
    expect(chips.findIndex(c => /talk to caldus about the shrine bell/i.test(c.action ?? ''))).toBeLessThan(
      chips.findIndex(c => c.key === 'explore.survey'),
    );
  });

  it('Shrine after accepting the quest keeps Travel to Goblin Market over Survey clutter', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 80,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 70,
        },
        {
          interaction_id: 'corridor.study_tracks',
          label_key: 'Study the wet tracks',
          action: 'inspect the wet tracks',
          priority: 60,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
        {
          interaction_id: 'shrine.look_bell_niche',
          label_key: 'Look at the empty niche',
          action: 'inspect the empty niche',
          priority: 50,
        },
        {
          interaction_id: 'shrine.travel_market',
          label_key: 'Travel to Goblin Market',
          action: 'travel to The Goblin Market',
          priority: 55,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => /Goblin Market/i.test(c.action ?? '') || /Goblin Market/i.test(c.label))).toBe(true);
    expect(chips.some(c => c.key === 'explore.survey')).toBe(true);
    const marketIdx = chips.findIndex(c => /Goblin Market/i.test(c.action ?? '') || /Goblin Market/i.test(c.label));
    expect(marketIdx).toBeLessThan(chips.findIndex(c => c.key === 'explore.survey'));
    // Quest-travel key must win over the ScenePackage travel exit duplicate.
    const market = chips.find(c => /Goblin Market/i.test(c.action ?? '') || /Goblin Market/i.test(c.label));
    expect(market?.key.startsWith('quest-travel-')).toBe(true);
  });

  it('preserves labeled altar Market-route chip instead of stomping with quest-travel', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        bell_quest_accepted: true,
        mc_respected_altar: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 70,
        },
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 60,
        },
        {
          interaction_id: 'shrine.collect_pilgrim_favor',
          label_key: "Collect pilgrim charity at Nib's stall",
          action: 'travel to The Goblin Market',
          priority: 55,
        },
        {
          interaction_id: 'travel.to_sunken_corridor',
          label_key: 'Travel to Sunken Corridor',
          action: 'travel to The Sunken Corridor',
          priority: 50,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    const favor = chips.find(c => c.key === 'shrine.collect_pilgrim_favor');
    expect(favor).toBeTruthy();
    expect(favor?.label).toMatch(/pilgrim charity|Nib/i);
    expect(favor?.action?.toLowerCase()).toBe('travel to the goblin market');
    expect(chips.some(c => c.key.startsWith('quest-travel-') && /goblin market/i.test(c.action ?? ''))).toBe(
      false,
    );
    expect(chips[0]?.key).toBe('shrine.collect_pilgrim_favor');
  });

  it('keeps the refuse IOU chip when quest travel and the ledger row fill the cap', () => {
    const character = stub({
      location: 'The Goblin Market',
      visited_locations: [
        'The Whispering Cellar',
        'The Sunken Corridor',
        'The Shrine of the Forgotten',
        'The Goblin Market',
        'The Bandit Camp',
      ],
      quest_flags: {
        bandit_shrine_evidence: true,
        mc_refused_bandit: true,
        mc_bandit_refuse_scrap_taken: true,
      },
      scene_package: pkgFor('The Goblin Market', [
        {
          interaction_id: 'market.confront_ledger',
          label_key: 'Confront Nib with the bandit ledger',
          action: 'confront Nib with the bandit ledger',
          priority: 55,
        },
        {
          interaction_id: 'market.ledger_demand_gold',
          label_key: 'Demand 5 gp compensation',
          action: 'demand 5 gp compensation from Nib for the ledger',
          priority: 50,
        },
        {
          interaction_id: 'market.ledger_potion_discount',
          label_key: 'Negotiate 5 gp potion discount',
          action: 'negotiate a 5 gp healing potion discount with Nib',
          priority: 45,
        },
        {
          interaction_id: 'market.press_refuse_iou',
          label_key: 'Press Nib with the bloodstained IOU',
          action: 'press Nib with the bloodstained IOU',
          priority: 40,
        },
        {
          interaction_id: 'market.speak_nib',
          label_key: 'Speak with Nib',
          action: 'talk to Nib',
          priority: 35,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => c.key === 'market.press_refuse_iou')).toBe(true);
    expect(chips.some(c => c.key.startsWith('quest-travel-'))).toBe(true);
    expect(chips.some(c => c.key === 'market.confront_ledger')).toBe(true);
    expect(chips.some(c => c.key === 'market.ledger_demand_gold')).toBe(true);
    expect(chips.some(c => c.key === 'market.ledger_potion_discount')).toBe(true);
    const iouIdx = chips.findIndex(c => c.key === 'market.press_refuse_iou');
    const speakIdx = chips.findIndex(c => c.key === 'market.speak_nib');
    expect(iouIdx).toBeGreaterThanOrEqual(0);
    if (speakIdx >= 0) expect(iouIdx).toBeLessThan(speakIdx);
  });

  it('Goblin Market keeps Ask Nib about the shrine bell', () => {
    const character = stub({
      location: 'The Goblin Market',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkgFor('The Goblin Market', [
        {
          interaction_id: 'market.ask_nib_bell',
          label_key: 'Ask Nib about the shrine bell',
          action: 'ask Nib about the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'market.browse_wares',
          label_key: "Browse Nib's wares",
          action: "browse Nib's wares",
          priority: 80,
        },
        {
          interaction_id: 'market.speak_nib',
          label_key: 'Speak with Nib',
          action: 'talk to Nib',
          priority: 70,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Goblin Market',
          priority: 10,
        },
        {
          interaction_id: 'market.inspect_stall',
          label_key: 'Inspect the stall',
          action: 'inspect the market stall',
          priority: 40,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => /ask nib about the shrine bell/i.test(c.action ?? ''))).toBe(true);
  });

  it('Shrine after acquiring the bell keeps Return the bell', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      inventory: ['shrine bell'],
      quest_flags: { bell_quest_accepted: true, bell_acquired: true },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.return_bell',
          label_key: 'Return the shrine bell',
          action: 'return the shrine bell',
          priority: 100,
        },
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 80,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 70,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
        {
          interaction_id: 'shrine.look_niche',
          label_key: 'Look at the niche',
          action: 'inspect the empty niche',
          priority: 40,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => /return the shrine bell/i.test(c.action ?? ''))).toBe(true);
  });

  it('Shrine after returning the bell keeps Vault route', () => {
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        bell_quest_accepted: true,
        bell_acquired: true,
        bell_quest_complete: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', [
        {
          interaction_id: 'shrine.talk_caldus_vault',
          label_key: 'Ask Caldus about the vault',
          action: 'ask Caldus about the Vault of Echoes',
          priority: 100,
        },
        {
          interaction_id: 'shrine.speak_caldus',
          label_key: 'Speak with Caldus',
          action: 'talk to Caldus',
          priority: 70,
        },
        {
          interaction_id: 'shrine.inspect_bowl',
          label_key: 'Inspect the offering bowl',
          action: 'inspect the offering bowl',
          priority: 60,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Shrine of the Forgotten',
          priority: 10,
        },
        {
          interaction_id: 'shrine.look_niche',
          label_key: 'Look at the niche',
          action: 'inspect the empty niche',
          priority: 40,
        },
      ]),
    });
    const chips = playActionChips(character, [], shrineGraph, t, false, false);
    expect(chips.some(c => /vault of echoes/i.test(c.action ?? ''))).toBe(true);
  });

  it('Cellar scene verbs outrank travel exits and survey in the contextual cap', () => {
    const character = stub({
      location: 'The Whispering Cellar',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkgFor('The Whispering Cellar', [
        {
          interaction_id: 'explore.survey',
          label_key: 'Look around',
          action: 'search The Whispering Cellar',
          priority: 70,
        },
        {
          interaction_id: 'cellar.travel_corridor',
          label_key: 'Travel to The Sunken Corridor',
          action: 'travel to The Sunken Corridor',
          priority: 80,
        },
        {
          interaction_id: 'cellar.inspect_panel',
          label_key: 'Inspect the sealed slab',
          action: 'inspect the sealed slab',
          priority: 60,
        },
        {
          interaction_id: 'cellar.listen',
          label_key: 'Listen for whispers',
          action: 'listen for whispers',
          priority: 55,
        },
        {
          interaction_id: 'cellar.force',
          label_key: 'Force the hatch',
          action: 'force the hatch',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const keys = chips.map(c => c.key);
    const inspectIdx = keys.indexOf('cellar.inspect_panel');
    const listenIdx = keys.indexOf('cellar.listen');
    const forceIdx = keys.indexOf('cellar.force');
    const travelIdx = keys.indexOf('cellar.travel_corridor');
    const surveyIdx = keys.indexOf('explore.survey');
    expect(inspectIdx).toBeGreaterThanOrEqual(0);
    expect(listenIdx).toBeGreaterThanOrEqual(0);
    expect(forceIdx).toBeGreaterThanOrEqual(0);
    // Scene verbs fill the contextual cap before travel/survey clutter.
    expect(inspectIdx).toBeLessThan(3);
    expect(listenIdx).toBeLessThan(3);
    expect(forceIdx).toBeLessThan(3);
    if (travelIdx >= 0) {
      expect(Math.min(inspectIdx, listenIdx, forceIdx)).toBeLessThan(travelIdx);
    }
    if (surveyIdx >= 0) {
      expect(Math.min(inspectIdx, listenIdx, forceIdx)).toBeLessThan(surveyIdx);
    }
  });

  it('exhausted location prefers Travel and next interaction over Survey', () => {
    const character = stub({
      location: 'The Whispering Cellar',
      quest_flags: { bell_quest_accepted: true },
      scene_package: pkgFor('The Whispering Cellar', [
        {
          interaction_id: 'explore.survey',
          label_key: 'Look around again',
          action: 'search The Whispering Cellar',
          priority: 1,
        },
        {
          interaction_id: 'cellar.inspect_panel',
          label_key: 'Inspect the stone panel',
          action: 'inspect the stone panel',
          priority: 40,
        },
      ]),
    });
    const cellarGraph: LocationReference[] = [
      { name: 'The Whispering Cellar', connections: ['The Sunken Corridor'] },
      { name: 'The Sunken Corridor', connections: ['The Whispering Cellar', 'The Shrine of the Forgotten'] },
      { name: 'The Shrine of the Forgotten', connections: ['The Sunken Corridor', 'The Goblin Market'] },
      { name: 'The Goblin Market', connections: ['The Shrine of the Forgotten'] },
    ];
    const chips = playActionChips(character, [], cellarGraph, t, false, false);
    expect(chips.some(c => c.key === 'travel' || /travel to/i.test(c.action ?? ''))).toBe(true);
    const surveyIdx = chips.findIndex(c => c.key === 'explore.survey');
    const panelIdx = chips.findIndex(c => c.key === 'cellar.inspect_panel');
    if (surveyIdx >= 0 && panelIdx >= 0) {
      expect(panelIdx).toBeLessThan(surveyIdx);
    }
  });

  it('keeps ScenePackage rest.short/rest.long outside the contextual cap when hurt', () => {
    const crowded: ScenePackage['ui_suggestions'] = [
      { interaction_id: 'rest.short', label_key: 'Take a short rest', action: 'take a short rest', priority: 5 },
      { interaction_id: 'rest.long', label_key: 'Take a long rest', action: 'rest', priority: 5 },
      { interaction_id: 'cellar.inspect_panel', label_key: 'Inspect the stone panel', action: 'inspect the stone panel', priority: 90 },
      { interaction_id: 'cellar.listen', label_key: 'Listen at the door', action: 'listen at the door', priority: 80 },
      { interaction_id: 'cellar.force', label_key: 'Force the hatch', action: 'force the hatch', priority: 70 },
      { interaction_id: 'explore.survey', label_key: 'Survey the area', action: 'search The Whispering Cellar', priority: 10 },
      { interaction_id: 'travel.corridor', label_key: 'Travel to The Sunken Corridor', action: 'travel to The Sunken Corridor', priority: 20 },
    ];
    const character = stub({
      location: 'The Whispering Cellar',
      hp: 1,
      max_hp: 28,
      scene_package: pkgFor('The Whispering Cellar', crowded),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'rest.short')).toBe(true);
    expect(chips.some(c => c.key === 'rest.long')).toBe(true);
    expect(chips.some(c => c.action === 'take a short rest')).toBe(true);
    expect(chips.some(c => c.action === 'rest')).toBe(true);
    expect(chips.some(c => c.key === 'explore.survey')).toBe(true);
  });

  it('hides ScenePackage rest chips when the hero is at 0 HP', () => {
    const crowded: ScenePackage['ui_suggestions'] = [
      { interaction_id: 'rest.short', label_key: 'Take a short rest', action: 'take a short rest', priority: 5 },
      { interaction_id: 'rest.long', label_key: 'Take a long rest', action: 'rest', priority: 5 },
      { interaction_id: 'explore.survey', label_key: 'Survey the area', action: 'search The Whispering Cellar', priority: 10 },
    ];
    const character = stub({
      location: 'The Whispering Cellar',
      hp: 0,
      max_hp: 28,
      scene_package: pkgFor('The Whispering Cellar', crowded),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'rest.short' || c.key === 'rest.long' || c.key.startsWith('rest.'))).toBe(false);
  });

  it('never injects legacy crypt relic chips when ScenePackage is active post-Echo', () => {
    const character = stub({
      location: 'The Forgotten Crypt',
      quest_flags: {
        echo_ward_complete: true,
        echo_ward_silenced: true,
        crypt_sarcophagus_inspected: true,
      },
      scene_package: pkgFor('The Forgotten Crypt', [
        {
          interaction_id: 'crypt.revisit_claw_marks_after_echo',
          label_key: 'Study the claw marks on the lid',
          action: 'inspect the claw marks on the sarcophagus lid',
          priority: 82,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the crypt',
          action: 'search The Forgotten Crypt',
          priority: 10,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => /echo relic|study the echo relic/i.test(c.label))).toBe(false);
    expect(chips.some(c => c.key === 'crypt.revisit_claw_marks_after_echo')).toBe(true);
    expect(resolveCryptRelicChips(character, t)).toEqual([]);
  });

  it('crypt relic study prefers History when Investigation is untrained', () => {
    const cleric = stub({
      character_class: 'cleric',
      location: 'The Forgotten Crypt',
      skill_proficiencies: ['History', 'Insight', 'Medicine', 'Religion'],
      quest_flags: { crypt_sarcophagus_inspected: true },
    });
    expect(preferredCryptRelicStudyAction(cleric)).toBe("recall the relic's history");
    expect(resolveCryptRelicChips(cleric, t)[0]?.action).toBe("recall the relic's history");

    const wizard = stub({
      character_class: 'wizard',
      location: 'The Forgotten Crypt',
      skill_proficiencies: ['Arcana', 'History', 'Insight', 'Investigation'],
      quest_flags: { crypt_sarcophagus_inspected: true },
    });
    expect(preferredCryptRelicStudyAction(wizard)).toBe('investigate the relic');
  });

  it('bandit talk chip prefers Intimidation when Deception is untrained', () => {
    const fighter = stub({
      character_class: 'fighter',
      location: 'The Bandit Camp',
      skill_proficiencies: ['Athletics', 'Acrobatics', 'Intimidation', 'Survival'],
    });
    expect(preferredBanditSocialAction(fighter)).toBe('intimidate the bandit captain');
    expect(resolveBanditCampChips(fighter, t).some(c => c.action === 'intimidate the bandit captain')).toBe(true);

    const rogue = stub({
      character_class: 'rogue',
      location: 'The Bandit Camp',
      skill_proficiencies: ['Deception', 'Stealth', 'Acrobatics', 'Perception'],
    });
    expect(preferredBanditSocialAction(rogue)).toBe('bluff the bandit captain');
  });

  it('surfaces Green Hand investigate/deal chips ahead of pay hush on Wharf', () => {
    const character = stub({
      location: 'The Broken Moon Wharf',
      quest_flags: { green_hand_adventure_complete: true },
      scene_package: pkgFor('The Broken Moon Wharf', [
        {
          interaction_id: 'wharf.buy_hush',
          label_key: 'Pay Sera crate hush gold',
          action: 'pay Sera crate hush gold',
          priority: 50,
        },
        {
          interaction_id: 'wharf.investigate',
          label_key: 'Investigate crate seals',
          action: 'investigate the crate seals',
          priority: 50,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Broken Moon Wharf',
          priority: 5,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'wharf.investigate')).toBe(true);
    expect(chips.some(c => c.key === 'wharf.buy_hush')).toBe(true);
    const invIdx = chips.findIndex(c => c.key === 'wharf.investigate');
    const payIdx = chips.findIndex(c => c.key === 'wharf.buy_hush');
    expect(invIdx).toBeLessThan(payIdx);
  });

  it('surfaces bandit fallout deal alongside pay heat outside the contextual cap', () => {
    const character = stub({
      location: 'The Bandit Camp',
      quest_flags: { green_hand_camp_fallout_known: true },
      scene_package: pkgFor('The Bandit Camp', [
        {
          interaction_id: 'bandit.fallout_pay',
          label_key: 'Pay camp heat gold',
          action: 'pay camp heat gold',
          priority: 50,
        },
        {
          interaction_id: 'bandit.fallout_deal',
          label_key: 'Cut a Green Hand brass deal',
          action: 'negotiate a deal about the Green Hand brass',
          priority: 50,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Bandit Camp',
          priority: 5,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'bandit.fallout_deal')).toBe(true);
    expect(chips.some(c => c.key === 'bandit.fallout_pay')).toBe(true);
    const dealIdx = chips.findIndex(c => c.key === 'bandit.fallout_deal');
    const payIdx = chips.findIndex(c => c.key === 'bandit.fallout_pay');
    expect(dealIdx).toBeLessThan(payIdx);
  });

  it('ranks toll pay and rope fight after persuade fails at Moonbroken Landing', () => {
    const character = stub({
      location: 'The Moonbroken Landing',
      quest_flags: {
        green_hand_quest_accepted: true,
        green_hand_toll_persuade_failed: true,
        moonbroken_landing_surveyed: true,
      },
      scene_package: pkgFor('The Moonbroken Landing', [
        {
          interaction_id: 'landing.ask_toll_price',
          label_key: 'Ask Rell the toll price',
          action: 'ask about the toll price',
          priority: 50,
        },
        {
          interaction_id: 'landing.pay_toll',
          label_key: 'Pay the Green Hand toll (8 gp)',
          action: 'pay the green hand toll',
          priority: 50,
        },
        {
          interaction_id: 'landing.cut_toll_rope',
          label_key: 'Cut the false toll rope',
          action: 'cut the toll rope',
          priority: 50,
        },
        {
          interaction_id: 'explore.survey',
          label_key: 'Survey the area',
          action: 'search The Moonbroken Landing',
          priority: 5,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const payIdx = chips.findIndex(c => c.key === 'landing.pay_toll');
    const ropeIdx = chips.findIndex(c => c.key === 'landing.cut_toll_rope');
    const askIdx = chips.findIndex(c => c.key === 'landing.ask_toll_price');
    expect(payIdx).toBeGreaterThanOrEqual(0);
    expect(ropeIdx).toBeGreaterThanOrEqual(0);
    expect(payIdx).toBeLessThan(askIdx);
    expect(ropeIdx).toBeLessThan(askIdx);
  });

  it('ranks rope ahead of toll pay when persuade failed and purse is short', () => {
    const character = stub({
      location: 'The Moonbroken Landing',
      gold: 2,
      quest_flags: {
        green_hand_quest_accepted: true,
        green_hand_toll_persuade_failed: true,
        moonbroken_landing_surveyed: true,
      },
      scene_package: pkgFor('The Moonbroken Landing', [
        {
          interaction_id: 'landing.pay_toll',
          label_key: 'Pay the Green Hand toll (8 gp)',
          action: 'pay the green hand toll',
          priority: 50,
          price_gp: 8,
          afford: false,
        },
        {
          interaction_id: 'landing.cut_toll_rope',
          label_key: 'Cut the false toll rope',
          action: 'cut the toll rope',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const pay = chips.find(c => c.key === 'landing.pay_toll');
    const rope = chips.find(c => c.key === 'landing.cut_toll_rope');
    expect(pay?.afford).toBe(false);
    const payIdx = chips.findIndex(c => c.key === 'landing.pay_toll');
    const ropeIdx = chips.findIndex(c => c.key === 'landing.cut_toll_rope');
    expect(ropeIdx).toBeLessThan(payIdx);
  });

  it('ranks yard investigate and fight ahead of hush pay when persuade failed and purse is short', () => {
    const character = stub({
      location: 'The North Brass Yard',
      gold: 8,
      quest_flags: {
        green_hand_quest_accepted: true,
        green_hand_north_yard_known: true,
        green_hand_vex_persuade_failed: true,
      },
      scene_package: pkgFor('The North Brass Yard', [
        {
          interaction_id: 'brass_yard.buy_hush',
          label_key: 'Pay Vex hush gold',
          action: 'pay Vex hush gold',
          priority: 50,
          price_gp: 20,
          afford: false,
        },
        {
          interaction_id: 'brass_yard.investigate',
          label_key: 'Investigate north brass manifests',
          action: 'investigate the north brass manifests',
          priority: 50,
        },
        {
          interaction_id: 'brass_yard.fight_vex',
          label_key: 'Fight Vex',
          action: 'fight Vex',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const pay = chips.find(c => c.key === 'brass_yard.buy_hush');
    expect(pay?.afford).toBe(false);
    const payIdx = chips.findIndex(c => c.key === 'brass_yard.buy_hush');
    const invIdx = chips.findIndex(c => c.key === 'brass_yard.investigate');
    const fightIdx = chips.findIndex(c => c.key === 'brass_yard.fight_vex');
    expect(invIdx).toBeLessThan(payIdx);
    expect(fightIdx).toBeLessThan(payIdx);
  });

  it('ranks river recover and fight ahead of scavenger pay when bargain failed and purse is short', () => {
    const character = stub({
      location: 'The Underground River',
      gold: 4,
      quest_flags: {
        river_brass_scavenge_known: true,
        river_brass_scavenge_deal_failed: true,
        green_hand_camp_fallout_complete: true,
      },
      scene_package: pkgFor('The Underground River', [
        {
          interaction_id: 'river.pay_scavengers',
          label_key: 'Buy scavengers off',
          action: 'pay the scavengers off',
          priority: 50,
          price_gp: 10,
          afford: false,
        },
        {
          interaction_id: 'river.recover_seals',
          label_key: 'Recover silt seals for Caldus',
          action: 'recover the river seals',
          priority: 50,
        },
        {
          interaction_id: 'river.fight_scavengers',
          label_key: 'Attack the scavengers',
          action: 'attack the scavengers',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const pay = chips.find(c => c.key === 'river.pay_scavengers');
    expect(pay?.afford).toBe(false);
    const payIdx = chips.findIndex(c => c.key === 'river.pay_scavengers');
    const recoverIdx = chips.findIndex(c => c.key === 'river.recover_seals');
    const fightIdx = chips.findIndex(c => c.key === 'river.fight_scavengers');
    expect(recoverIdx).toBeLessThan(payIdx);
    expect(fightIdx).toBeLessThan(payIdx);
  });

  it('keeps market river-via-shrine travel when ScenePackage has more than eight suggestions', () => {
    const crowded: ScenePackage['ui_suggestions'] = [
      { interaction_id: 'market.travel_moonbroken_landing', label_key: 'Travel to the Moonbroken Landing', action: 'travel to The Moonbroken Landing', priority: 90 },
      { interaction_id: 'market.travel_soft_ledger_cut', label_key: 'Travel to the Soft Ledger Cut', action: 'travel to The Soft Ledger Cut', priority: 85 },
      { interaction_id: 'market.travel_broken_moon_wharf', label_key: 'Travel to the Broken Moon Wharf', action: 'travel to The Broken Moon Wharf', priority: 80 },
      { interaction_id: 'market.travel_bandit_camp_fallout', label_key: 'Travel to the Bandit Camp fallout', action: 'travel to The Bandit Camp', priority: 75 },
      { interaction_id: 'explore.survey', label_key: 'Survey the area', action: 'search The Goblin Market', priority: 70 },
      { interaction_id: 'cellar.listen', label_key: 'Listen at the stalls', action: 'listen at the stalls', priority: 65 },
      { interaction_id: 'market.press_runner_slip', label_key: 'Press the runner slip', action: 'press the runner slip', priority: 60 },
      { interaction_id: 'market.claim_pilgrim_favor', label_key: 'Claim pilgrim favor', action: 'claim pilgrim favor', priority: 55 },
      { interaction_id: 'market.travel_shrine_for_river', label_key: 'Reach the Underground River via the shrine', action: 'travel to The Shrine of the Forgotten', priority: 50 },
    ];
    const character = stub({
      location: 'The Goblin Market',
      quest_flags: {
        river_brass_scavenge_known: true,
        green_hand_camp_fallout_complete: true,
      },
      scene_package: pkgFor('The Goblin Market', crowded),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'market.travel_shrine_for_river')).toBe(true);
  });

  it('keeps Echo Ward offer chip when ScenePackage has more than eight suggestions', () => {
    const crowded: ScenePackage['ui_suggestions'] = [
      { interaction_id: 'shrine.ask_echo_ward', label_key: 'Ask Caldus about the Echo Ward', action: 'talk to Caldus about the Echo Ward', priority: 90 },
      { interaction_id: 'shrine.inspect_bowl', label_key: 'Inspect the offering bowl', action: 'inspect the offering bowl', priority: 85 },
      { interaction_id: 'shrine.speak_caldus', label_key: 'Speak with Caldus', action: 'talk to Caldus', priority: 80 },
      { interaction_id: 'travel.to_goblin_market', label_key: 'Travel to Goblin Market', action: 'travel to The Goblin Market', priority: 75 },
      { interaction_id: 'travel.to_sunken_corridor', label_key: 'Travel to Sunken Corridor', action: 'travel to The Sunken Corridor', priority: 70 },
      { interaction_id: 'travel.to_vault_of_echoes', label_key: 'Travel to Vault of Echoes', action: 'travel to The Vault of Echoes', priority: 65 },
      { interaction_id: 'explore.survey', label_key: 'Survey the area', action: 'search The Shrine of the Forgotten', priority: 60 },
      { interaction_id: 'rest.long', label_key: 'Take a long rest', action: 'take a long rest', priority: 55 },
      { interaction_id: 'shrine.report_brass_manifests', label_key: 'Report brass manifests', action: 'report brass manifests to Caldus', priority: 50 },
    ];
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        green_hand_campaign_complete: true,
        echo_ward_quest_offered: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', crowded),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'shrine.ask_echo_ward')).toBe(true);
  });

  it('keeps shrine broken-moon wharf travel when ScenePackage has more than eight suggestions', () => {
    const crowded: ScenePackage['ui_suggestions'] = [
      { interaction_id: 'shrine.travel_broken_moon_wharf', label_key: 'Travel to the Broken Moon Wharf', action: 'travel to The Broken Moon Wharf', priority: 90 },
      { interaction_id: 'shrine.inspect_bowl', label_key: 'Inspect the offering bowl', action: 'inspect the offering bowl', priority: 85 },
      { interaction_id: 'shrine.speak_caldus', label_key: 'Speak with Caldus', action: 'talk to Caldus', priority: 80 },
      { interaction_id: 'travel.to_goblin_market', label_key: 'Travel to Goblin Market', action: 'travel to The Goblin Market', priority: 75 },
      { interaction_id: 'travel.to_sunken_corridor', label_key: 'Travel to Sunken Corridor', action: 'travel to The Sunken Corridor', priority: 70 },
      { interaction_id: 'travel.to_vault_of_echoes', label_key: 'Travel to Vault of Echoes', action: 'travel to The Vault of Echoes', priority: 65 },
      { interaction_id: 'explore.survey', label_key: 'Survey the area', action: 'search The Shrine of the Forgotten', priority: 60 },
      { interaction_id: 'rest.long', label_key: 'Take a long rest', action: 'take a long rest', priority: 55 },
      { interaction_id: 'shrine.report_brass_manifests', label_key: 'Report brass manifests', action: 'report brass manifests to Caldus', priority: 50 },
    ];
    const character = stub({
      location: 'The Shrine of the Forgotten',
      quest_flags: {
        green_hand_adventure_complete: true,
        broken_moon_wharf_known: true,
      },
      scene_package: pkgFor('The Shrine of the Forgotten', crowded),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    expect(chips.some(c => c.key === 'shrine.travel_broken_moon_wharf')).toBe(true);
  });

  it('ranks bandit fallout fight ahead of heat pay when deal failed and purse is short', () => {
    const character = stub({
      location: 'The Bandit Camp',
      gold: 4,
      quest_flags: {
        green_hand_camp_fallout_known: true,
        green_hand_camp_fallout_deal_failed: true,
      },
      scene_package: pkgFor('The Bandit Camp', [
        {
          interaction_id: 'bandit.fallout_pay',
          label_key: 'Pay camp heat gold',
          action: 'pay camp heat gold',
          priority: 50,
          price_gp: 12,
          afford: false,
        },
        {
          interaction_id: 'bandit.fallout_fight',
          label_key: 'Fight camp runners',
          action: 'attack the bandit runners',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const pay = chips.find(c => c.key === 'bandit.fallout_pay');
    expect(pay?.afford).toBe(false);
    const payIdx = chips.findIndex(c => c.key === 'bandit.fallout_pay');
    const fightIdx = chips.findIndex(c => c.key === 'bandit.fallout_fight');
    expect(fightIdx).toBeLessThan(payIdx);
  });

  it('ranks wharf investigate and fight ahead of hush pay when persuade failed and purse is short', () => {
    const character = stub({
      location: 'The Broken Moon Wharf',
      gold: 4,
      quest_flags: {
        green_hand_adventure_complete: true,
        broken_moon_sera_persuade_failed: true,
      },
      scene_package: pkgFor('The Broken Moon Wharf', [
        {
          interaction_id: 'wharf.buy_hush',
          label_key: 'Pay Sera crate hush gold',
          action: 'pay Sera crate hush gold',
          priority: 50,
          price_gp: 16,
          afford: false,
        },
        {
          interaction_id: 'wharf.investigate',
          label_key: 'Investigate crate seals',
          action: 'investigate the crate seals',
          priority: 50,
        },
        {
          interaction_id: 'wharf.fight_sera',
          label_key: 'Fight Sera',
          action: 'fight Sera',
          priority: 50,
        },
      ]),
    });
    const chips = playActionChips(character, [], [], t, false, false);
    const pay = chips.find(c => c.key === 'wharf.buy_hush');
    expect(pay?.afford).toBe(false);
    const payIdx = chips.findIndex(c => c.key === 'wharf.buy_hush');
    const invIdx = chips.findIndex(c => c.key === 'wharf.investigate');
    const fightIdx = chips.findIndex(c => c.key === 'wharf.fight_sera');
    expect(invIdx).toBeLessThan(payIdx);
    expect(fightIdx).toBeLessThan(payIdx);
  });
});
