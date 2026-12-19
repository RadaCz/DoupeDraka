import { describe, expect, it } from 'vitest';
import type { Character, ScenePackageUiSuggestion } from '../types';
import {
  bellWardenPreparations,
  inventoryAdventureCallout,
  nibBargainOutcome,
  optionalLeads,
} from './adventureChronicle';

function ghPayChip(interactionId: string, priceGp: number, gold: number): ScenePackageUiSuggestion {
  return {
    interaction_id: interactionId,
    label_key: 'pay',
    action: 'pay',
    priority: 50,
    price_gp: priceGp,
    afford: gold >= priceGp,
  };
}

function withGhPayStubs(
  overrides: Partial<Character> & { gold: number },
  pay: ScenePackageUiSuggestion,
): Partial<Character> {
  return {
    ...overrides,
    scene_package: {
      schema_version: 1,
      content_version: 'test',
      scene_id: 'test',
      location_id: overrides.location ?? 'The Goblin Market',
      ui_suggestions: [pay],
    },
  };
}

function hero(overrides: Partial<Character> = {}): Character {
  const quest_flags = { ...(overrides.quest_flags ?? {}) };
  const { scene_package: scenePackageOverride, quest_flags: _ignored, ...rest } = overrides;
  const base = {
    id: '1',
    name: 'Hero',
    level: 2,
    location: 'The Goblin Market',
    inventory: [],
    ...rest,
    quest_flags,
  };
  const flags = base.quest_flags ?? {};
  const quest_context = {
    nib_ledger_bargain_outcome: nibBargainOutcome(flags),
    caldus_ledger_prep_eligible: Boolean(
      flags.bandit_shrine_evidence
        && flags.bell_quest_complete
        && (flags.vault_hint_given || flags.vault_unlocked),
    ),
    ...(scenePackageOverride?.quest_context ?? {}),
  };
  return {
    ...base,
    scene_package: {
      schema_version: 1,
      content_version: 'test',
      scene_id: 'test',
      location_id: base.location ?? '',
      ui_suggestions: [],
      ...scenePackageOverride,
      quest_context,
    },
  } as Character;
}

describe('adventureChronicle optional leads', () => {
  it('hides bandit evidence until discovery', () => {
    expect(optionalLeads(hero())).toEqual([]);
  });

  it('shows actionable Nib lead with ledger before bargain', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: { bandit_shrine_evidence: true },
        inventory: ['Shrine goods ledger'],
      }),
    );
    expect(leads.some(l => l.id === 'lead.bandit_evidence' && l.status === 'actionable')).toBe(true);
  });

  it('marks bandit lead complete after Caldus briefing', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          bandit_shrine_evidence: true,
          vault_briefed_bandits: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.bandit_evidence');
    expect(lead?.status).toBe('complete');
  });

  it('records ledger trade payoff without implying the ledger remains', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          bandit_shrine_evidence: true,
          nib_ledger_traded_for_bell: true,
          nib_ledger_bargain_resolved: true,
        },
        inventory: ['Shrine bell'],
      }),
    );
    const lead = leads.find(l => l.id === 'lead.bandit_evidence');
    expect(lead?.status).toBe('story');
    expect(lead?.bodyKey).toMatch(/traded the ledger/i);
    expect(lead?.bodyKey).not.toMatch(/potion discount/i);
  });

  it('hides crypt relic until sarcophagus inspected', () => {
    expect(optionalLeads(hero({ quest_flags: { crypt_relic_claimed: false } }))).toEqual([]);
  });

  it('surfaces actionable pilgrim charm lead when bind reward is in pack', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: { echo_ward_bound: true },
        inventory: ['Echo warning charm'],
      }),
    );
    const lead = leads.find(l => l.id === 'lead.echo_pilgrim_chain');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/present the warning charm/i);
  });

  it('marks pilgrim chain complete after Mara pier tip', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_bound: true,
          echo_charm_shrine_blessing: true,
          soft_ledger_pilgrim_door: true,
          mara_pilgrim_pier_tip: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.echo_pilgrim_chain');
    expect(lead?.status).toBe('complete');
  });

  it('does not repeat Soft Ledger hush coaching after hush-sign spent', () => {
    const ghClosed = {
      green_hand_campaign_complete: true,
      echo_ward_complete: true,
      echo_ward_bound: true,
      echo_charm_shrine_blessing: true,
      echo_pilgrim_hush_used: true,
      soft_ledger_pilgrim_door: true,
    };
    const leads = optionalLeads(hero({ quest_flags: ghClosed }));
    const shrine = leads.find(l => l.id === 'lead.echo_ward_shrine_aftermath');
    expect(shrine).toBeUndefined();
    const pilgrim = leads.find(l => l.id === 'lead.echo_pilgrim_chain');
    expect(pilgrim?.status).toBe('actionable');
    expect(pilgrim?.bodyKey).toMatch(/ask Mara/i);
  });

  it('surfaces actionable muted brass lead after steel echo resolution', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          echo_ward_fought: true,
        },
        inventory: ['Muted brass dust'],
      }),
    );
    const lead = leads.find(l => l.id === 'lead.echo_muted_brass');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/Stealth advantage/i);
  });

  it('does not reopen crypt relic hunt after Echo Ward is complete', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          crypt_sarcophagus_inspected: true,
        },
      }),
    );
    expect(leads.some(l => l.id === 'lead.crypt_relic')).toBe(false);
  });

  it('surfaces silt-heart echo lead when river is closed but pulse unsettled', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          echo_ward_silenced: true,
          waterway_silt_heart_named: true,
          river_brass_scavenge_known: true,
          river_brass_scavenge_complete: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.silt_heart_echo');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/listen/i);
  });

  it('completes silt-heart echo lead with ledger hush copy', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          waterway_silt_heart_named: true,
          river_brass_scavenge_complete: true,
          silt_heart_echo_settled: true,
          silt_heart_echo_quiet: true,
          soft_ledger_silt_crossing_hush: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.silt_heart_echo');
    expect(lead?.status).toBe('complete');
    expect(lead?.bodyKey).toMatch(/Soft Ledger/i);
  });

  it('updates silt-heart echo lead after attunement', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          echo_ward_bound: true,
          waterway_silt_heart_named: true,
          river_brass_scavenge_complete: true,
          silt_heart_echo_attuned: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.silt_heart_echo');
    expect(lead?.bodyKey).toMatch(/answer the echo-touched remnant/i);
  });

  it('surfaces Mara silt-heart coaching after Echo when the pulse is not named yet', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          green_hand_campaign_complete: true,
          echo_ward_complete: true,
          echo_ward_silenced: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.echo_waterway_silt');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/deeper pulse/i);
  });

  it('marks silence path brass lead complete after dust spend', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          echo_ward_complete: true,
          echo_ward_silenced: true,
          muted_brass_dust_spent: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.echo_muted_brass');
    expect(lead?.status).toBe('complete');
  });
});

describe('adventureChronicle preparations', () => {
  it('surfaces vault travel prep when the route is open but descent is pending', () => {
    const prep = bellWardenPreparations(
      hero({
        location: 'The Shrine of the Forgotten',
        quest_flags: {
          bell_quest_complete: true,
          vault_unlocked: true,
        },
      }),
    );
    const route = prep.find(p => p.id === 'prep.vault_route');
    expect(route?.status).toBe('actionable');
    expect(route?.bodyKey).toMatch(/Travel chip/i);
  });

  it('marks vault route prep complete once the hero is inside the vault', () => {
    const prep = bellWardenPreparations(
      hero({
        location: 'The Vault of Echoes',
        quest_flags: {
          bell_quest_complete: true,
          vault_unlocked: true,
        },
      }),
    );
    expect(prep.find(p => p.id === 'prep.vault_route')?.status).toBe('complete');
  });

  it('hides vault route prep after the first descent story award', () => {
    const prep = bellWardenPreparations(
      hero({
        quest_flags: {
          bell_quest_complete: true,
          vault_unlocked: true,
          vault_first_descent_story_awarded: true,
        },
      }),
    );
    expect(prep.some(p => p.id === 'prep.vault_route')).toBe(false);
  });

  it('shows Caldus ledger prep when actionable', () => {
    const prep = bellWardenPreparations(
      hero({
        inventory: ['Shrine goods ledger'],
        quest_flags: {
          bell_quest_complete: true,
          vault_hint_given: true,
          bandit_shrine_evidence: true,
        },
      }),
    );
    expect(prep.some(p => p.id === 'prep.caldus_ledger' && p.status === 'actionable')).toBe(true);
  });

  it('shows consumed Caldus prep after Bell Chorus spend', () => {
    const prep = bellWardenPreparations(
      hero({
        quest_flags: {
          bell_quest_complete: true,
          vault_briefed_bandits: true,
          vault_briefed_bandits_spent: true,
        },
      }),
    );
    expect(prep.find(p => p.id === 'prep.caldus_ledger')?.status).toBe('consumed');
  });

  it('forecloses Caldus ledger prep after trading the ledger for the bell', () => {
    const prep = bellWardenPreparations(
      hero({
        quest_flags: {
          bell_quest_complete: true,
          vault_unlocked: true,
          nib_ledger_traded_for_bell: true,
        },
      }),
    );
    const card = prep.find(p => p.id === 'prep.caldus_ledger');
    expect(card?.status).toBe('story');
    expect(card?.bodyKey).toMatch(/traded the ledger/i);
  });

  it('echo shard states stay accurate', () => {
    const pending = bellWardenPreparations(
      hero({
        inventory: ['Echo shard'],
        quest_flags: { bell_quest_complete: true, vault_hint_given: true },
      }),
    );
    expect(pending.find(p => p.id === 'prep.echo_shard')?.status).toBe('actionable');

    const ready = bellWardenPreparations(
      hero({
        quest_flags: {
          bell_quest_complete: true,
          vault_hint_given: true,
          warden_bell_weakness: true,
        },
      }),
    );
    expect(ready.find(p => p.id === 'prep.echo_shard')?.status).toBe('complete');

    const spent = bellWardenPreparations(
      hero({
        quest_flags: {
          bell_quest_complete: true,
          vault_hint_given: true,
          warden_bell_weakness: true,
          warden_bell_weakness_spent: true,
        },
      }),
    );
    expect(spent.find(p => p.id === 'prep.echo_shard')?.status).toBe('consumed');
  });
});

describe('nibBargainOutcome', () => {
  it('distinguishes ledger trade for bell from potion discount', () => {
    expect(
      nibBargainOutcome({
        nib_ledger_traded_for_bell: true,
        nib_ledger_bargain_resolved: true,
      }),
    ).toBe('traded_for_bell');
  });

  it('tracks gold, available discount, and consumed discount', () => {
    expect(nibBargainOutcome({ nib_ledger_bargain_gold: true })).toBe('gold');
    expect(
      nibBargainOutcome({
        nib_ledger_bargain_discount: true,
        nib_ledger_discount_available: true,
      }),
    ).toBe('discount_available');
    expect(
      nibBargainOutcome({
        nib_ledger_bargain_discount: true,
        nib_ledger_discount_consumed: true,
      }),
    ).toBe('discount_consumed');
  });
});

describe('inventoryAdventureCallout', () => {
  it('shows ledger callouts and Caldus hint when eligible', () => {
    const text = inventoryAdventureCallout(
      hero({
        inventory: ['Shrine goods ledger'],
        quest_flags: {
          bandit_shrine_evidence: true,
          bell_quest_complete: true,
          vault_hint_given: true,
        },
      }),
      'Shrine goods ledger',
    );
    expect(text).toMatch(/Goblin Market|Nib/i);
    expect(text).toMatch(/Caldus/i);
  });

  it('points shrine bell in pack at Caldus return', () => {
    const text = inventoryAdventureCallout(
      hero({
        inventory: ['Shrine bell'],
        quest_flags: { bell_quest_accepted: true, bell_acquired: true },
      }),
      'Shrine bell',
    );
    expect(text).toMatch(/Return it to Caldus|Vrát/i);
  });

  it('removes echo shard callout after weakness revealed', () => {
    expect(
      inventoryAdventureCallout(
        hero({ quest_flags: { warden_bell_weakness: true } }),
        'Echo shard',
      ),
    ).toBeNull();
  });
});

describe('optionalLeads Green Hand brass proof', () => {
  const ghBase = {
    green_hand_quest_accepted: true,
    green_hand_quest_complete: true,
    chapter_one_complete: true,
  };

  it('hides until the Green Hand quest is accepted', () => {
    const leads = optionalLeads(hero({ quest_flags: { green_hand_vex_exposed: true } }));
    expect(leads.some(l => l.id === 'lead.green_hand_brass_proof')).toBe(false);
  });

  it('surfaces toll fallback lead after persuade fails', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 12,
        quest_flags: {
          green_hand_quest_accepted: true,
          green_hand_toll_persuade_failed: true,
        },
      }, ghPayChip('landing.pay_toll', 8, 12))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/Pay the 8 gp toll|cut the false toll rope/i);
    expect(lead?.bodyKey).toMatch(/will not work again/i);
  });

  it('surfaces steel-only toll lead when persuade failed and purse is short', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 2,
        quest_flags: {
          green_hand_quest_accepted: true,
          green_hand_toll_persuade_failed: true,
        },
      }, ghPayChip('landing.pay_toll', 8, 2))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/cut the false toll rope with steel/i);
    expect(lead?.bodyKey).toMatch(/only 2 gp/i);
  });

  it('surfaces steel-only yard lead when Vex persuade failed and purse is short', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 8,
        quest_flags: {
          ...ghBase,
          green_hand_north_yard_known: true,
          green_hand_vex_persuade_failed: true,
        },
      }, ghPayChip('brass_yard.buy_hush', 20, 8))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/investigate the north brass manifests or draw steel/i);
    expect(lead?.bodyKey).toMatch(/only 8 gp/i);
    expect(lead?.bodyKey).toMatch(/20 gp hush/i);
  });

  it('surfaces steel-only wharf lead when Sera persuade failed and purse is short', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 5,
        quest_flags: {
          ...ghBase,
          green_hand_adventure_complete: true,
          broken_moon_sera_persuade_failed: true,
        },
      }, ghPayChip('wharf.buy_hush', 16, 5))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/investigate the crate seals or draw steel/i);
    expect(lead?.bodyKey).toMatch(/only 5 gp/i);
    expect(lead?.bodyKey).toMatch(/16 gp hush/i);
  });

  it('surfaces north yard paths when manifests are still hidden', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          green_hand_north_yard_known: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/Investigate again|hush gold|enforcers/i);
  });

  it('surfaces Vex manifest report lead after investigation', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          green_hand_vex_exposed: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/manifests/i);
  });

  it('prioritises pier crate seals over yard proof when both flags set', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          green_hand_vex_exposed: true,
          green_hand_adventure_complete: true,
          broken_moon_sera_exposed: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/crate seals/i);
  });

  it('surfaces steel-only river lead when bargain failed and purse is short', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 4,
        quest_flags: {
          ...ghBase,
          river_brass_scavenge_known: true,
          river_brass_scavenge_deal_failed: true,
          green_hand_camp_fallout_complete: true,
        },
      }, ghPayChip('river.pay_scavengers', 10, 4))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/recover seals for Caldus or draw steel/i);
    expect(lead?.bodyKey).toMatch(/only 4 gp/i);
    expect(lead?.bodyKey).toMatch(/10 gp payoff/i);
  });

  it('surfaces steel-only camp fallout lead when deal failed and purse is short', () => {
    const leads = optionalLeads(
      hero(withGhPayStubs({
        gold: 5,
        quest_flags: {
          ...ghBase,
          green_hand_camp_fallout_known: true,
          green_hand_camp_fallout_deal_failed: true,
          broken_moon_wharf_complete: true,
        },
      }, ghPayChip('bandit.fallout_pay', 12, 5))),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/fight at the camp or wait/i);
    expect(lead?.bodyKey).toMatch(/only 5 gp/i);
    expect(lead?.bodyKey).toMatch(/12 gp heat gold/i);
  });

  it('surfaces river seal report before campaign coda', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          river_brass_scavenge_recovered: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.bodyKey).toMatch(/Underground River/i);
  });

  it('points at Caldus coda when proofs are on file', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          green_hand_coda_ready: true,
        },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.green_hand_brass_proof');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/close the Green Hand brass war/i);
  });

  it('hides after the Green Hand campaign closes', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghBase,
          green_hand_campaign_complete: true,
          green_hand_coda_ready: true,
        },
      }),
    );
    expect(leads.some(l => l.id === 'lead.green_hand_brass_proof')).toBe(false);
  });
});

describe('optionalLeads Green Hand to Echo Ward', () => {
  const ghClosed = {
    ...{
      green_hand_quest_accepted: true,
      chapter_one_complete: true,
    },
    green_hand_campaign_complete: true,
  };

  it('surfaces Echo Ward offer after brass war closes', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_quest_offered: true,
        },
      }),
    );
    expect(leads.some(l => l.id === 'lead.green_hand_brass_proof')).toBe(false);
    const offer = leads.find(l => l.id === 'lead.echo_ward_offer');
    expect(offer?.status).toBe('actionable');
    expect(offer?.bodyKey).toMatch(/Ask Caldus about the Echo Ward/i);
  });

  it('names quiet standing on the closed brass war card', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          green_hand_lasting_quiet_favor: true,
        },
      }),
    );
    const closed = leads.find(l => l.id === 'lead.green_hand_brass_war_closed');
    expect(closed?.status).toBe('complete');
    expect(closed?.bodyKey).toMatch(/quiet hand/i);
  });

  it('surfaces crypt journey lead after Echo Ward is accepted', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_quest_offered: true,
          echo_ward_quest_accepted: true,
        },
      }),
    );
    const journey = leads.find(l => l.id === 'lead.echo_ward_journey');
    expect(journey?.status).toBe('actionable');
    expect(journey?.bodyKey).toMatch(/Forgotten Crypt/i);
  });

  it('defers to aftermath leads after Echo Ward completes', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_complete: true,
          echo_ward_fought: true,
        },
        inventory: ['Muted brass dust'],
      }),
    );
    expect(leads.some(l => l.id === 'lead.echo_ward_offer')).toBe(false);
    expect(leads.some(l => l.id === 'lead.echo_muted_brass')).toBe(true);
    const shrine = leads.find(l => l.id === 'lead.echo_ward_shrine_aftermath');
    expect(shrine?.bodyKey).toMatch(/steel|muted brass/i);
    expect(shrine?.status).toBe('actionable');
  });

  it('surfaces distinct shrine aftermath copy for bind silence and fight', () => {
    const bind = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_complete: true,
          echo_ward_bound: true,
        },
        inventory: ['Echo warning charm'],
      }),
    ).find(l => l.id === 'lead.echo_ward_shrine_aftermath');
    expect(bind?.bodyKey).toMatch(/present the Echo warning charm/i);

    const silence = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_complete: true,
          echo_ward_silenced: true,
        },
        inventory: ['Muted brass dust'],
      }),
    ).find(l => l.id === 'lead.echo_ward_shrine_aftermath');
    expect(silence?.bodyKey).toMatch(/missing warning|silenced/i);

    const fight = optionalLeads(
      hero({
        quest_flags: {
          ...ghClosed,
          echo_ward_complete: true,
          echo_ward_fought: true,
          muted_brass_dust_spent: true,
        },
      }),
    ).find(l => l.id === 'lead.echo_ward_shrine_aftermath');
    expect(fight?.bodyKey).toMatch(/steel/i);
    expect(fight?.status).toBe('complete');
  });
});

describe('optionalLeads waterway brass invent', () => {
  const waterwayCoda = {
    green_hand_campaign_complete: true,
    echo_ward_complete: true,
    waterway_silt_heart_named: true,
    river_brass_scavenge_complete: true,
    silt_heart_echo_settled: true,
    waterway_river_ledger_closed: true,
    waterway_pilgrim_watch_complete: true,
    waterway_market_gossip_sealed: true,
    waterway_silt_breach_complete: true,
    waterway_silt_breach_reported_caldus: true,
    waterway_ferry_quiet_standing_acknowledged: true,
    waterway_ferry_rumormonger_stung: true,
  };

  it('coaches free-text invent scheme before the one-shot flag is set', () => {
    const leads = optionalLeads(hero({ quest_flags: waterwayCoda }));
    const lead = leads.find(l => l.id === 'lead.waterway_brass_invent_pending');
    expect(lead?.status).toBe('actionable');
    expect(lead?.bodyKey).toMatch(/invent-scheme chip|inventing a scheme/i);
    expect(lead?.bodyKey).toMatch(/nib/i);
  });
});

describe('optionalLeads shrine bell return', () => {
  it('surfaces actionable return lead when the bell is in pack', () => {
    const leads = optionalLeads(
      hero({
        inventory: ['Shrine bell'],
        quest_flags: { bell_quest_accepted: true, bell_acquired: true },
      }),
    );
    expect(
      leads.some(l => l.id === 'lead.shrine_bell_return' && l.status === 'actionable'),
    ).toBe(true);
  });

  it('marks shrine bell lead complete after return', () => {
    const leads = optionalLeads(
      hero({
        quest_flags: { bell_quest_complete: true },
      }),
    );
    const lead = leads.find(l => l.id === 'lead.shrine_bell_return');
    expect(lead?.status).toBe('complete');
  });
});