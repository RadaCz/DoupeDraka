import type { Character } from '../types';
import { scenePayPriceGp } from '../game/scenePayAfford';
import { questObjectiveSource } from '../questProgress';

export type ChronicleCardStatus = 'pending' | 'actionable' | 'complete' | 'consumed' | 'story';

export type ChronicleCard = {
  id: string;
  titleKey: string;
  bodyKey: string;
  status: ChronicleCardStatus;
  statusLabelKey: string;
};

const SHRINE_LEDGER = 'shrine goods ledger';
const SHRINE_BELL = 'shrine bell';
const ECHO_SHARD = 'echo shard';

const STATUS_LABEL: Record<ChronicleCardStatus, string> = {
  pending: 'Pending',
  actionable: 'Action available',
  complete: 'Ready',
  consumed: 'Used',
  story: 'Story knowledge',
};

export function chronicleStatusLabel(status: ChronicleCardStatus): string {
  return STATUS_LABEL[status];
}

export function hasInventoryItem(character: Character, label: string): boolean {
  const needle = label.toLowerCase();
  return (character.inventory ?? []).some(item => item.toLowerCase() === needle);
}

type NibBargainOutcome =
  | 'none'
  | 'gold'
  | 'discount_available'
  | 'discount_consumed'
  | 'traded_for_bell';

function nibBargainOutcomeFromFlags(flags: Record<string, boolean>): NibBargainOutcome {
  if (flags.nib_ledger_traded_for_bell) return 'traded_for_bell';
  if (flags.nib_ledger_bargain_gold) return 'gold';
  if (flags.nib_ledger_bargain_discount) {
    if (flags.nib_ledger_discount_consumed || !flags.nib_ledger_discount_available) {
      return 'discount_consumed';
    }
    return 'discount_available';
  }
  if (flags.nib_ledger_bargain_resolved && !flags.nib_ledger_bargain_gold) {
    return 'discount_consumed';
  }
  return 'none';
}

function nibBargainOutcomeForCharacter(character: Character): NibBargainOutcome {
  const fromPackage = questObjectiveSource(character).nib_ledger_bargain_outcome;
  if (fromPackage === 'gold'
    || fromPackage === 'discount_available'
    || fromPackage === 'discount_consumed'
    || fromPackage === 'traded_for_bell'
    || fromPackage === 'none') {
    return fromPackage;
  }
  return 'none';
}

function caldusLedgerPrepEligible(character: Character): boolean {
  return questObjectiveSource(character).caldus_ledger_prep_eligible === true;
}

/** Flag-only helper — production chronicle paths prefer `quest_context` via `nibBargainOutcomeForCharacter`. */
export function nibBargainOutcome(flags: Record<string, boolean> = {}): NibBargainOutcome {
  return nibBargainOutcomeFromFlags(flags);
}

function banditEvidenceLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.bandit_shrine_evidence) return null;

  const ledger = hasInventoryItem(character, SHRINE_LEDGER);
  const nibOutcome = nibBargainOutcomeForCharacter(character);
  const caldusReady = caldusLedgerPrepEligible(character);
  const caldusDone = Boolean(flags.vault_briefed_bandits);

  if (caldusDone) {
    return {
      id: 'lead.bandit_evidence',
      titleKey: 'Stolen shrine goods',
      bodyKey: 'Caldus studied the ledger — the shrine briefing for the Bell Chorus is recorded below.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }

  let bodyKey =
    'You secured proof that bandits fenced stolen shrine goods. The ledger in your pack is evidence.';
  if (ledger && nibOutcome === 'none') {
    bodyKey =
      'You carry proof and the Shrine goods ledger. Confront Nib at the Goblin Market to settle the theft.';
  } else if (nibOutcome === 'discount_available') {
    bodyKey =
      'Nib owes you a one-time healing potion discount. The ledger remains evidence you can still show Caldus.';
  } else if (nibOutcome === 'discount_consumed') {
    bodyKey =
      'Nib honored your potion discount. Keep the ledger — Caldus can still study it for the Vault.';
  } else if (nibOutcome === 'gold') {
    bodyKey =
      'Nib paid you 5 gp to bury the scandal. The ledger still documents the theft for Caldus.';
  } else if (nibOutcome === 'traded_for_bell') {
    bodyKey =
      'You traded the ledger to Nib for the shrine bell. Caldus cannot study those pages for Bell Chorus prep.';
  }
  if (ledger && caldusReady && !caldusDone) {
    bodyKey += ' Present the ledger to Caldus at the Shrine when you are ready.';
  }

  const actionable = (ledger && nibOutcome === 'none') || (ledger && caldusReady && !caldusDone);

  return {
    id: 'lead.bandit_evidence',
    titleKey: 'Stolen shrine goods',
    bodyKey,
    status: actionable ? 'actionable' : 'story',
    statusLabelKey: actionable ? STATUS_LABEL.actionable : STATUS_LABEL.story,
  };
}

function shrineBellReturnLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (flags.bell_quest_complete) {
    return {
      id: 'lead.shrine_bell_return',
      titleKey: 'The shrine bell',
      bodyKey: 'You returned the bell to Caldus; the shrine falls quiet again.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  const holding = hasInventoryItem(character, SHRINE_BELL);
  if (!(flags.bell_acquired || flags.bell_found) && !holding) return null;
  if (!holding && (flags.bell_acquired || flags.bell_found)) {
    // Flag set but item missing — still point at the shrine return beat.
    return {
      id: 'lead.shrine_bell_return',
      titleKey: 'The shrine bell',
      bodyKey:
        'You secured the shrine bell from Nib at the Goblin Market. Return it to Caldus at the Shrine of the Forgotten.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  if (!holding) return null;
  return {
    id: 'lead.shrine_bell_return',
    titleKey: 'The shrine bell',
    bodyKey:
      'You recovered the shrine bell. Return it to Caldus at the Shrine of the Forgotten before the Vault grows louder.',
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

function cryptRelicLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (flags.crypt_relic_claimed) {
    return {
      id: 'lead.crypt_relic',
      titleKey: 'Forgotten Crypt relic',
      bodyKey: 'You claimed the echo-touched relic and secured the shard from the sarcophagus.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  if (flags.echo_ward_complete && !flags.crypt_relic_claimed) {
    return null;
  }
  if (!flags.crypt_sarcophagus_inspected) return null;
  return {
    id: 'lead.crypt_relic',
    titleKey: 'Forgotten Crypt relic',
    bodyKey:
      'The sarcophagus yielded a lead. Investigate further in the Forgotten Crypt to secure the relic.',
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

const ECHO_WARNING_CHARM = 'echo warning charm';
const MUTED_BRASS_DUST = 'muted brass dust';

function echoPilgrimCharmLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.echo_ward_bound && !flags.echo_charm_shrine_blessing) {
    return null;
  }
  if (flags.mara_pilgrim_pier_tip) {
    return {
      id: 'lead.echo_pilgrim_chain',
      titleKey: 'Pilgrim warning chain',
      bodyKey:
        'Caldus blessed your Echo warning charm, the Soft Ledger opened its pilgrim door, and Mara named the quieter ferry chalk — the river still echoes that mercy.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  if (flags.soft_ledger_pilgrim_door || flags.echo_pilgrim_hush_used) {
    return {
      id: 'lead.echo_pilgrim_chain',
      titleKey: 'Pilgrim warning chain',
      bodyKey:
        'Your shrine blessing still rides the Soft Ledger hush-mark — ask Mara in the Sunken Corridor about the pilgrim pier ferry tip.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  if (flags.echo_charm_shrine_blessing) {
    return {
      id: 'lead.echo_pilgrim_chain',
      titleKey: 'Pilgrim warning charm',
      bodyKey:
        'Caldus sealed the Echo warning charm into a pilgrim blessing — carry the hush-sign to the Soft Ledger for a side door, not a potion discount.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  if (flags.echo_ward_bound && hasInventoryItem(character, ECHO_WARNING_CHARM)) {
    return {
      id: 'lead.echo_pilgrim_chain',
      titleKey: 'Echo warning charm',
      bodyKey:
        'You bound the Echo Ward with mercy — present the warning charm to Caldus at the shrine before the pilgrim road closes.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  return {
    id: 'lead.echo_pilgrim_chain',
    titleKey: 'Echo Ward bind',
    bodyKey:
      'You chose binding over silence — pilgrims may still hear a warning in the crypt brass unless you spend the charm at the shrine.',
    status: 'story',
    statusLabelKey: STATUS_LABEL.story,
  };
}

function echoMutedBrassLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (flags.echo_ward_bound || flags.echo_charm_shrine_blessing) {
    return null;
  }
  if (!flags.echo_ward_complete || (!flags.echo_ward_fought && !flags.echo_ward_silenced)) {
    return null;
  }

  const hasDust = hasInventoryItem(character, MUTED_BRASS_DUST);
  const dustSpent = Boolean(flags.muted_brass_dust_spent);
  const stealthReady = Boolean(flags.muted_brass_stealth_ready);

  if (flags.echo_ward_fought) {
    if (dustSpent || stealthReady) {
      return {
        id: 'lead.echo_muted_brass',
        titleKey: 'Muted brass crossing',
        bodyKey:
          'You broke the haunt in steel and spent the muted brass dust on one quiet crossing — market gossip still remembers the blade nick.',
        status: 'complete',
        statusLabelKey: STATUS_LABEL.complete,
      };
    }
    if (hasDust) {
      return {
        id: 'lead.echo_muted_brass',
        titleKey: 'Muted brass dust',
        bodyKey:
          'Steel ended the Echo Ward — the muted brass dust in your pack buys one Stealth advantage before the next watchful door.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.echo_muted_brass',
      titleKey: 'Echo Ward steel',
      bodyKey:
        'You gouged the haunt out in steel — pilgrims hear scavenger luck at market, not the warning hum bind would have left.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    };
  }

  if (dustSpent || stealthReady || !hasDust) {
    return {
      id: 'lead.echo_muted_brass',
      titleKey: 'Echo Ward silence',
      bodyKey:
        'You erased the crypt warning — muted brass dust carried the hush past bandit shadows when stealth had to stay mute.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  return {
    id: 'lead.echo_muted_brass',
    titleKey: 'Muted brass dust',
    bodyKey:
      'The haunt went mute — use muted brass dust from your pack before the next Stealth check that must not echo.',
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

function greenHandTollCleared(flags: Record<string, boolean>): boolean {
  return Boolean(
    flags.green_hand_toll_persuaded
      || flags.green_hand_toll_paid
      || flags.green_hand_toll_fought,
  );
}

function greenHandVexResolved(flags: Record<string, boolean>): boolean {
  return Boolean(
    flags.green_hand_vex_defeated
      || flags.green_hand_vex_bought_off
      || flags.green_hand_vex_persuaded
      || flags.green_hand_vex_exposed,
  );
}

function greenHandCampFalloutResolved(flags: Record<string, boolean>): boolean {
  return Boolean(
    flags.green_hand_camp_fallout_deal
      || flags.green_hand_camp_fallout_paid
      || flags.green_hand_camp_fallout_fought
      || flags.green_hand_camp_fallout_complete,
  );
}

function riverBrassScavengeResolved(flags: Record<string, boolean>): boolean {
  return Boolean(
    flags.river_brass_scavenge_deal
      || flags.river_brass_scavenge_paid
      || flags.river_brass_scavenge_fought
      || flags.river_brass_scavenge_complete,
  );
}

function greenHandBrassWarClosedBody(flags: Record<string, boolean>): string {
  if (flags.green_hand_lasting_quiet_favor) {
    return (
      'Caldus closed the Green Hand brass war and named you a quiet hand — '
      + 'Nib softens, the shrine bounty is paid, and the pilgrim draught is in your pack.'
    );
  }
  if (flags.green_hand_lasting_steel_heat) {
    return (
      'Caldus closed the Green Hand brass war after a steel-heavy road — '
      + 'camp heat and market wariness linger, but the false tolls are dead.'
    );
  }
  if (flags.green_hand_lasting_mixed_standing) {
    return (
      'Caldus closed the Green Hand brass war on a mixed ledger — '
      + 'quiet deals and steel both show in shrine standing and the bounty he paid.'
    );
  }
  return 'Caldus closed the Green Hand brass war — false tolls and shrine-brass smuggling end at the river.';
}

function echoWardShrineAftermathLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.green_hand_campaign_complete || !flags.echo_ward_complete) {
    return null;
  }
  if (flags.echo_ward_bound) {
    if (flags.echo_charm_shrine_blessing && flags.mara_pilgrim_pier_tip) {
      return {
        id: 'lead.echo_ward_shrine_aftermath',
        titleKey: 'Echo Ward bind',
        bodyKey:
          'You bound the haunt with mercy — Caldus sealed the warning charm, the Soft Ledger opened its pilgrim door, and Mara named the quieter ferry chalk.',
        status: 'complete',
        statusLabelKey: STATUS_LABEL.complete,
      };
    }
    if (
      flags.echo_charm_shrine_blessing
      && (flags.soft_ledger_pilgrim_door || flags.echo_pilgrim_hush_used)
    ) {
      return null;
    }
    if (flags.echo_charm_shrine_blessing) {
      return {
        id: 'lead.echo_ward_shrine_aftermath',
        titleKey: 'Echo Ward bind — shrine',
        bodyKey:
          'Caldus blessed your warning charm at the shrine — carry the pilgrim hush-sign to the Soft Ledger on Play when brass rumors run hot.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    if (hasInventoryItem(character, ECHO_WARNING_CHARM)) {
      return {
        id: 'lead.echo_ward_shrine_aftermath',
        titleKey: 'Echo Ward bind — shrine',
        bodyKey:
          'Binding left pilgrims a brass hum — at the Shrine of the Forgotten, present the Echo warning charm to Caldus on Play.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.echo_ward_shrine_aftermath',
      titleKey: 'Echo Ward bind',
      bodyKey:
        'You chose binding over silence — talk to Caldus at the shrine; the returned bell still carries the warning steel would have killed.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    };
  }
  if (flags.echo_ward_fought) {
    const dustSpent = Boolean(flags.muted_brass_dust_spent || flags.muted_brass_stealth_ready);
    const hasDust = hasInventoryItem(character, MUTED_BRASS_DUST);
    if (dustSpent) {
      return {
        id: 'lead.echo_ward_shrine_aftermath',
        titleKey: 'Echo Ward steel',
        bodyKey:
          'Steel ended the haunt in the crypt — you already spent muted brass dust on a quiet crossing; Caldus feels the missing warning at the shrine bell.',
        status: 'complete',
        statusLabelKey: STATUS_LABEL.complete,
      };
    }
    if (hasDust) {
      return {
        id: 'lead.echo_ward_shrine_aftermath',
        titleKey: 'Echo Ward steel — shrine',
        bodyKey:
          'Caldus heard you broke the Echo Ward in steel — return to the shrine altar, then spend muted brass dust before the next Stealth check that cannot echo.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.echo_ward_shrine_aftermath',
      titleKey: 'Echo Ward steel',
      bodyKey:
        'Steel gouged the haunt out — Caldus mourns the warning at the altar while Nib smells scavenger luck at market.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    };
  }
  if (flags.echo_ward_silenced) {
    const dustSpent = Boolean(flags.muted_brass_dust_spent || flags.muted_brass_stealth_ready);
    return {
      id: 'lead.echo_ward_shrine_aftermath',
      titleKey: 'Echo Ward silence — shrine',
      bodyKey: dustSpent
        ? 'You erased the crypt warning — Caldus keeps a hollow quiet at the shrine; muted brass dust already bought your hushed steps downstream.'
        : 'You silenced the haunt — Caldus will not pretend the missing warning costs nothing. Use muted brass dust before stealth must stay mute.',
      status: dustSpent ? 'complete' : 'actionable',
      statusLabelKey: dustSpent ? STATUS_LABEL.complete : STATUS_LABEL.actionable,
    };
  }
  return {
    id: 'lead.echo_ward_shrine_aftermath',
    titleKey: 'Echo Ward settled',
    bodyKey:
      'The crypt ward is answered — return to the Shrine of the Forgotten and talk to Caldus about how the bell\'s echo changed.',
    status: 'story',
    statusLabelKey: STATUS_LABEL.story,
  };
}

function echoWaterwayAftermathLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.green_hand_campaign_complete || !flags.echo_ward_complete) {
    return null;
  }
  if (flags.waterway_silt_heart_named) {
    return null;
  }
  return {
    id: 'lead.echo_waterway_silt',
    titleKey: 'River silt still turns',
    bodyKey:
      'The Echo Ward is answered — in the Sunken Corridor or Underground River, ask Mara about the deeper pulse where Green Hand brass still washes.',
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

function siltHeartRiverOpenLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.echo_ward_complete || !flags.waterway_silt_heart_named) {
    return null;
  }
  if (!flags.river_brass_scavenge_known || flags.river_brass_scavenge_complete) {
    return null;
  }
  const echoTail = flags.echo_ward_bound
    ? ' Bound crypt memory should soften words at the scavenger crate.'
    : flags.echo_ward_silenced
      ? ' Crypt silence makes talk harder — coin, seals, or steel may still move them.'
      : flags.echo_ward_fought
        ? ' Scavengers smell the steel that ended your Echo Ward.'
        : '';
  return {
    id: 'lead.silt_heart_river_open',
    titleKey: 'Silt-heart scavengers',
    bodyKey:
      'Mara named the pulse under the ferry stones — at the Underground River bargain once, pay scavengers off, recover seals for Caldus, or fight.'
      + echoTail,
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

function siltHeartEchoLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.echo_ward_complete || !flags.waterway_silt_heart_named) {
    return null;
  }
  if (!flags.river_brass_scavenge_complete) {
    return null;
  }
  if (flags.silt_heart_echo_settled && !flags.waterway_river_ledger_closed) {
    const bodyKey = flags.soft_ledger_silt_crossing_hush
      ? 'The silt-heart went quiet under your muted steps — Nib\'s Soft Ledger cut cooled, and his stall should shave a little heat off honest potions.'
      : flags.silt_heart_echo_memory
        ? 'Bound warning memory sealed the silt-heart — Caldus hears pilgrim bell hum at the ferry stones again.'
        : flags.silt_heart_echo_steel
          ? 'Steel ended the echo-touched remnant — the river foamed once, then still; market gossip still tastes of wet brass.'
          : flags.silt_heart_echo_quiet
            ? 'Crypt silence bought the crossing — the silt-heart matched your muted ward without waking kobold claws.'
            : 'The Underground River matched your Echo rite — the named pulse under the ferry stones is still.';
    return {
      id: 'lead.silt_heart_echo',
      titleKey: 'Silt-heart answered',
      bodyKey,
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  if (flags.silt_heart_echo_settled && flags.waterway_river_ledger_closed) {
    if (!flags.waterway_pilgrim_watch_complete) {
      return {
        id: 'lead.waterway_pilgrim_watch',
        titleKey: 'Pilgrim watch',
        bodyKey:
          'Caldus closed the river ledger — walk a quiet watch in the Sunken Corridor before Nib\'s fence rumor hardens at market.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    if (flags.waterway_market_gossip_sealed) {
      if (!flags.waterway_silt_breach_complete) {
        if (!flags.waterway_silt_breach_known) {
          return {
            id: 'lead.waterway_silt_breach_unnamed',
            titleKey: 'Ferry threat stirring',
            bodyKey:
              'Burning the gossip chalk woke claws under the ferry stones — ask Caldus what names itself in the silt.',
            status: 'actionable',
            statusLabelKey: STATUS_LABEL.actionable,
          };
        }
        if (!flags.waterway_silt_breach_scouted) {
          return {
            id: 'lead.waterway_silt_breach_scout',
            titleKey: 'Silt breach under the ferry',
            bodyKey:
              'Kobolds dug behind the rumor board — scout the tunnel at the Underground River before pilgrims cross blind.',
            status: 'actionable',
            statusLabelKey: STATUS_LABEL.actionable,
          };
        }
        return {
          id: 'lead.waterway_silt_breach_active',
          titleKey: 'Quell the silt breach',
          bodyKey:
            'The ferry chain hides a kobold nest — bargain, pay, hush with stealth, or fight; Mara\'s chalk map softens the read.',
          status: 'actionable',
          statusLabelKey: STATUS_LABEL.actionable,
        };
      }
      if (!flags.waterway_silt_breach_reported_caldus) {
        return {
          id: 'lead.waterway_breach_report',
          titleKey: 'Ferry breach closed',
          bodyKey:
            'The kobold nest sleeps under the chain — tell Caldus at the shrine how you quelled it so pilgrims stop buying claw rumors.',
          status: 'actionable',
          statusLabelKey: STATUS_LABEL.actionable,
        };
      }
      if (!flags.waterway_ferry_quiet_standing_acknowledged) {
        return {
          id: 'lead.waterway_ferry_watch',
          titleKey: 'Quiet ferry watch',
          bodyKey:
            'Stand one honest watch at the Underground River — your class reads the stones differently. Normal free text lets the narrator braid what you invent.',
          status: 'actionable',
          statusLabelKey: STATUS_LABEL.actionable,
        };
      }
      if (!flags.waterway_ferry_rumormonger_stung) {
        return {
          id: 'lead.waterway_ferry_rumormonger',
          titleKey: 'Ferry rumormonger',
          bodyKey:
            'Rogues at fifth rank weaponize the claw grease you memorized — sting the hawker behind Nib\'s fence before fake ferry fright taxes pilgrims again.',
          status: 'actionable',
          statusLabelKey: STATUS_LABEL.actionable,
        };
      }
      if (flags.waterway_brass_invent_scheme_done) {
        return {
          id: 'lead.waterway_brass_invent',
          titleKey: 'Brass chalk trail cased',
          bodyKey:
            'You mapped the runner cache behind Nib\'s fence — ask Mara what pilgrims still fear, search the river for brass buyers, or keep inventing schemes on Normal; travel chips stay honest.',
          status: 'complete',
          statusLabelKey: STATUS_LABEL.complete,
        };
      }
      return {
        id: 'lead.waterway_brass_invent_pending',
        titleKey: 'Invent your next move',
        bodyKey:
          'At the Goblin Market or shrine, describe inventing a scheme against the brass chalk smugglers — trace runners at Nib\'s fence or map a hush angle in free text. Normal resolves the skill check; Lite stays on chips.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    if (flags.waterway_fence_chalk_secured && !flags.waterway_market_gossip_sealed) {
      return {
        id: 'lead.waterway_gossip_chalk',
        titleKey: 'Wet brass chalk',
        bodyKey:
          'You hold proof that Nib still sold post-war rumors — bring the wet brass chalk scrap to Caldus at the shrine before runners copy it.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    if (!flags.waterway_market_fence_line_heard) {
      return {
        id: 'lead.waterway_ledger_closed',
        titleKey: 'River ledger closed',
        bodyKey:
          'Shrine brass stopped moving through the silt — hear what Nib\'s fence whispers now that smugglers lost the river.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    if (!flags.waterway_fence_chalk_secured) {
      return {
        id: 'lead.waterway_fence_chalk',
        titleKey: 'Fence-board rumor',
        bodyKey:
          'Nib named the loose board behind his stall — search it for wet brass chalk before pilgrim gossip hardens into fence tax.',
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.waterway_ledger_closed',
      titleKey: 'River ledger closed',
      bodyKey:
        'Shrine brass stopped moving through the silt — hear what Nib\'s fence whispers now that smugglers lost the river.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    };
  }
  const attuned = Boolean(flags.silt_heart_echo_attuned);
  const agitated = Boolean(flags.silt_heart_echo_agitated);
  const bodyKey = attuned
    ? agitated
      ? 'The silt-heart doubled when your first listen slipped — at the ferry stones answer with bound memory, muted brass, or steel before the remnant climbs.'
      : 'You caught the rhythm under the ferry stones — answer the echo-touched remnant with memory, a hushed step, or steel.'
    : flags.echo_ward_bound
      ? 'The crate is gone but the silt-heart churns — listen once to name the pulse, then bound warning memory or your Echo charm may calm it.'
      : flags.echo_ward_silenced
        ? 'The crate is gone but the silt-heart churns — listen to name the rhythm; then Stealth and muted brass dust can hush it without steel.'
        : flags.echo_ward_fought
          ? 'The crate is gone but brass foam gathers — listen to name the surge, or attack the echo-touched remnant rising from the mud.'
          : 'The crate is gone but the named pulse still turns — listen at the Underground River and study how your Echo rite changed the water.';
  return {
    id: 'lead.silt_heart_echo',
    titleKey: 'Silt-heart pulse',
    bodyKey,
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

function echoWardCampaignTransitionLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.green_hand_campaign_complete) {
    return null;
  }
  if (flags.echo_ward_complete) {
    return null;
  }
  if (flags.echo_ward_quest_accepted) {
    return {
      id: 'lead.echo_ward_journey',
      titleKey: 'Echo Ward charge',
      bodyKey:
        'You swore to face the Echo Ward — travel through the Sunken Corridor to the Forgotten Crypt, study the haunt, disarm its glyph, then bind or silence the echo (not another hush-gold beat).',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  if (flags.echo_ward_quest_offered) {
    return {
      id: 'lead.echo_ward_offer',
      titleKey: 'Echo Ward offer',
      bodyKey:
        'The returned bell hums wrong beneath the Forgotten Crypt. At the Shrine of the Forgotten, use Ask Caldus about the Echo Ward — magic and memory, not Green Hand coin.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }
  return {
    id: 'lead.green_hand_brass_war_closed',
    titleKey: 'Green Hand brass war',
    bodyKey: greenHandBrassWarClosedBody(flags),
    status: 'complete',
    statusLabelKey: STATUS_LABEL.complete,
  };
}

function greenHandBrassProofLead(character: Character, flags: Record<string, boolean>): ChronicleCard | null {
  if (!flags.green_hand_quest_accepted || flags.green_hand_campaign_complete) {
    return null;
  }

  const titleKey = 'Green Hand brass proof';

  if (flags.green_hand_coda_ready && !flags.green_hand_campaign_complete) {
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'Caldus has your river seals on record — return to the Shrine of the Forgotten to close the Green Hand brass war and hear what still hums wrong in the crypt.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.river_brass_scavenge_recovered && !flags.river_brass_scavenge_complete) {
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'You lifted silt-stained crate seals from the Underground River. Report them to Caldus at the Shrine of the Forgotten — shrine coin and the coda follow the proof.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (
    flags.river_brass_scavenge_known
    && !riverBrassScavengeResolved(flags)
    && !flags.river_brass_scavenge_recovered
  ) {
    const payGp = scenePayPriceGp(character, 'river.pay_scavengers');
    const gold = character.gold ?? 0;
    if (flags.river_brass_scavenge_deal_failed) {
      const bodyKey =
        payGp != null && gold < payGp
          ? `Scavengers already refused a bargain and your purse holds only ${gold} gp — recover seals for Caldus or draw steel; the ${payGp} gp payoff waits until you have coin.`
          : payGp != null
            ? `River scavengers already refused a bargain. Pay ${payGp} gp, recover seals for Caldus, or fight — words will not work again.`
            : 'River scavengers already refused a bargain. Recover seals for Caldus or fight — words will not work again.';
      return {
        id: 'lead.green_hand_brass_proof',
        titleKey,
        bodyKey,
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'Kobold scavengers guard Green Hand brass in the Underground River silt — bargain once, buy them off, recover shrine seals for Caldus, or fight.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.green_hand_camp_fallout_known && !greenHandCampFalloutResolved(flags)) {
    const payGp = scenePayPriceGp(character, 'bandit.fallout_pay');
    const gold = character.gold ?? 0;
    if (flags.green_hand_camp_fallout_deal_failed) {
      const bodyKey =
        payGp != null && gold < payGp
          ? `Bandit runners already refused a brass deal and your purse holds only ${gold} gp — fight at the camp or wait until you have ${payGp} gp heat gold.`
          : payGp != null
            ? `Bandit runners already refused a brass deal. Pay ${payGp} gp camp heat or fight — words will not work again.`
            : 'Bandit runners already refused a brass deal. Fight at the camp — words will not work again.';
      return {
        id: 'lead.green_hand_brass_proof',
        titleKey,
        bodyKey,
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'Green Hand collapse hit the Bandit Camp — cut a brass deal, pay heat gold, or fight before the river silt wakes.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.broken_moon_sera_exposed && !flags.broken_moon_wharf_complete) {
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'You copied the broken-moon crate seals at the pier. Caldus at the Shrine of the Forgotten needs them before camp runners price your silence.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.green_hand_vex_exposed && !flags.green_hand_adventure_complete) {
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'You copied Vex\'s north brass manifests. Return to the Shrine of the Forgotten and report to Caldus — standing, deals, and the wharf tip follow the proof.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (
    flags.green_hand_north_yard_known
    && !greenHandVexResolved(flags)
    && !flags.green_hand_adventure_complete
  ) {
    const hushGp = scenePayPriceGp(character, 'brass_yard.buy_hush');
    const gold = character.gold ?? 0;
    if (flags.green_hand_vex_persuade_failed) {
      const bodyKey =
        hushGp != null && gold < hushGp
          ? `Vex already refused persuasion and your purse holds only ${gold} gp — investigate the north brass manifests or draw steel; the ${hushGp} gp hush waits until you have coin.`
          : hushGp != null
            ? `Vex already refused persuasion at the North Brass Yard. Pay ${hushGp} gp hush, investigate the manifests, or fight — words will not work again.`
            : 'Vex already refused persuasion at the North Brass Yard. Investigate the manifests or fight — words will not work again.';
      return {
        id: 'lead.green_hand_brass_proof',
        titleKey,
        bodyKey,
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'Vex still hides north brass manifests behind stacked bells. Investigate again, pay his hush gold, talk him down, or break his enforcers — then take proof to Caldus at the shrine.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.green_hand_adventure_complete && !flags.broken_moon_wharf_complete) {
    const hushGp = scenePayPriceGp(character, 'wharf.buy_hush');
    const gold = character.gold ?? 0;
    if (flags.broken_moon_sera_persuade_failed) {
      const bodyKey =
        hushGp != null && gold < hushGp
          ? `Sera already refused persuasion and your purse holds only ${gold} gp — investigate the crate seals or draw steel; the ${hushGp} gp hush waits until you have coin.`
          : hushGp != null
            ? `Sera already refused persuasion at the pier. Pay ${hushGp} gp crate hush, investigate the seals, or fight — words will not work again.`
            : 'Sera already refused persuasion at the pier. Investigate the crate seals or fight — words will not work again.';
      return {
        id: 'lead.green_hand_brass_proof',
        titleKey,
        bodyKey,
        status: 'actionable',
        statusLabelKey: STATUS_LABEL.actionable,
      };
    }
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'The Broken Moon Wharf holds Green Hand crate seals under Sera\'s pier mark. Investigate the seals, negotiate, pay hush, or fight — Caldus wants that proof next.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (flags.green_hand_quest_complete && !flags.green_hand_adventure_complete) {
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey:
        'The Moonbroken toll is quiet but the courier and Soft Ledger still name the north brass yard. Read the ledger cut, then break Vex\'s racket with proof or a deal.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  if (!greenHandTollCleared(flags) && !flags.green_hand_quest_complete) {
    const gold = character.gold ?? 0;
    const tollGp = scenePayPriceGp(character, 'landing.pay_toll');
    const bodyKey = flags.green_hand_toll_persuade_failed
      ? tollGp != null && gold < tollGp
        ? `Rell already refused persuasion and your purse holds only ${gold} gp — cut the false toll rope with steel; the ${tollGp} gp buy-in waits until you have coin.`
        : tollGp != null
          ? `Rell already refused persuasion at Moonbroken Landing. Pay the ${tollGp} gp toll or cut the false toll rope with steel — words will not work again.`
          : 'Rell already refused persuasion at Moonbroken Landing. Pay the toll or cut the false toll rope with steel — words will not work again.'
      : flags.moonbroken_landing_surveyed
        ? tollGp != null
          ? `Rell holds a false Green Hand toll at Moonbroken Landing. Persuade him once, pay ${tollGp} gp, or cut the rope to open the courier trail.`
          : 'Rell holds a false Green Hand toll at Moonbroken Landing. Persuade him once, pay the toll, or cut the rope to open the courier trail.'
        : 'Caldus sent you toward Moonbroken Landing — survey the pier for Rell\'s false toll before the Green Hand courier slips away.';
    return {
      id: 'lead.green_hand_brass_proof',
      titleKey,
      bodyKey,
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    };
  }

  return null;
}

function vaultPrisonerLead(flags: Record<string, boolean>): ChronicleCard | null {
  if (flags.mc_freed_prisoner) {
    return {
      id: 'lead.vault_prisoner',
      titleKey: 'Vault prisoner',
      bodyKey: 'You freed the chained scribe in the Vault of Echoes.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  if (flags.mc_abandoned_prisoner) {
    return {
      id: 'lead.vault_prisoner',
      titleKey: 'Vault prisoner',
      bodyKey: 'You left the chained figure in the Vault of Echoes.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    };
  }
  if (!flags.mc_captive_seen) return null;
  return {
    id: 'lead.vault_prisoner',
    titleKey: 'Vault prisoner',
    bodyKey:
      'A hooded prisoner is chained in the Vault of Echoes. Free them or move on — the choice is still open at the vault.',
    status: 'actionable',
    statusLabelKey: STATUS_LABEL.actionable,
  };
}

export function optionalLeads(character: Character): ChronicleCard[] {
  const flags = character.quest_flags ?? {};
  const cards = [
    shrineBellReturnLead(character, flags),
    banditEvidenceLead(character, flags),
    greenHandBrassProofLead(character, flags),
    echoWardCampaignTransitionLead(flags),
    echoWardShrineAftermathLead(character, flags),
    echoPilgrimCharmLead(character, flags),
    echoMutedBrassLead(character, flags),
    echoWaterwayAftermathLead(flags),
    siltHeartRiverOpenLead(flags),
    siltHeartEchoLead(flags),
    cryptRelicLead(flags),
    vaultPrisonerLead(flags),
  ].filter((card): card is ChronicleCard => Boolean(card));
  return cards;
}

export function bellWardenPreparations(character: Character): ChronicleCard[] {
  const flags = character.quest_flags ?? {};
  const onVaultPath = Boolean(
    flags.bell_quest_complete && (flags.vault_hint_given || flags.vault_unlocked || flags.vault_briefed_bandits),
  );
  if (!onVaultPath && !flags.chapter_one_complete) {
    return [];
  }

  const cards: ChronicleCard[] = [];

  if (
    flags.vault_unlocked
    && !flags.chapter_one_complete
    && !flags.vault_first_descent_story_awarded
  ) {
    const atVault = character.location === 'The Vault of Echoes';
    cards.push({
      id: 'prep.vault_route',
      titleKey: 'Vault of Echoes',
      bodyKey: atVault
        ? 'You are inside Caldus’s vault — search for optional prep, then reach level 3 before the Bell Warden’s Pit.'
        : 'Caldus unsealed the route from the shrine. On Play, use the Travel chip to descend into the Vault of Echoes — explore for optional prep before you face the Bell Warden at level 3.',
      status: atVault ? 'complete' : 'actionable',
      statusLabelKey: atVault ? STATUS_LABEL.complete : STATUS_LABEL.actionable,
    });
  }

  if (flags.vault_briefed_bandits) {
    if (flags.vault_briefed_bandits_spent) {
      cards.push({
        id: 'prep.caldus_ledger',
        titleKey: 'Caldus and the bandit ledger',
        bodyKey:
          'You used Caldus’s Bell Chorus coaching — the first Wisdom save against the chorus was at DC 11 instead of 13.',
        status: 'consumed',
        statusLabelKey: STATUS_LABEL.consumed,
      });
    } else {
      cards.push({
        id: 'prep.caldus_ledger',
        titleKey: 'Caldus and the bandit ledger',
        bodyKey:
          'Bell Chorus preparation — the first Wisdom save DC is reduced from 13 to 11 (one use during the Bell Warden fight).',
        status: 'complete',
        statusLabelKey: STATUS_LABEL.complete,
      });
    }
  } else if (flags.nib_ledger_traded_for_bell) {
    cards.push({
      id: 'prep.caldus_ledger',
      titleKey: 'Caldus and the bandit ledger',
      bodyKey:
        'You traded the ledger to Nib for the bell — Bell Chorus coaching from those pages is no longer available.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    });
  } else if (caldusLedgerPrepEligible(character) && hasInventoryItem(character, SHRINE_LEDGER)) {
    cards.push({
      id: 'prep.caldus_ledger',
      titleKey: 'Caldus and the bandit ledger',
      bodyKey:
        'Show Caldus the bandit ledger at the Shrine — he may reveal how to resist the Bell Chorus more easily.',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    });
  }

  if (flags.warden_bell_weakness) {
    if (flags.warden_bell_weakness_spent) {
      cards.push({
        id: 'prep.echo_shard',
        titleKey: 'Echo shard insight',
        bodyKey:
          'You spent the shard’s insight — your first attack against the Bell Warden already had advantage.',
        status: 'consumed',
        statusLabelKey: STATUS_LABEL.consumed,
      });
    } else {
      cards.push({
        id: 'prep.echo_shard',
        titleKey: 'Echo shard insight',
        bodyKey:
          'The consumed shard mapped a flaw in the Warden’s bells — your first attack against the Bell Warden has advantage.',
        status: 'complete',
        statusLabelKey: STATUS_LABEL.complete,
      });
    }
  } else if (hasInventoryItem(character, ECHO_SHARD)) {
    cards.push({
      id: 'prep.echo_shard',
      titleKey: 'Echo shard',
      bodyKey:
        'At the Vault of Echoes, use the echo shard once to reveal the Bell Warden’s bell weakness (the shard is consumed).',
      status: 'actionable',
      statusLabelKey: STATUS_LABEL.actionable,
    });
  }

  if (flags.mc_freed_prisoner) {
    cards.push({
      id: 'prep.freed_prisoner',
      titleKey: 'Freed vault scribe',
      bodyKey:
        'The scribe you freed still echoes through the vault — a one-time opening that interferes with the Bell Warden’s reaction in round one.',
      status: 'complete',
      statusLabelKey: STATUS_LABEL.complete,
    });
  }

  if (flags.mc_abandoned_prisoner) {
    cards.push({
      id: 'prep.abandoned_prisoner',
      titleKey: 'Abandoned prisoner',
      bodyKey:
        'Guilt over the chained prisoner sharpens Vault hazards — Wisdom saves there are 2 harder (DC +2) where the falling stones trap applies.',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    });
  }

  if (flags.sage_vault_toll_lore) {
    cards.push({
      id: 'prep.sage_lore',
      titleKey: 'Sage research',
      bodyKey:
        'You know what to watch for when the Bell Chorus rings — story knowledge that helps you brace mentally (it does not change save DCs on its own).',
      status: 'story',
      statusLabelKey: STATUS_LABEL.story,
    });
  }

  return cards;
}

export function inventoryAdventureCallout(character: Character, itemLabel: string): string | null {
  const flags = character.quest_flags ?? {};
  const key = itemLabel.toLowerCase();

  if (key === SHRINE_BELL) {
    if (flags.bell_quest_complete) {
      return 'The shrine bell is home with Caldus — the Vault of Echoes is the path that remains.';
    }
    if (flags.bell_acquired || flags.bell_found) {
      return (
        'You recovered the shrine bell. Return it to Caldus at the Shrine of the Forgotten before the Vault grows louder.'
      );
    }
    return 'A stolen shrine bell. Caldus at the Shrine of the Forgotten will reward its return.';
  }

  if (key === SHRINE_LEDGER) {
    if (!flags.bandit_shrine_evidence) return null;
    const parts: string[] = [
      'Evidence of stolen shrine goods carried from the bandit camp.',
    ];
    const nib = nibBargainOutcomeForCharacter(character);
    if (nib === 'none') {
      parts.push('You can confront Nib with it at the Goblin Market.');
    } else if (nib === 'discount_available') {
      parts.push('Nib still owes your one-time potion discount; the ledger remains yours.');
    } else if (nib === 'discount_consumed') {
      parts.push('Nib honored your discount; the ledger is still valid evidence.');
    } else if (nib === 'gold') {
      parts.push('Nib paid you gold, but the ledger still documents the theft.');
    } else if (nib === 'traded_for_bell') {
      parts.push('You traded this ledger to Nib for the shrine bell — Caldus cannot study it for Bell Chorus prep.');
    }
    if (caldusLedgerPrepEligible(character) && !flags.vault_briefed_bandits && nib !== 'traded_for_bell') {
      parts.push('You can also present it to Caldus at the Shrine for Bell Chorus insight.');
    }
    return parts.join(' ');
  }

  if (key === ECHO_SHARD) {
    if (flags.warden_bell_weakness) {
      return null;
    }
    return (
      'Has a special use in the Vault of Echoes — resonate with the bells once to reveal the Bell Warden’s weakness (consumes the shard).'
    );
  }

  return null;
}