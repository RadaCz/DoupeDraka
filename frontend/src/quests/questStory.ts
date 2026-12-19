import type { JournalEvent } from '../types';
import { classifyJournalCategory, type JournalCategory } from '../journalCategories';
import type { QuestStep } from '../questProgress';

const LEARNED_MILESTONES: Array<{ flag: string; messageKey: string }> = [
  { flag: 'bell_quest_accepted', messageKey: 'Caldus told you the shrine bell was stolen — the Vault of Echoes grows louder every night.' },
  { flag: 'bell_acquired', messageKey: 'You secured the shrine bell from Nib at the Goblin Market.' },
  { flag: 'bell_found', messageKey: 'You found a lead on the stolen shrine bell.' },
  { flag: 'bell_quest_complete', messageKey: 'You returned the bell to Caldus; the shrine falls quiet again.' },
  { flag: 'vault_hint_given', messageKey: 'Caldus revealed the path to the Vault of Echoes beneath the cellar.' },
  { flag: 'vault_unlocked', messageKey: 'The sealed route to the Vault of Echoes is open.' },
  { flag: 'chapter_one_complete', messageKey: 'You defeated the Bell Warden and ended the echo-threat for now.' },
  { flag: 'caldus_warden_victory_reported', messageKey: 'Caldus heard how the Warden fell — and named the Green Hand tolls at the Moonbroken Landing.' },
  { flag: 'green_hand_quest_accepted', messageKey: 'You took Caldus\'s charge to silence the false Green Hand tolls.' },
  { flag: 'green_hand_quest_complete', messageKey: 'The Moonbroken Landing no longer rings for the Green Hand.' },
  { flag: 'green_hand_vex_exposed', messageKey: 'You copied Vex\'s north brass manifests — Caldus can break the yard racket when you report at the shrine.' },
  { flag: 'green_hand_adventure_complete', messageKey: 'Vex\'s north brass yard went quiet — the ledger scrap named the Broken Moon Wharf.' },
  { flag: 'broken_moon_sera_exposed', messageKey: 'You lifted broken-moon crate seals at the pier — Caldus needs them before camp heat spikes.' },
  { flag: 'broken_moon_wharf_complete', messageKey: 'Sera\'s last Green Hand crate at the pier is settled.' },
  { flag: 'river_brass_scavenge_recovered', messageKey: 'River silt yielded shrine-marked seals — one Caldus report closes the last brass ledger.' },
  { flag: 'green_hand_campaign_complete', messageKey: 'Caldus closed the Green Hand brass war — the shrine names a different threat in the crypt.' },
  { flag: 'echo_ward_quest_accepted', messageKey: 'You swore to face the Echo Ward beneath the Forgotten Crypt.' },
  { flag: 'echo_ward_complete', messageKey: 'The Echo Ward no longer hunts the returned bell\'s resonance.' },
  { flag: 'echo_ward_bound', messageKey: 'You bound the Echo Ward with mercy — pilgrims may still hear a warning in the brass hum.' },
  { flag: 'echo_ward_fought', messageKey: 'You broke the Echo Ward haunt in steel — muted brass dust was all that warning left in your pack.' },
  { flag: 'echo_ward_silenced', messageKey: 'You silenced the Echo Ward and erased its warning — muted brass dust is the lasting hush.' },
  { flag: 'echo_charm_shrine_blessing', messageKey: 'Caldus sealed your Echo warning charm into a pilgrim blessing at the shrine.' },
  { flag: 'soft_ledger_pilgrim_door', messageKey: 'The Soft Ledger opened a pilgrim side door for Caldus\'s hush-sign — a path, not a price cut.' },
  { flag: 'mara_pilgrim_pier_tip', messageKey: 'Mara named the quieter chalk ferry approach when Green Hand brass still whispers at the river.' },
];

export function questLearnedFromFlags(flags: Record<string, boolean> = {}): string[] {
  return LEARNED_MILESTONES.filter(item => Boolean(flags[item.flag])).map(item => item.messageKey);
}

export function questStakesMessage(flags: Record<string, boolean> = {}): string {
  if (flags.mara_pilgrim_pier_tip && flags.echo_charm_shrine_blessing) {
    return 'Your pilgrim warning chain is complete — shrine blessing, Soft Ledger hush, and Mara\'s ferry chalk still ride the river.';
  }
  if (flags.echo_charm_shrine_blessing && !flags.soft_ledger_pilgrim_door) {
    return 'Carry Caldus\'s pilgrim hush-sign to the Soft Ledger — the side door opens paths, not potion discounts.';
  }
  if (flags.echo_ward_bound && !flags.echo_charm_shrine_blessing) {
    return 'Present the Echo warning charm to Caldus — binding left pilgrims a hum that shrine mercy can still shape.';
  }
  if (flags.echo_ward_fought) {
    if (flags.muted_brass_dust_spent || flags.muted_brass_stealth_ready) {
      return 'Steel settled the haunt — you already spent muted brass dust on a quiet crossing.';
    }
    return 'Steel ended the crypt haunt — muted brass dust in your pack still buys one Stealth advantage.';
  }
  if (flags.echo_ward_silenced) {
    if (flags.muted_brass_dust_spent || flags.muted_brass_stealth_ready) {
      return 'The crypt went mute and the dust is spent — bandit shadows already met your hushed steps.';
    }
    return 'The crypt warning is gone — use muted brass dust before the next Stealth beat that cannot echo.';
  }
  if (flags.echo_ward_complete && flags.echo_ward_bound && !flags.echo_charm_shrine_blessing) {
    return 'The Echo Ward is bound — present the warning charm to Caldus at the shrine before the pilgrim road closes.';
  }
  if (flags.echo_ward_complete && flags.echo_ward_fought) {
    if (flags.muted_brass_dust_spent || flags.muted_brass_stealth_ready) {
      return 'Steel settled the Echo Ward — Caldus mourns the missing warning at the shrine bell.';
    }
    return 'Steel ended the Echo Ward — Caldus waits at the shrine while muted brass dust still buys one quiet crossing.';
  }
  if (flags.echo_ward_complete && flags.echo_ward_silenced) {
    return 'The Echo Ward went mute in the crypt — Caldus keeps a hollow quiet at the shrine that steel or binding would have spared.';
  }
  if (flags.echo_ward_complete) {
    return 'The crypt ward is settled — talk to Caldus at the Shrine of the Forgotten about how the bell\'s echo changed.';
  }
  if (flags.echo_ward_quest_accepted) {
    return 'The Echo Ward waits in the Forgotten Crypt — study it, disarm the glyph, then choose bind or silence.';
  }
  if (flags.green_hand_campaign_complete && flags.echo_ward_quest_offered && !flags.echo_ward_quest_accepted) {
    return 'Caldus names the Echo Ward — ask him at the shrine, then descend to the Forgotten Crypt.';
  }
  if (flags.green_hand_coda_ready && !flags.green_hand_campaign_complete) {
    return 'The brass road ends at the river — Caldus at the shrine will judge how you walked it.';
  }
  if (flags.river_brass_scavenge_known && !flags.river_brass_scavenge_complete) {
    return 'Green Hand brass still washes the Underground River — bargain, pay, or fight the scavengers.';
  }
  if (flags.green_hand_camp_fallout_known && !flags.green_hand_camp_fallout_complete) {
    return 'Bandit runners want their cut of the Green Hand brass that used to cross their camp.';
  }
  if (flags.broken_moon_wharf_known && !flags.broken_moon_wharf_complete) {
    return 'The Broken Moon Wharf holds the last shrine-brass crate — negotiate with Sera or cut the pier fight short.';
  }
  if (flags.green_hand_adventure_complete && !flags.broken_moon_wharf_complete) {
    return 'Soft Ledger scrap names the Broken Moon Wharf — the pier is the next brass knot.';
  }
  if (flags.green_hand_quest_complete && !flags.green_hand_adventure_complete) {
    return 'The toll is quiet but the courier and north yard still move stolen shrine metal.';
  }
  if (flags.green_hand_quest_complete) {
    return 'The false toll is quiet — follow the courier, ledger, and yard before the wharf.';
  }
  if (flags.green_hand_quest_accepted) {
    return 'False Green Hand tolls still ring at the Moonbroken Landing — persuade, pay, or cut the rope.';
  }
  if (flags.caldus_warden_victory_reported) {
    return 'Caldus named the next road — ask him about the Green Hand tolls, then travel past the Goblin Market.';
  }
  if (flags.chapter_one_complete) {
    return 'The cellar can breathe again — tell Caldus the Warden fell, then the campaign continues.';
  }
  if (!flags.bell_quest_accepted) {
    return 'Someone below the shrine needs answers before the echoes spill into the village.';
  }
  if (!flags.bell_quest_complete) {
    return 'Without the bell, Caldus cannot quiet the Vault — and the echoes will spread.';
  }
  if (!flags.vault_hint_given && !flags.vault_unlocked) {
    return 'The bell is home, but Caldus still owes you the truth about what lies beneath.';
  }
  return 'The Vault of Echoes must be silenced at its source — the Bell Warden waits below.';
}

export function questJournalSnippets(
  events: JournalEvent[],
  categories: JournalCategory[] = ['quest', 'talk', 'discover', 'rewards'],
  limit = 4,
): JournalEvent[] {
  const picked: JournalEvent[] = [];
  for (let i = events.length - 1; i >= 0 && picked.length < limit; i -= 1) {
    const event = events[i];
    const category = classifyJournalCategory(event);
    if (categories.includes(category)) {
      picked.unshift(event);
    }
  }
  return picked;
}

export function questObjectiveWhy(active: QuestStep | null, flags: Record<string, boolean> = {}): string {
  if (!active) return '';
  switch (active.id) {
    case 'bell_quest_accepted':
      if (flags.bell_quest_accepted) {
        return 'Caldus trusts you to recover sacred metal before the echoes worsen.';
      }
      if (/reached the shrine/i.test(active.hint) || /^Ask about the stolen/i.test(active.label)) {
        return 'The shrine is where you learn who took the bell.';
      }
      if (/behind you/i.test(active.hint)) {
        return 'The trail leaves the cellar. The shrine is the next place to ask.';
      }
      return 'Learn who stole the bell and who in the cellar can point you forward.';
    case 'bell_acquired':
      return 'Nib trades in secrets as much as goods — the bell is the proof Caldus needs.';
    case 'bell_quest_complete':
      return 'Returning the bell restores the shrine and unlocks Caldus’s next counsel.';
    case 'vault_hint_given':
      return 'Only Caldus knows how to reach the Vault once the bell rings true again.';
    case 'chapter_one_complete':
      return 'The Bell Warden feeds on stolen sound — leave it undefeated and the depths stay hungry.';
    default:
      return '';
  }
}
