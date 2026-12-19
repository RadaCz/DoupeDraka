import type { Locale } from '../i18n';
import { backgroundFeatureAvailable, backgroundFeatureFor } from '../character/backgroundFeatures';
import { latestStoryBeatForOverview } from '../journal/journalPresentation';
import type { Character, JournalEvent, LocationReference, NibShopOffer } from '../types';
import { npcTalkActionHintFromScene, npcTalkChipFromSceneHint } from './npcTalkFromScene';
import {
  playChipRowsFromScenePackage,
  scenePackageForCharacter,
} from './scenePackage';
import { BELL_WARDEN_MIN_LEVEL, firstHopToward, routeOpen } from '../chapterOneMap';
import {
  chapterOneQuestProgress,
  greenHandEchoTransitionCoaching,
  questObjectiveSource,
  visibleQuestTimelineForCharacter,
} from '../questProgress';
import { displayInventoryLabel, presentEngineEventLine } from '../i18n/gameDisplay';
import { isExploreDiceChip } from './exploreDice';
import { scenePayAffordable, scenePayPriceGp } from './scenePayAfford';

const SHRINE_OF_THE_FORGOTTEN = 'The Shrine of the Forgotten';
const SUNKEN_CORRIDOR = 'The Sunken Corridor';
const GOBLIN_MARKET = 'The Goblin Market';

function siltMarketHushPending(flags: Record<string, boolean>): boolean {
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.silt_heart_echo_settled
    && flags.waterway_river_ledger_closed
    && flags.soft_ledger_silt_crossing_hush
    && !flags.soft_ledger_silt_market_hush_collected,
  );
}

/** Post–rumormonger sting: one-shot brass invent casing at market or shrine. */
export function waterwayBrassInventSchemePending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.silt_heart_echo_settled
    && flags.waterway_market_gossip_sealed
    && flags.waterway_silt_breach_complete
    && flags.waterway_ferry_quiet_standing_acknowledged
    && flags.waterway_ferry_rumormonger_stung
    && !flags.waterway_brass_invent_scheme_done,
  );
}

/** Silt-heart settled — Caldus must close the river ledger before fence-line / hush beats. */
export function waterwaySiltHeartReportPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.silt_heart_echo_settled
    && !flags.waterway_river_ledger_closed,
  );
}

/** Caldus named the corridor pilgrim watch — Survival patrol is the honest next beat. */
export function waterwayPilgrimWatchPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.silt_heart_echo_settled
    && flags.waterway_river_ledger_closed
    && flags.waterway_pilgrim_watch_named
    && !flags.waterway_pilgrim_watch_complete,
  );
}

/** Gossip sealed at Caldus — breach scout at the Underground River is next. */
export function waterwaySiltBreachScoutPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.waterway_market_gossip_sealed
    && flags.waterway_silt_breach_known
    && !flags.waterway_silt_breach_scouted,
  );
}

/** Wet chalk recovered — Caldus must seal market gossip before the ferry arc. */
export function waterwayGossipSealPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.waterway_fence_chalk_secured
    && !flags.waterway_market_gossip_sealed,
  );
}

/** Post–pilgrim watch: Nib's fence-line gossip is the honest next beat at market. */
export function waterwayFenceLinePending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(
    flags.green_hand_campaign_complete
    && flags.echo_ward_complete
    && flags.silt_heart_echo_settled
    && flags.waterway_river_ledger_closed
    && flags.waterway_pilgrim_watch_complete
    && !flags.waterway_market_fence_line_heard
    && !siltMarketHushPending(flags),
  );
}

/** Soft Ledger hush spent — Mara pier tip is the honest next beat. */
export function echoPilgrimPierPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  return Boolean(flags.soft_ledger_pilgrim_door && !flags.mara_pilgrim_pier_tip);
}

/** Post–Echo bind: Mara names the silt-heart (after hush/pier beats when those applied). */
export function echoDeeperPulseNamingPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  if (
    !flags.green_hand_campaign_complete
    || !flags.echo_ward_complete
    || flags.waterway_silt_heart_named
  ) {
    return false;
  }
  if (echoCharmPresentationPending(character) || echoPilgrimPierPending(character)) {
    return false;
  }
  if (
    flags.echo_charm_shrine_blessing
    && !flags.echo_pilgrim_hush_used
    && !flags.soft_ledger_pilgrim_door
  ) {
    return false;
  }
  return true;
}

/** Bind payoff: warning charm still in pack and not yet presented at the shrine. */
export function echoCharmPresentationPending(character: Character): boolean {
  const flags = character.quest_flags ?? {};
  if (!flags.echo_ward_complete || !flags.echo_ward_bound || flags.echo_charm_shrine_blessing) {
    return false;
  }
  return (character.inventory ?? []).some(item =>
    String(item).toLowerCase().includes('echo warning charm'),
  );
}

/** Mirrors `SAFE_LONG_REST_LOCATIONS` in `app/engine/economy_balance.py`. */
export const SAFE_LONG_REST_LOCATIONS = new Set([
  'The Whispering Cellar',
  'The Shrine of the Forgotten',
  'The Goblin Market',
]);

/** Mirrors `SHORT_REST_FLAG` in `app/engine/economy_balance.py`. */
export const SHORT_REST_FLAG = 'short_rest_since_shelter';

export function longRestChipAllowed(location: string): boolean {
  return SAFE_LONG_REST_LOCATIONS.has(location);
}

export function shortRestChipAllowed(character: Character): boolean {
  if (character.in_combat) return false;
  if (character.hp <= 0 || character.hp >= character.max_hp) return false;
  return !Boolean(character.quest_flags?.[SHORT_REST_FLAG]);
}

export interface SuggestedAction {
  label: string;
  action: string;
  /** Player-facing gp line from engine ``nib_shop_offers`` (not client literals). */
  priceGp?: number;
  afford?: boolean;
}

export interface QuickAction {
  id: string;
  label: string;
  description: string;
  glyph: string;
  action?: string;
  mode: 'submit' | 'map' | 'custom' | 'spells' | 'prefill' | 'focus';
}

/** Engine-backed NPC dialogue for the current location and quest flags only. */
/** Labels Nib will buy back — mirrors `app/engine/shop.SELL_BACK_LISTINGS` + potion. */
const NIB_SELL_INVENTORY_LABELS = [
  'healing potion',
  'shortsword',
  'longsword',
  'rapier',
  'mace',
  'dagger',
  'longbow',
  'shortbow',
  'light crossbow',
  'heavy crossbow',
  'javelin',
  'spear',
  'handaxe',
  'quarterstaff',
  'leather armor',
  'studded leather',
  'scale mail',
  'chain mail',
  'shield',
] as const;

function marketChipLabelForOffer(
  offer: NibShopOffer,
  t: (value: string) => string,
  locale: Locale,
): string {
  const name = displayInventoryLabel(offer.display_name, locale);
  if (offer.kind === 'buy') {
    if (offer.listing_key === 'healing_potion') {
      return t('Buy healing potion');
    }
    return `${t('Buy')} ${name}`;
  }
  if (offer.listing_key === 'healing_potion') {
    return t('Sell healing potion');
  }
  return `${t('Sell')} ${name}`;
}

/** Nib stall buy/sell chips — engine verbs and gp from ``character.nib_shop_offers``. */
export function resolveMarketShopChips(
  character: Character,
  t: (value: string) => string,
  locale: Locale = 'en',
): SuggestedAction[] {
  if (character.in_combat || character.location !== 'The Goblin Market') return [];
  const offers = character.nib_shop_offers;
  if (offers?.length) {
    return offers.map(offer => ({
      label: marketChipLabelForOffer(offer, t, locale),
      action: offer.action,
      priceGp: offer.price_gp,
      afford: offer.afford,
    }));
  }
  const chips: SuggestedAction[] = [
    { label: t('Buy healing potion'), action: 'buy healing potion' },
  ];
  const inv = (character.inventory ?? []).map(item => item.toLowerCase().trim());
  for (const label of NIB_SELL_INVENTORY_LABELS) {
    if (!inv.includes(label)) continue;
    const sellLabel = label === 'healing potion'
      ? t('Sell healing potion')
      : `${t('Sell')} ${displayInventoryLabel(label, locale)}`;
    chips.push({ label: sellLabel, action: `sell ${label}` });
  }
  return chips;
}

export function resolveNpcTalkAction(
  character: Character,
  t: (value: string) => string,
): SuggestedAction | null {
  const hint = npcTalkActionHintFromScene(character);
  if (!hint) return null;
  const chip = npcTalkChipFromSceneHint(character, hint, t);
  return { label: chip.label, action: chip.action };
}

export { BELL_WARDEN_MIN_LEVEL };

/** Single i18n source string for the Bell Warden level gate (Quests, map, coaching strip). */
export const BELL_WARDEN_LEVEL_GATE_NOTICE =
  'The Bell Warden requires at least level {minLevel}. You are level {level}. Gain experience through fights and exploration before you challenge the boss in the pit.';

export function formatBellWardenLevelGateNotice(
  level: number,
  t: (value: string) => string,
): string {
  return t(BELL_WARDEN_LEVEL_GATE_NOTICE)
    .replace(/\{minLevel\}/g, String(BELL_WARDEN_MIN_LEVEL))
    .replace(/\{level\}/g, String(level));
}

/** Background feature chip when location and chapter flags allow a one-time use. */
export function resolveBackgroundFeatureChip(
  character: Character,
  t: (value: string) => string,
): SuggestedAction | null {
  const spec = backgroundFeatureFor(character);
  if (!spec || !backgroundFeatureAvailable(character, spec)) return null;
  return { label: t(spec.chipLabelKey), action: spec.chipAction };
}

/** Prefer a proficient crypt-study skill when Investigation is not trained. */
export function preferredCryptRelicStudyAction(character: Character): string {
  const skills = new Set(character.skill_proficiencies ?? []);
  if (skills.has('Investigation')) return 'investigate the relic';
  if (skills.has('History')) return "recall the relic's history";
  if (skills.has('Arcana')) return "study the relic's arcane wards";
  if (skills.has('Religion')) return "study the relic's burial ritual";
  return 'investigate the relic';
}

/** Forgotten Crypt relic chain (inspect → History/Investigation/Arcana/Religion). */
export function resolveCryptRelicChips(
  character: Character,
  t: (value: string) => string,
): SuggestedAction[] {
  const quests = character.quest_flags ?? {};
  if (
    character.location !== 'The Forgotten Crypt'
    || quests.crypt_relic_claimed
    || quests.echo_ward_complete
  ) {
    return [];
  }
  const chips: SuggestedAction[] = [];
  if (!quests.crypt_sarcophagus_inspected) {
    chips.push({
      label: t('Inspect the sarcophagus'),
      action: 'inspect the cracked sarcophagus',
    });
  } else {
    chips.push({
      label: t('Study the echo relic'),
      action: preferredCryptRelicStudyAction(character),
    });
  }
  return chips;
}

/** Prefer a proficient camp social skill when Deception is untrained. */
export function preferredBanditSocialAction(character: Character): string {
  const skills = new Set(character.skill_proficiencies ?? []);
  if (skills.has('Deception')) return 'bluff the bandit captain';
  if (skills.has('Intimidation')) return 'intimidate the bandit captain';
  if (skills.has('Persuasion')) return 'persuade the bandit captain';
  return 'bluff the bandit captain';
}

/** Optional Bandit Camp skill challenges (engine `skill_challenges.py`). */
export function resolveBanditCampChips(
  character: Character,
  t: (value: string) => string,
): SuggestedAction[] {
  const quests = character.quest_flags ?? {};
  if (character.location !== 'The Bandit Camp' || quests.bandit_shrine_evidence) {
    return [];
  }
  const chips: SuggestedAction[] = [];
  if (!quests.bandit_bounty_read) {
    chips.push({ label: t('Read the bounty notice'), action: 'inspect the bounty notice' });
  }
  if (!quests.bandit_stealth_challenge_done) {
    chips.push({ label: t('Sneak past sentries'), action: 'sneak past the bandit sentries' });
  }
  if (!quests.bandit_social_challenge_done) {
    chips.push({ label: t('Talk past the captain'), action: preferredBanditSocialAction(character) });
  }
  return chips;
}

/** Boss confrontation chip when chapter rules allow a named attack at the pit. */
export function resolveQuestBossAction(
  character: Character,
  t: (value: string) => string,
): SuggestedAction | null {
  const quests = character.quest_flags ?? {};
  if (quests.chapter_one_complete || !quests.vault_unlocked) return null;
  if (character.level < BELL_WARDEN_MIN_LEVEL) return null;
  if (character.location !== "The Bell Warden's Pit" || character.in_combat) return null;
  return {
    label: t('Face the Bell Warden'),
    action: 'attack the Bell Warden',
  };
}

/** One-tap travel toward the active quest step when reachable from here. */
export function resolveQuestTravelAction(
  character: Character,
  locations: LocationReference[],
  t: (value: string) => string,
): SuggestedAction | null {
  const quests = character.quest_flags ?? {};
  if (echoCharmPresentationPending(character) && character.location !== SHRINE_OF_THE_FORGOTTEN) {
    const hop = firstHopToward(character.location, SHRINE_OF_THE_FORGOTTEN, quests);
    if (hop && hop !== character.location) {
      return {
        label: t(`Travel to ${hop}`),
        action: `travel to ${hop}`,
      };
    }
  }
  if (echoPilgrimPierPending(character) && character.location !== SUNKEN_CORRIDOR) {
    const hop = firstHopToward(character.location, SUNKEN_CORRIDOR, quests);
    if (hop && hop !== character.location) {
      return {
        label: t(`Travel to ${hop}`),
        action: `travel to ${hop}`,
      };
    }
  }
  if (waterwayFenceLinePending(character) && character.location !== GOBLIN_MARKET) {
    const hop = firstHopToward(character.location, GOBLIN_MARKET, quests);
    if (hop && hop !== character.location) {
      return {
        label: t(`Travel to ${hop}`),
        action: `travel to ${hop}`,
      };
    }
  }
  const { active } = visibleQuestTimelineForCharacter(character);
  let destination = active?.location;
  if (echoCharmPresentationPending(character)) {
    destination = SHRINE_OF_THE_FORGOTTEN;
  } else if (echoPilgrimPierPending(character)) {
    destination = SUNKEN_CORRIDOR;
  } else if (waterwayFenceLinePending(character)) {
    destination = GOBLIN_MARKET;
  } else if (!destination) {
    if (!quests.bell_quest_accepted && character.location === 'The Whispering Cellar') {
      destination = 'The Sunken Corridor';
    } else if (!quests.bell_quest_accepted && character.location === 'The Sunken Corridor') {
      destination = 'The Shrine of the Forgotten';
    } else {
      return null;
    }
  }
  if (destination === character.location) return null;
  const node = locations.find(item => item.name === character.location);
  if (!node) return null;
  if (node.connections.includes(destination) && routeOpen(destination, quests)) {
    return {
      label: t(`Travel to ${destination}`),
      action: `travel to ${destination}`,
    };
  }
  for (const route of node.connections) {
    if (!routeOpen(route, quests)) continue;
    const hop = locations.find(item => item.name === route);
    if (hop?.connections.includes(destination) && routeOpen(destination, quests)) {
      return {
        label: t(`Travel to ${route}`),
        action: `travel to ${route}`,
      };
    }
  }
  return null;
}

export function buildQuickActions(
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
  hasSpells: boolean,
  hasPotion: boolean,
): QuickAction[] {
  const enemy = character.combatant?.name ?? 'the enemy';
  if (character.in_combat) {
    const actions: QuickAction[] = [
      { id: 'attack', label: t('Attack'), description: t('Strike the enemy'), glyph: '⚔', action: `attack ${enemy}`, mode: 'submit' },
      { id: 'defend', label: t('Defend'), description: t('Brace against the next hit'), glyph: '🛡', action: 'defend', mode: 'submit' },
      { id: 'flee', label: t('Flee'), description: t('Try to break away'), glyph: '↩', action: 'flee', mode: 'submit' },
    ];
    if (hasSpells) {
      actions.push({ id: 'spell', label: t('Cast spell'), description: t('Choose a spell to cast'), glyph: '✦', mode: 'spells' });
    }
    if (hasPotion) {
      actions.push({ id: 'potion', label: t('Use potion'), description: t('Drink a healing potion'), glyph: '⚗', action: 'use potion', mode: 'submit' });
    }
    return actions;
  }
  const npcTalk = resolveNpcTalkAction(character, t);
  return [
    {
      id: 'explore',
      label: t('Explore'),
      description: t('Search the area for tracks or loot'),
      glyph: '⌕',
      action: `search ${character.location}`,
      mode: 'submit',
    },
    {
      id: 'talk',
      label: t('Talk'),
      description: npcTalk ? npcTalk.label : t('Speak or persuade'),
      glyph: '♙',
      action: npcTalk?.action,
      mode: npcTalk ? 'submit' : 'focus',
    },
    {
      id: 'travel',
      label: t('Travel'),
      description: t('Pick the next location on the map'),
      glyph: '⌖',
      mode: 'map',
    },
    {
      id: 'custom',
      label: t('Custom action'),
      description: t('Describe your own intent in words'),
      glyph: '✎',
      mode: 'custom',
    },
  ];
}

export function suggestedActions(
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
): SuggestedAction[] {
  if (character.hp <= 0) return [];
  const injured = character.hp < character.max_hp;

  if (character.in_combat) {
    const enemy = character.combatant?.name ?? 'the enemy';
    const escape = { label: t('Try to escape'), action: 'flee' };
    const attack = { label: t('Attack'), action: `attack ${enemy}` };
    return injured && character.hp / character.max_hp <= 0.3
      ? [escape, attack]
      : [attack, escape];
  }

  const latest = events[events.length - 1]?.result.toLowerCase() ?? '';
  const actions: SuggestedAction[] = [];
  const npcTalk = resolveNpcTalkAction(character, t);
  if (npcTalk) actions.push(npcTalk);
  if (shortRestChipAllowed(character)) {
    actions.push({ label: t('Short rest'), action: 'take a short rest' });
  }
  if (injured && longRestChipAllowed(character.location)) {
    actions.push({ label: t('Long rest'), action: 'rest' });
  }

  if (latest.includes('tracks')) {
    actions.push({ label: t('Study the fresh tracks'), action: 'inspect the fresh tracks' });
  } else if (latest.includes('panel') || latest.includes('scratches')) {
    actions.push({ label: t('Inspect the stone panel'), action: 'inspect the stone panel' });
  } else if (latest.includes('gold pieces')) {
    actions.push({ label: t('Search for more clues'), action: `search ${character.location}` });
  }

  actions.push({ label: t('Search the area'), action: `search ${character.location}` });
  const node = locations.find(location => location.name === character.location);
  const questsFlags = character.quest_flags ?? {};
  const nextLocation = node?.connections.find(route => routeOpen(route, questsFlags));
  if (nextLocation) {
    actions.push({ label: t(`Travel to ${nextLocation}`), action: `travel to ${nextLocation}` });
    return [...actions.slice(0, 2), actions[actions.length - 1]];
  }
  return actions.slice(0, 3);
}

export function contextualChips(
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
) {
  const chips = suggestedActions(character, events, locations, t);
  const talk = chips.find(item => /talk|ask|return|caldus|nib|bell/i.test(item.action));
  return chips.filter(item => {
    if (item.action === `search ${character.location}`) return false;
    if (talk && item.action === talk.action) return false;
    if (character.in_combat) {
      if (item.action === 'flee' || item.action.startsWith('attack ')) return false;
    }
    return true;
  }).slice(0, 4);
}

export interface PlayActionChip {
  key: string;
  label: string;
  action?: string;
  run?: 'map' | 'focus';
  afford?: boolean;
}

function decorateGreenHandPayAfford(chip: PlayActionChip, character: Character): PlayActionChip {
  if (!isGreenHandPayChip(chip.key)) {
    return chip;
  }
  const afford = scenePayAffordable(character, chip.key);
  const priceGp = scenePayPriceGp(character, chip.key);
  if (afford === undefined && priceGp === undefined) {
    return chip;
  }
  return {
    ...chip,
    ...(priceGp !== undefined ? { priceGp } : {}),
    ...(afford === false ? { afford: false } : {}),
  };
}

/** Horizontal quick chips for the text-first composer (replaces the old 2×2 grid). */
export function playActionChips(
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
  hasSpells: boolean,
  hasPotion: boolean,
  locale: Locale = 'en',
): PlayActionChip[] {
  const seen = new Set<string>();
  const out: PlayActionChip[] = [];
  const push = (key: string, label: string, action?: string, run?: PlayActionChip['run']) => {
    const actionKey = (action ?? run ?? key).toLowerCase();
    // Authored ScenePackage chips: same travel destination can have distinct labels (prep vs IOU press).
    // Duplicate catalog rows with the same action+label still collapse to one chip.
    const dedupe = key.includes('.') ? `${actionKey}\0${label.toLowerCase()}` : actionKey;
    if (seen.has(dedupe)) return;
    seen.add(dedupe);
    out.push({ key, label, action, run });
  };

  if (character.in_combat) {
    for (const item of suggestedActions(character, events, locations, t)) {
      push(item.action, item.label, item.action);
    }
    for (const quick of buildQuickActions(character, events, locations, t, hasSpells, hasPotion)) {
      if (quick.action) push(quick.id, quick.label, quick.action);
    }
    return out.slice(0, 4);
  }

  const scenePkg = scenePackageForCharacter(character);

  const maxSceneSuggestions = 8;
  if (scenePkg) {
    let nonGreenHandAdded = 0;
    for (const suggestion of playChipRowsFromScenePackage(scenePkg)) {
      const greenHandChip = isGreenHandPlayChip({ key: suggestion.interaction_id });
      const waterwayPinned =
        (waterwaySiltHeartReportPending(character)
          && suggestion.interaction_id === 'shrine.report_silt_heart_stilled')
        || (waterwayPilgrimWatchPending(character)
          && suggestion.interaction_id === 'corridor.pilgrim_watch_patrol')
        || (waterwayGossipSealPending(character)
          && suggestion.interaction_id === 'shrine.seal_waterway_gossip')
        || (waterwaySiltBreachScoutPending(character)
          && (suggestion.interaction_id === 'waterway.travel_ferry_breach_route'
            || suggestion.interaction_id === 'river.scout_silt_breach'));
      if (!greenHandChip) {
        if (!waterwayPinned && nonGreenHandAdded >= maxSceneSuggestions) continue;
        if (!waterwayPinned) nonGreenHandAdded += 1;
      }
      // takeAction no-ops at hp<=0 — never show catalog rest chips that cannot POST.
      const iid = suggestion.interaction_id.toLowerCase();
      if ((iid === 'rest.short' || iid === 'rest.long' || iid.startsWith('rest.')) && character.hp <= 0) {
        if (!greenHandChip) nonGreenHandAdded -= 1;
        continue;
      }
      const translatedLabel = t(suggestion.label_key);
      const label = translatedLabel === suggestion.label_key
        ? presentEngineEventLine(suggestion.label_key, locale)
        : translatedLabel;
      push(suggestion.interaction_id, label, suggestion.action);
    }
    const questTravel = resolveQuestTravelAction(character, locations, t);
    if (questTravel) {
      // ScenePackage travel exits often share the same action string — promote that chip
      // to the quest-travel key so scoring keeps the active objective in the capped row.
      // Labeled continuity/aftermath travel (altar charity, coin wash, runner cache, IOU)
      // must keep its interaction_id + player-facing label; only generic "Travel to …"
      // exits are rewritten to quest-travel.
      const travelAction = questTravel.action.toLowerCase();
      const existingTravel = out.findIndex(chip => (chip.action ?? '').toLowerCase() === travelAction);
      if (existingTravel >= 0) {
        const existing = out[existingTravel];
        if (isGenericTravelChipLabel(existing.label)) {
          out[existingTravel] = {
            ...existing,
            key: `quest-travel-${questTravel.action}`,
            label: questTravel.label,
          };
        }
      } else {
        push(`quest-travel-${questTravel.action}`, questTravel.label, questTravel.action);
      }
    }
    const npcTalk = resolveNpcTalkAction(character, t);
    if (npcTalk) {
      const talkAction = npcTalk.action.toLowerCase();
      const existingTalk = out.findIndex(chip => (chip.action ?? '').toLowerCase() === talkAction);
      if (existingTalk >= 0) {
        out[existingTalk] = {
          ...out[existingTalk],
          label: npcTalk.label,
        };
      } else {
        push(npcTalk.action, npcTalk.label, npcTalk.action);
      }
    }
    const bgFeature = resolveBackgroundFeatureChip(character, t);
    if (bgFeature) push(bgFeature.action, bgFeature.label, bgFeature.action);
    const questBoss = resolveQuestBossAction(character, t);
    if (questBoss) push(questBoss.action, questBoss.label, questBoss.action);
    for (const shop of resolveMarketShopChips(character, t)) {
      push(shop.action, shop.label, shop.action);
    }
  } else {
    const npcTalk = resolveNpcTalkAction(character, t);
    if (npcTalk) push(npcTalk.action, npcTalk.label, npcTalk.action);

    const questBoss = resolveQuestBossAction(character, t);
    if (questBoss) push(questBoss.action, questBoss.label, questBoss.action);

    const questTravel = resolveQuestTravelAction(character, locations, t);
    if (questTravel && questTravel.action !== npcTalk?.action) {
      push(`quest-travel-${questTravel.action}`, questTravel.label, questTravel.action);
    }

    const bgFeature = resolveBackgroundFeatureChip(character, t);
    if (bgFeature) push(bgFeature.action, bgFeature.label, bgFeature.action);

    for (const bandit of resolveBanditCampChips(character, t)) {
      push(bandit.action, bandit.label, bandit.action);
    }

    for (const crypt of resolveCryptRelicChips(character, t)) {
      push(crypt.action, crypt.label, crypt.action);
    }

    for (const shop of resolveMarketShopChips(character, t)) {
      push(shop.action, shop.label, shop.action);
    }

    const latest = events[events.length - 1]?.result.toLowerCase() ?? '';
    if (latest.includes('tracks')) {
      push('tracks', t('Study the fresh tracks'), 'inspect the fresh tracks');
    } else if (latest.includes('panel') || latest.includes('scratches')) {
      push('panel', t('Inspect the stone panel'), 'inspect the stone panel');
    }

    const quick = buildQuickActions(character, events, locations, t, hasSpells, hasPotion);
    const explore = quick.find(item => item.id === 'explore');
    if (explore?.action) push('explore', explore.label, explore.action);
    const talk = quick.find(item => item.id === 'talk');
    if (talk?.action && talk.action !== npcTalk?.action) {
      push('talk', talk.label, talk.action);
    } else if (talk && !npcTalk) {
      push('talk', talk.label, undefined, 'focus');
    }
  }

  if (shortRestChipAllowed(character)) {
    push('short_rest', t('Short rest'), 'take a short rest');
  }
  if (
    character.hp < character.max_hp
    && !character.in_combat
    && longRestChipAllowed(character.location)
  ) {
    push('rest', t('Long rest'), 'rest');
  }
  push('travel', t('Travel'), undefined, 'map');
  if (
    character.character_class === 'wizard'
    && character.arcane_recovery_available
    && character.arcane_recovery_ready
    && !character.in_combat
  ) {
    push('arcane_recovery', t('Arcane Recovery'), 'arcane recovery');
  }
  // Adventure UX: keep composer primary — small row, but never drop the active quest step.
  // ScenePackage recovery ids are rest.short / rest.long (catalog); legacy uses short_rest / rest.
  // Those must stay outside the contextual cap so post-defeat heal remains player-visible.
  // Moral aftermath (IOU hush, fence cache, help/refuse) also stays: quest-travel plus the
  // three Nib ledger verbs already fill the cap of 4 after the shrine objective is known.
  const isRecoveryChip = (chip: PlayActionChip) => {
    const key = chip.key.toLowerCase();
    if (key === 'short_rest' || key === 'rest' || key === 'rest.short' || key === 'rest.long') return true;
    return key.startsWith('rest.');
  };
  const isMapTravelChip = (chip: PlayActionChip) => chip.key === 'travel' || chip.run === 'map';
  const isMarketTradeChip = (chip: PlayActionChip) => {
    if (character.location !== 'The Goblin Market' || character.in_combat) return false;
    const action = (chip.action ?? '').toLowerCase();
    if (!action) return false;
    if (action.startsWith('buy ') || action.startsWith('sell ')) return true;
    return (character.nib_shop_offers ?? []).some(offer => offer.action.toLowerCase() === action);
  };
  const recovery = out.filter(isRecoveryChip);
  const mapTravel = out.filter(isMapTravelChip);
  const marketTrade = out.filter(isMarketTradeChip);
  // Pinned explore d6 row — never drop generic survey when ScenePackage still offers it.
  const explorePinned = out.filter(chip => isExploreDiceChip(chip));
  const contextual = out.filter(
    chip =>
      !isRecoveryChip(chip)
      && !isMapTravelChip(chip)
      && !isMarketTradeChip(chip)
      && !isExploreDiceChip(chip)
      && !isLevelGatePrepChip(chip, character),
  );
  const scored = contextual
    .map(chip => ({ chip, score: scorePlayChip(chip, character, scenePkg) }))
    .sort((left, right) => right.score - left.score || left.chip.key.localeCompare(right.chip.key));
  const contextualCap = scenePkg ? 4 : 3;
  const moral = scored.filter(
    entry => isMoralAftermathPlayChip(entry.chip) || isGreenHandPlayChip(entry.chip),
  );
  const levelPrep = out
    .filter(chip => isLevelGatePrepChip(chip, character))
    .map(chip => ({ chip, score: scorePlayChip(chip, character, scenePkg) }));
  const capped = scored
    .filter(
      entry => !isMoralAftermathPlayChip(entry.chip) && !isGreenHandPlayChip(entry.chip),
    )
    .slice(0, contextualCap);
  const selected = [...moral, ...levelPrep, ...capped]
    .sort((left, right) => right.score - left.score || left.chip.key.localeCompare(right.chip.key))
    .map(entry => entry.chip);
  const row = [...selected, ...marketTrade, ...recovery, ...explorePinned.slice(0, 1), ...mapTravel];
  return row.map(chip => decorateGreenHandPayAfford(chip, character));
}

function isLevelGatePrepChip(chip: PlayActionChip, character: Character): boolean {
  const flags = character.quest_flags ?? {};
  if (
    flags.chapter_one_complete
    || !flags.vault_unlocked
    || character.level >= BELL_WARDEN_MIN_LEVEL
    || character.in_combat
  ) {
    return false;
  }
  return chip.key.toLowerCase().startsWith('prep.seek_');
}

function isMoralAftermathPlayChip(chip: { key: string }): boolean {
  switch (chip.key.toLowerCase()) {
    case 'market.search_runner_cache':
    case 'market.press_runner_slip':
    case 'market.press_refuse_iou':
    case 'market.claim_pilgrim_favor':
    case 'market.wash_pilgrim_coins':
    case 'bandit.search_refuse_scrap':
    case 'bandit.press_iou_at_market':
    case 'bandit.press_slip_at_market':
    case 'bandit.help_wounded':
    case 'bandit.refuse_wounded':
    case 'shrine.report_silt_heart_stilled':
    case 'shrine.report_silt_breach_quelled':
    case 'corridor.pilgrim_watch_patrol':
    case 'shrine.seal_waterway_gossip':
    case 'waterway.travel_ferry_breach_route':
    case 'river.scout_silt_breach':
    case 'river.bargain_silt_breach':
    case 'river.pay_silt_breach':
    case 'market.sting_ferry_rumormonger':
      return true;
    default:
      return false;
  }
}

function isGreenHandPayChip(key: string): boolean {
  return (
    key === 'landing.pay_toll'
    || key === 'brass_yard.buy_hush'
    || key === 'wharf.buy_hush'
    || key === 'bandit.fallout_pay'
    || key === 'river.pay_scavengers'
  );
}

/** Proof, persuade, investigate, and shrine report beats — not gold hush paths. */
function isGreenHandEvidenceChip(key: string): boolean {
  return (
    key === 'landing.survey'
    || key === 'landing.persuade_rell'
    || key === 'soft_ledger.read'
    || key === 'brass_yard.investigate'
    || key === 'brass_yard.persuade_vex'
    || key === 'brass_yard.disable_alarm'
    || key === 'wharf.investigate'
    || key === 'wharf.persuade_sera'
    || key === 'bandit.fallout_deal'
    || key === 'river.recover_seals'
    || key === 'river.bargain_scavengers'
    || key === 'shrine.report_brass_manifests'
    || key === 'shrine.report_crate_seals'
    || key === 'shrine.report_river_seals'
    || key === 'shrine.close_green_hand_war'
    || key === 'shrine.ask_echo_ward'
  );
}

function isGreenHandPlayChip(chip: { key: string }): boolean {
  const key = chip.key.toLowerCase();
  return (
    key.startsWith('landing.')
    || key.startsWith('soft_ledger.')
    || key.startsWith('brass_yard.')
    || key.startsWith('wharf.')
    || key.startsWith('river.')
    || key.startsWith('bandit.fallout_')
    || key === 'shrine.accept_green_hand_toll'
    || key === 'shrine.report_brass_manifests'
    || key === 'shrine.report_crate_seals'
    || key === 'shrine.report_river_seals'
    || key === 'shrine.close_green_hand_war'
    || key === 'shrine.ask_echo_ward'
    || key === 'market.green_hand_courier'
    || key === 'market.travel_moonbroken_landing'
    || key === 'market.travel_soft_ledger_cut'
    || key === 'market.travel_broken_moon_wharf'
    || key === 'market.travel_bandit_camp_fallout'
    || key === 'market.travel_shrine_for_river'
    || key === 'shrine.travel_broken_moon_wharf'
    || key === 'shrine.travel_underground_river'
    || key === 'shrine.travel_echo_ward_corridor'
    || key === 'landing.travel_broken_moon_wharf'
  );
}

/** Generic graph exits use "Travel to …"; labeled aftermath routes use consequence copy. */
function isGenericTravelChipLabel(label: string): boolean {
  return /^travel to\b/i.test(label.trim());
}

/** Higher = more important for the capped Adventure suggestion row. */
export function scorePlayChip(
  chip: PlayActionChip,
  character: Character,
  scenePkg: ReturnType<typeof scenePackageForCharacter>,
): number {
  const key = chip.key.toLowerCase();
  const action = (chip.action ?? '').toLowerCase();
  const flags = character.quest_flags ?? {};

  if (waterwaySiltHeartReportPending(character)) {
    if (key === 'shrine.report_silt_heart_stilled') return 979;
    if (
      key.startsWith('travel.to_')
      || (key.startsWith('quest-travel-') && /shrine of the forgotten/i.test(action))
    ) {
      if (character.location !== SHRINE_OF_THE_FORGOTTEN) return 976;
    }
  }

  if (echoCharmPresentationPending(character)) {
    if (key === 'shrine.present_echo_warning_charm') return 977;
    if (
      key.startsWith('travel.to_')
      || key.startsWith('quest-travel-')
      || /travel to the shrine of the forgotten/i.test(action)
    ) {
      return 975;
    }
    if (key === 'corridor.ask_mara_deeper_pulse') {
      return 5;
    }
  }

  if (echoPilgrimPierPending(character)) {
    if (key === 'corridor.ask_mara_pilgrim_pier') return 977;
    if (character.location !== SUNKEN_CORRIDOR) {
      if (
        key === 'travel.to_sunken_corridor'
        || (key.startsWith('quest-travel-') && /sunken corridor/i.test(action))
      ) {
        return 976;
      }
    }
  }

  if (waterwayBrassInventSchemePending(character)) {
    if (key === 'market.invent_brass_scheme' || key === 'shrine.invent_brass_scheme') {
      return 977;
    }
  }

  if (waterwayGossipSealPending(character)) {
    if (key === 'shrine.seal_waterway_gossip') return 978;
    if (
      key.startsWith('travel.to_')
      || (key.startsWith('quest-travel-') && /shrine of the forgotten/i.test(action))
    ) {
      if (character.location !== SHRINE_OF_THE_FORGOTTEN) return 976;
    }
  }

  if (waterwaySiltBreachScoutPending(character)) {
    if (key === 'river.scout_silt_breach') return 978;
    if (key === 'waterway.travel_ferry_breach_route') return 977;
    if (
      key === 'travel.to_underground_river'
      || key === 'corridor.travel_underground_river'
      || (key.startsWith('quest-travel-') && /underground river/i.test(action))
    ) {
      if (character.location !== 'The Underground River') return 976;
    }
  }

  if (waterwayPilgrimWatchPending(character)) {
    if (key === 'corridor.pilgrim_watch_patrol') return 978;
    if (
      key === 'travel.to_sunken_corridor'
      || (key.startsWith('quest-travel-') && /sunken corridor/i.test(action))
    ) {
      if (character.location !== SUNKEN_CORRIDOR) return 976;
    }
  }

  if (waterwayFenceLinePending(character)) {
    if (key === 'market.waterway_fence_line') return 977;
    if (character.location !== GOBLIN_MARKET) {
      if (
        key === 'travel.to_goblin_market'
        || (key.startsWith('quest-travel-') && /goblin market/i.test(action))
        || (key.startsWith('travel.to_') && /shrine of the forgotten/i.test(action))
      ) {
        return 976;
      }
    }
  }

  if (echoDeeperPulseNamingPending(character)) {
    if (key === 'corridor.ask_mara_deeper_pulse') return 977;
  }

  // Only the active quest-travel chip is top priority — not every ScenePackage exit.
  if (key.startsWith('quest-travel-')) return 1000;
  // Labeled continuity travel that replaced a generic exit (same destination as quest travel).
  if (
    action.startsWith('travel to ')
    && !isGenericTravelChipLabel(chip.label)
    && key.includes('.')
    && !key.startsWith('travel.')
  ) {
    return 1000;
  }
  if (key.includes('quest') && key.includes('boss')) return 980;
  if (/attack the bell warden|face the bell warden/.test(action)) return 980;

  // Chapter ending: report to Caldus must beat Speak/Inspect/altar clutter.
  const ferryRumormongerPending = Boolean(
    flags.waterway_market_gossip_sealed
      && flags.waterway_silt_breach_complete
      && flags.waterway_ferry_quiet_standing_acknowledged
      && !flags.waterway_ferry_rumormonger_stung,
  );

  if (
    flags.chapter_one_complete
    && !flags.caldus_warden_victory_reported
    && !ferryRumormongerPending
    && !flags.green_hand_campaign_complete
    && !flags.echo_ward_complete
    && !flags.silt_heart_echo_settled
    && (
      key === 'shrine.report_warden_victory'
      || key === 'coda.return_report_caldus'
      || key === 'caldus-warden-report'
      || /talk to caldus about the bell warden|tell caldus.*(warden|fell)/i.test(action)
      || (/travel to the shrine of the forgotten/i.test(action) && /tell caldus|warden fell/i.test(chip.label || ''))
    )
  ) {
    return 970;
  }

  // Under-level prep: concrete XP paths beat Survey while the Pit stays gated.
  if (
    !flags.chapter_one_complete
    && flags.vault_unlocked
    && character.level < BELL_WARDEN_MIN_LEVEL
    && (
      key.startsWith('prep.seek_crypt_relic')
      || key.startsWith('prep.seek_bandit_camp')
      || /crypt relic|bandit camp/i.test(chip.label || '')
    )
  ) {
    return 965;
  }

  // Active quest verbs — must beat Survey/Inspect/travel-exit clutter after the cap.
  if (/return the (shrine )?bell|vratit zvon/.test(action)) return 960;
  if (/ask nib about the (shrine )?bell|zeptat se niba o zvon/.test(action) && !flags.bell_acquired) {
    return 950;
  }
  if (/vault of echoes|ask.*vault|speak.*vault|komnat/.test(action) && flags.bell_quest_complete) return 940;
  if (/present.*ledger|confront.*ledger|bandit ledger|ledger_demand|ledger_potion|demand \d+ gp|potion discount/.test(action)) {
    return 930;
  }
  // Bandit / altar moral aftermath — playable consequences must beat Speak/Inspect clutter.
  // The row also keeps these chips outside the contextual cap (see playActionChips).
  if (isMoralAftermathPlayChip(chip)) {
    return 925;
  }
  if (
    flags.green_hand_campaign_complete
    && flags.echo_ward_quest_offered
    && !flags.echo_ward_quest_accepted
    && key === 'shrine.ask_echo_ward'
  ) {
    return 968;
  }
  if (flags.broken_moon_sera_persuade_failed && key === 'wharf.buy_hush') {
    return 946;
  }
  if (flags.broken_moon_sera_persuade_failed && key === 'wharf.fight_sera') {
    return scenePayAffordable(character, 'wharf.buy_hush') === false ? 949 : 947;
  }
  if (flags.broken_moon_sera_persuade_failed && key === 'wharf.investigate') {
    if (scenePayAffordable(character, 'wharf.buy_hush') === false) {
      return 948;
    }
  }
  if (flags.green_hand_vex_persuade_failed && key === 'brass_yard.buy_hush') {
    return 946;
  }
  if (flags.green_hand_vex_persuade_failed && key === 'brass_yard.fight_vex') {
    return scenePayAffordable(character, 'brass_yard.buy_hush') === false ? 949 : 947;
  }
  if (flags.green_hand_vex_persuade_failed && key === 'brass_yard.investigate') {
    if (scenePayAffordable(character, 'brass_yard.buy_hush') === false) {
      return 948;
    }
  }
  if (flags.green_hand_camp_fallout_deal_failed && key === 'bandit.fallout_pay') {
    return 946;
  }
  if (flags.green_hand_camp_fallout_deal_failed && key === 'bandit.fallout_fight') {
    return scenePayAffordable(character, 'bandit.fallout_pay') === false ? 949 : 947;
  }
  if (flags.river_brass_scavenge_deal_failed && key === 'river.pay_scavengers') {
    return 946;
  }
  if (flags.river_brass_scavenge_deal_failed && key === 'river.fight_scavengers') {
    return scenePayAffordable(character, 'river.pay_scavengers') === false ? 949 : 947;
  }
  if (flags.river_brass_scavenge_deal_failed && key === 'river.recover_seals') {
    if (scenePayAffordable(character, 'river.pay_scavengers') === false) {
      return 948;
    }
  }
  if (flags.waterway_silt_breach_deal_failed && key === 'river.pay_silt_breach') {
    return 946;
  }
  if (flags.waterway_silt_breach_deal_failed && key === 'river.fight_silt_breach') {
    return scenePayAffordable(character, 'river.pay_silt_breach') === false ? 949 : 947;
  }
  if (flags.waterway_silt_breach_deal_failed && key === 'river.hush_silt_breach') {
    return 945;
  }
  // Green Hand — surface proof/deal/report before pay hush (still uncapped via isGreenHandPlayChip).
  if (isGreenHandEvidenceChip(key)) {
    return 945;
  }
  if (flags.green_hand_toll_persuade_failed && key === 'landing.cut_toll_rope') {
    return scenePayAffordable(character, 'landing.pay_toll') === false ? 949 : 947;
  }
  if (flags.green_hand_toll_persuade_failed && key === 'landing.pay_toll') {
    return 946;
  }
  if (isGreenHandPayChip(key)) {
    return 922;
  }
  if (isGreenHandPlayChip(chip)) {
    return 935;
  }
  if (
    (/talk to caldus about the (shrine )?bell|ask caldus about the (shrine )?bell/.test(action)
      || key.includes('caldus_bell'))
    && !flags.bell_quest_accepted
  ) {
    return 920;
  }

  // Generic "talk to Caldus" must not outrank the shrine quest accept chip.
  if (
    (key.includes('speak_caldus') || action === 'talk to caldus')
    && !flags.bell_quest_accepted
  ) {
    return 25;
  }

  const suggestion = scenePkg?.ui_suggestions.find(item => item.interaction_id === chip.key);
  if (suggestion) {
    // Demote only generic survey/explore — not authored ScenePackage inspect IDs
    // (e.g. market.search_runner_cache / bandit.search_refuse_scrap) whose action
    // text happens to start with "search ".
    const isGenericSurvey =
      key === 'explore.survey'
      || key.startsWith('explore.')
      || (action.startsWith('search ') && !key.includes('.'));
    if (isGenericSurvey) {
      // Exhausted / generic survey stays available but never crowds out quest travel.
      return Math.min(suggestion.priority, 20);
    }
    // Graph travel exits stay below quest verbs even when ScenePackage lists them.
    if (action.startsWith('travel to ') || key.includes('.travel') || key.startsWith('travel.')) {
      return Math.min(suggestion.priority, 45) + 50;
    }
    return suggestion.priority + 100;
  }

  if (key === 'explore' || action.startsWith('search ')) return 15;
  if (key === 'tracks' || key === 'panel') return 55;
  if (key === 'talk' || action.startsWith('talk ')) return 60;
  return 40;
}

/** First chip that best matches the current scene (for visual emphasis, not a different rules path). */
export function primaryPlayChipKey(
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
  hasSpells: boolean,
  hasPotion: boolean,
): string | null {
  const chips = playActionChips(character, events, locations, t, hasSpells, hasPotion);
  if (!chips.length) return null;
  if (character.in_combat) return chips.find(c => c.action?.startsWith('attack '))?.key ?? chips[0].key;
  const scenePkg = scenePackageForCharacter(character);
  if (scenePkg) {
    const ordered = playChipRowsFromScenePackage(scenePkg);
    const lead = ordered.find(s => s.interaction_id !== 'explore.survey') ?? ordered[0];
    if (lead) {
      const match = chips.find(c => c.key === lead.interaction_id);
      if (match) return match.key;
    }
  }
  const { active } = visibleQuestTimelineForCharacter(character);
  const questTravel = resolveQuestTravelAction(character, locations, t);
  if (active && questTravel) {
    return chips.find(c => c.action === questTravel.action)?.key ?? chips[0].key;
  }
  const npcTalk = resolveNpcTalkAction(character, t);
  if (npcTalk) return chips.find(c => c.action === npcTalk.action)?.key ?? chips[0].key;
  const questBoss = resolveQuestBossAction(character, t);
  if (questBoss) return chips.find(c => c.action === questBoss.action)?.key ?? chips[0].key;
  if (character.hp < character.max_hp) {
    const shortRest = chips.find(c => c.key === 'short_rest' || c.action === 'take a short rest');
    if (shortRest) return shortRest.key;
    const rest = chips.find(c => c.action === 'rest');
    if (rest) return rest.key;
  }
  const latest = events[events.length - 1]?.result.toLowerCase() ?? '';
  if (latest.includes('tracks')) return chips.find(c => c.key === 'tracks')?.key ?? chips[0].key;
  if (latest.includes('panel') || latest.includes('scratches')) {
    return chips.find(c => c.key === 'panel')?.key ?? chips[0].key;
  }
  // Generic survey/explore is fallback only — never the hero verb for first glance.
  const focused = chips.find(c => c.key !== 'explore' && c.key !== 'explore.survey' && !c.key.startsWith('explore.'));
  if (focused) return focused.key;
  return chips.find(c => c.key === 'explore' || c.key === 'explore.survey')?.key ?? chips[0].key;
}

/** Class-shaped first glance — what this hero's tools mean before the shrine quest opens. */
function classOpeningAbilityHint(
  character: Character,
  t: (value: string) => string,
): string | null {
  const klass = String(character.character_class || '').toLowerCase();
  const interactions = character.scene_package?.interactions;
  const available = (id: string) => !interactions || interactions.some(item => item.interaction_id === id);
  if (klass === 'fighter' && available('cellar.panel_force')) {
    return t(
      'A Fighter can use Strength to force the panel, but it may make noise.',
    );
  }
  if (klass === 'rogue' && available('cellar.panel_thieves_tools')) {
    return t(
      'A Rogue can try thieves\' tools for a quiet opening.',
    );
  }
  if (klass === 'cleric' && available('cellar.panel_guidance')) {
    return t(
      'A Cleric can use Guidance to help with the mechanism.',
    );
  }
  if (klass === 'wizard' && available('cellar.panel_mage_hand')) {
    return t(
      'A Wizard can try Mage Hand on the mechanism from a distance.',
    );
  }
  return null;
}

/** One short line before the first resolved turn — world-stage hint, not a coaching placeholder. */
export function firstSessionPlayHint(
  character: Character,
  t: (value: string) => string,
): string | null {
  if (character.in_combat || character.hp <= 0) return null;
  const quests = character.quest_flags ?? {};
  const echoCoach = greenHandEchoTransitionCoaching(quests, character.location);
  if (echoCoach) {
    return t(echoCoach.hint);
  }
  const classHint = classOpeningAbilityHint(character, t);
  if (character.location === 'The Sunken Corridor' && !quests.bell_quest_accepted) {
    const base = t(
      'The corridor slopes toward Caldus at the Shrine of the Forgotten — use Travel or a scene chip when you are ready.',
    );
    return classHint ? `${classHint} ${base}` : base;
  }
  if (character.location === 'The Whispering Cellar' && !quests.bell_quest_accepted) {
    const base = t(
      'The d6 chip can reveal clues, coins or danger — follow Travel toward the shrine when the way opens.',
    );
    return classHint ? `${classHint} ${base}` : base;
  }
  if (character.location === 'The Whispering Cellar') {
    const base = t('Tap a chip or type your action — Czech or English. The rules decide what happens.');
    return classHint ? `${classHint} ${base}` : base;
  }
  return t('Use a chip below or describe your action in Czech or English.');
}

/** Coaching notice when the Bell Warden quest is active but the hero is under the minimum level. */
export function bellWardenLevelGateNotice(
  character: Character,
  t: (value: string) => string,
): string | null {
  if (character.in_combat) return null;
  if (character.quest_flags?.chapter_one_complete) return null;
  const { active } = visibleQuestTimelineForCharacter(character);
  if (!active || active.id !== 'chapter_one_complete') return null;
  if (character.level >= BELL_WARDEN_MIN_LEVEL) return null;
  return formatBellWardenLevelGateNotice(character.level, t);
}

export function scenePrompt(character: Character, events: JournalEvent[], t: (value: string) => string) {
  if (character.hp <= 0) return t('You have fallen. The cellar falls quiet around you.');
  if (character.in_combat) return t('A hostile creature is in front of you. Fight or make a run for it.');
  if (character.hp < character.max_hp) {
    if (shortRestChipAllowed(character)) {
      return t('You are hurt — take a short rest here, or a long rest at a safe refuge.');
    }
    if (longRestChipAllowed(character.location)) {
      return t('You are hurt — take a long rest here to recover fully.');
    }
    return t('You are hurt — retreat to the Cellar, shrine, or market before pressing on.');
  }

  const latest = events[events.length - 1]?.result.toLowerCase() ?? '';
  if (latest.includes('tracks')) {
    return character.location === 'The Whispering Cellar'
      ? t('Fresh tracks cross the dust and lead farther into the cellar.')
      : t('Fresh tracks lead onward from this place.');
  }
  if (latest.includes('panel') || latest.includes('scratches')) {
    return character.location === 'The Whispering Cellar'
      ? t('Scratches mark a stone panel nearby. It may be worth a closer look.')
      : t('Something nearby bears marks worth a closer look.');
  }
  if (latest.includes('return the shrine bell')) return t('Caldus welcomes the shrine bell back into the quiet shrine.');
  if (latest.includes('gold pieces tucked beneath loose stones')) {
    return character.location === 'The Whispering Cellar'
      ? t('The loose stones conceal a few coins. There may be more to find.')
      : t('You find a few coins here. There may be more to uncover.');
  }
  if (latest.includes('defeated') || latest.includes('escape')) return t('For now, the passage is quiet. You have a moment to choose your next move.');
  const objective = questObjectiveSource(character);
  const objectiveHint = objective.objective_hint?.trim();
  if (objectiveHint) {
    const atObjective = !objective.objective_location
      || character.location === objective.objective_location;
    if (atObjective) {
      return t(objectiveHint);
    }
  }
  const echoCoach = greenHandEchoTransitionCoaching(
    character.quest_flags ?? {},
    character.location,
  );
  if (echoCoach) {
    const atEchoBeat = !echoCoach.location || character.location === echoCoach.location;
    if (atEchoBeat) {
      return t(echoCoach.hint);
    }
  }
  const { active } = visibleQuestTimelineForCharacter(character);
  if (active?.hint && active.location && character.location !== active.location) {
    return t(active.hint);
  }
  return character.location === 'The Whispering Cellar'
    ? t('The cellar is quiet for now. Search, listen, or inspect what catches your eye.')
    : t('This place is quiet for now. Search, listen, or travel onward.');
}

/** @deprecated Use latestStoryBeatForOverview with locale — kept for legacy callers. */
export function latestSceneNarration(events: JournalEvent[], locale: Locale = 'en') {
  return latestStoryBeatForOverview(events, locale);
}

export function isFallenError(message: string | null) {
  return Boolean(message && /fallen|can no longer act/i.test(message));
}

export interface NpcTopicChip {
  key: string;
  label: string;
  blurb: string;
  action: string;
}

/** NPC topics available at the current location (engine-backed only). */
export function resolveNpcTopicChips(
  character: Character,
  t: (value: string) => string,
): NpcTopicChip[] {
  const pkg = scenePackageForCharacter(character);
  const talkTopics = (pkg?.interactions ?? [])
    .filter(ix => ix.category === 'talk' || ix.category === 'quest')
    .map(ix => {
      const action = (ix.suggested_action_text ?? '').trim();
      if (!action) return null;
      const blurb = ix.outcomes_summary?.trim() ? t(ix.outcomes_summary.trim()) : t(ix.label);
      return {
        key: ix.interaction_id,
        label: t(ix.label),
        blurb,
        action,
      };
    })
    .filter((row): row is NpcTopicChip => Boolean(row));
  if (talkTopics.length) return talkTopics.slice(0, 3);

  const hint = npcTalkActionHintFromScene(character);
  if (!hint) return [];
  const chip = npcTalkChipFromSceneHint(character, hint, t);
  const blurb = chip.blurb ?? chip.label;
  const key = chip.action.includes('; bluff')
    ? 'nib-bluff'
    : chip.action.includes('; threaten')
      ? 'nib-threat'
      : chip.action.startsWith('trade the Shrine')
        ? 'nib-ledger'
        : chip.action.startsWith('confront Nib')
          ? 'nib-proof'
          : 'npc-talk';
  return [{ key, label: chip.label, blurb, action: chip.action }];
}

export interface ActionRejectionCoach {
  reasonKey: string;
  alternative: PlayActionChip | null;
}

/** Czech coaching when the engine rejects a free-text action. */
export function actionRejectionCoach(
  message: string,
  character: Character,
  events: JournalEvent[],
  locations: LocationReference[],
  t: (value: string) => string,
  hasSpells: boolean,
  hasPotion: boolean,
): ActionRejectionCoach | null {
  const trimmed = message.trim();
  if (!trimmed) return null;
  if (!/cannot be resolved|quest step cannot|No one here answers|That route is not open/i.test(trimmed)) {
    return null;
  }
  const chips = playActionChips(character, events, locations, t, hasSpells, hasPotion);
  const primary = primaryPlayChipKey(character, events, locations, t, hasSpells, hasPotion);
  const alt = chips.find(c => c.key === primary) ?? chips[0] ?? null;
  let reasonKey = trimmed;
  if (/That route is not open/i.test(trimmed)) {
    reasonKey = 'This route is not open yet.';
  } else if (/quest step cannot/i.test(trimmed)) {
    reasonKey = 'That quest step cannot be resolved here.';
  } else if (/cannot be resolved here/i.test(trimmed)) {
    reasonKey = 'That action cannot be resolved here. Try a clearer command or a UI chip.';
  } else if (/No one here answers/i.test(trimmed)) {
    reasonKey = 'No one here answers to that. Name an NPC (Caldus, Nib) or use a suggested conversation chip.';
  }
  return { reasonKey, alternative: alt ?? null };
}

/** Steps that flip a gate flag — formatTurnDelta already surfaces these as "Quest: …". */
const QUEST_ACCEPTANCE_STEP_IDS = new Set(['bell_quest_accepted']);

export function questStepCompletionLine(
  before: Record<string, boolean>,
  after: Record<string, boolean>,
  t: (value: string) => string,
): string | null {
  const prev = chapterOneQuestProgress(before);
  const next = chapterOneQuestProgress(after);
  for (const step of next.steps) {
    if (step.status !== 'done') continue;
    if (QUEST_ACCEPTANCE_STEP_IDS.has(step.id)) continue;
    const was = prev.steps.find(row => row.id === step.id);
    if (was?.status === 'open') {
      return t('Completed: {label}').replace('{label}', t(step.label));
    }
  }
  return null;
}
