import { chapterOneTravelGate, type QuestTimelineCharacter } from './questProgress';
import type { Character, LocationReference } from './types';

export const BELL_WARDEN_MIN_LEVEL = 3;
export const BELL_WARDEN_PIT = "The Bell Warden's Pit";

/** Fixed layout for chapter-one locations (viewBox 0–100). */
export const CHAPTER_ONE_LAYOUT: Record<string, { x: number; y: number }> = {
  // Keep the river and crypt on the same side of the vault descent. Their
  // connecting passage must not cross the routes to and from the shrine.
  'The Whispering Cellar': { x: 12, y: 30 },
  'The Sunken Corridor': { x: 38, y: 38 },
  'The Shrine of the Forgotten': { x: 64, y: 46 },
  'The Goblin Market': { x: 90, y: 42 },
  'The Bandit Camp': { x: 90, y: 18 },
  'The Moonbroken Landing': { x: 90, y: 68 },
  'The Broken Moon Wharf': { x: 82, y: 82 },
  'The Soft Ledger Cut': { x: 72, y: 58 },
  'The North Brass Yard': { x: 58, y: 72 },
  'The Vault of Echoes': { x: 38, y: 65 },
  'The Forgotten Crypt': { x: 12, y: 81 },
  'The Underground River': { x: 12, y: 57 },
  [BELL_WARDEN_PIT]: { x: 38, y: 90 },
};

/**
 * Mirrors `app.engine.locations.LOCATIONS` undirected edges (incl. shrine↔vault after unlock).
 * Keep in sync with backend `tests/test_locations.py` / `test_shrine_vault_descent.py`.
 */
export const CHAPTER_ONE_CONNECTIONS: Record<string, readonly string[]> = {
  'The Whispering Cellar': ['The Sunken Corridor'],
  'The Sunken Corridor': [
    'The Shrine of the Forgotten',
    'The Whispering Cellar',
    'The Vault of Echoes',
    'The Underground River',
  ],
  'The Shrine of the Forgotten': ['The Goblin Market', 'The Sunken Corridor', 'The Vault of Echoes'],
  'The Goblin Market': [
    'The Shrine of the Forgotten',
    'The Bandit Camp',
    'The Moonbroken Landing',
    'The Soft Ledger Cut',
    'The North Brass Yard',
    'The Broken Moon Wharf',
  ],
  'The Moonbroken Landing': ['The Goblin Market', 'The Broken Moon Wharf'],
  'The Broken Moon Wharf': ['The Moonbroken Landing', 'The Goblin Market'],
  'The Soft Ledger Cut': ['The Goblin Market', 'The North Brass Yard'],
  'The North Brass Yard': ['The Soft Ledger Cut', 'The Goblin Market'],
  'The Vault of Echoes': [
    'The Sunken Corridor',
    BELL_WARDEN_PIT,
    'The Forgotten Crypt',
    'The Shrine of the Forgotten',
  ],
  [BELL_WARDEN_PIT]: ['The Vault of Echoes'],
  'The Forgotten Crypt': ['The Vault of Echoes', 'The Underground River'],
  'The Bandit Camp': ['The Goblin Market'],
  'The Underground River': ['The Sunken Corridor', 'The Forgotten Crypt'],
};

function shortPlace(place: string): string {
  return place.startsWith('The ') ? place.slice(4) : place;
}

/** Next legal travel stop on the shortest open route — mirrors backend `_first_hop_toward`. */
export function firstHopToward(
  start: string,
  goal: string,
  quests: Record<string, boolean>,
): string | null {
  if (!start || !goal || start === goal) return null;
  if (!CHAPTER_ONE_CONNECTIONS[start] || !CHAPTER_ONE_CONNECTIONS[goal]) return null;

  const visible = (place: string) =>
    (CHAPTER_ONE_CONNECTIONS[place] ?? []).filter(route => travelAllowedDestination(route, quests));

  const queue: string[] = [start];
  const parent = new Map<string, string | null>([[start, null]]);
  while (queue.length > 0) {
    const current = queue.shift()!;
    for (const nxt of visible(current)) {
      if (parent.has(nxt)) continue;
      parent.set(nxt, current);
      if (nxt === goal) {
        let cursor = nxt;
        while (parent.get(cursor) !== start) {
          const prev = parent.get(cursor);
          if (prev == null) return cursor;
          cursor = prev;
        }
        return cursor;
      }
      queue.push(nxt);
    }
  }
  return null;
}

export type LevelGateXpQuestTarget = {
  location: string;
  hint: string;
  goal: string;
};

/**
 * Under-L3 Quests/Map target: same first hop Play XP chips use (crypt → bandit → vault fights).
 */
export function levelGateXpQuestTarget(
  currentLocation: string | undefined,
  flags: Record<string, boolean>,
  opts?: { preferVaultDescent?: boolean },
): LevelGateXpQuestTarget {
  const loc = currentLocation || 'The Vault of Echoes';
  const vault = 'The Vault of Echoes';
  const crypt = 'The Forgotten Crypt';
  const camp = 'The Bandit Camp';

  if (opts?.preferVaultDescent && !flags.vault_first_descent_story_awarded) {
    if (loc === vault) {
      return {
        location: vault,
        goal: vault,
        hint:
          'Survive the vault first descent and gather experience here — reach level 3 before the Bell Warden.',
      };
    }
    const hop = firstHopToward(loc, vault, flags) ?? vault;
    if (hop === vault) {
      return {
        location: hop,
        goal: vault,
        hint:
          'Descend into the Vault of Echoes for the first descent and experience — reach level 3 before the Bell Warden.',
      };
    }
    return {
      location: hop,
      goal: vault,
      hint: `Travel to the ${shortPlace(hop)} toward the Vault of Echoes — gather experience, then the Pit at level 3.`,
    };
  }

  if (!flags.crypt_relic_claimed) {
    if (loc === crypt) {
      return {
        location: crypt,
        goal: crypt,
        hint:
          'Claim the crypt relic here for experience — or press the Bandit Camp / vault fights — then the Pit at level 3.',
      };
    }
    const hop = firstHopToward(loc, crypt, flags) ?? crypt;
    if (hop === crypt) {
      return {
        location: hop,
        goal: crypt,
        hint:
          'Claim the crypt relic in the Forgotten Crypt — or press the Bandit Camp / vault fights — then the Pit at level 3.',
      };
    }
    return {
      location: hop,
      goal: crypt,
      hint: `Travel to the ${shortPlace(hop)} toward the crypt relic — grow to level 3 before the Bell Warden.`,
    };
  }

  if (!flags.bandit_shrine_evidence) {
    if (loc === camp) {
      return {
        location: camp,
        goal: camp,
        hint:
          'Clear the Bandit Camp for experience and evidence — or press vault fights — then the Pit at level 3.',
      };
    }
    const hop = firstHopToward(loc, camp, flags) ?? camp;
    if (hop === camp) {
      return {
        location: hop,
        goal: camp,
        hint:
          'Press the Bandit Camp for experience and evidence — or vault fights — then the Pit at level 3.',
      };
    }
    return {
      location: hop,
      goal: camp,
      hint: `Travel to the ${shortPlace(hop)} toward the Bandit Camp — grow to level 3 before the Bell Warden.`,
    };
  }

  return {
    location: loc === vault ? vault : (firstHopToward(loc, vault, flags) ?? vault),
    goal: vault,
    hint:
      'Press vault fights for experience — you already hold the crypt relic and bandit evidence — then the Pit at level 3.',
  };
}

export function pitBlockedByLevel(level: number, quests: Record<string, boolean>): boolean {
  if (quests.chapter_one_complete) return false;
  return Boolean(quests.vault_unlocked) && level < BELL_WARDEN_MIN_LEVEL;
}

type TravelGateReader = QuestTimelineCharacter | null | undefined;

function travelGateFromPackage(
  character: TravelGateReader,
  route: string,
): ReturnType<typeof chapterOneTravelGate> {
  return character ? chapterOneTravelGate(character, route) : null;
}

/** Prefer ScenePackage `chapter_one_travel_gates`; legacy flag fallback for tests without a package. */
export function travelAllowedDestination(
  route: string,
  quests: Record<string, boolean>,
  character?: TravelGateReader,
): boolean {
  const fromPackage = travelGateFromPackage(character, route);
  if (fromPackage) return fromPackage.allowed;
  if (route === 'The Vault of Echoes' || route === BELL_WARDEN_PIT) {
    return Boolean(quests.vault_unlocked);
  }
  if (route === 'The Moonbroken Landing') {
    return Boolean(quests.caldus_warden_victory_reported);
  }
  if (route === 'The Soft Ledger Cut') {
    return Boolean(quests.green_hand_courier_met);
  }
  if (route === 'The North Brass Yard') {
    return Boolean(quests.green_hand_north_yard_known);
  }
  if (route === 'The Broken Moon Wharf') {
    return Boolean(quests.broken_moon_wharf_known);
  }
  return true;
}

/** @deprecated Use travelAllowedDestination — same contract as engine `travel_allowed`. */
export function routeOpen(
  route: string,
  quests: Record<string, boolean>,
  character?: TravelGateReader,
) {
  return travelAllowedDestination(route, quests, character);
}

export function mapLockReason(
  route: string,
  quests: Record<string, boolean>,
  character?: TravelGateReader,
): string | null {
  const fromPackage = travelGateFromPackage(character, route);
  if (fromPackage) {
    return fromPackage.lockReason;
  }
  if (route === 'The Vault of Echoes' || route === BELL_WARDEN_PIT) {
    if (quests.vault_unlocked) return null;
    if (quests.bell_quest_complete) {
      return 'Return to the Shrine of the Forgotten and speak with Caldus again to learn the way to the Vault of Echoes.';
    }
    return 'Locked — complete the shrine bell quest first.';
  }
  if (route === 'The Moonbroken Landing') {
    if (quests.caldus_warden_victory_reported) return null;
    return (
      "Locked — report the Bell Warden's fall to Caldus at the shrine, " +
      'then the Moonbroken Landing opens beyond the Goblin Market.'
    );
  }
  if (route === 'The Soft Ledger Cut') {
    if (quests.green_hand_courier_met) return null;
    return (
      'Locked — silence the Moonbroken Landing toll, then seek the Green Hand courier ' +
      'at the Goblin Market for the Soft Ledger Cut.'
    );
  }
  if (route === 'The North Brass Yard') {
    if (quests.green_hand_north_yard_known) return null;
    return (
      'Locked — press the Soft Ledger Cut for the north brass route, ' +
      'then the North Brass Yard opens.'
    );
  }
  if (route === 'The Broken Moon Wharf') {
    if (quests.broken_moon_wharf_known) return null;
    return (
      "Locked — end Vex's brass racket first; Soft Ledger scrap then names " +
      'the Broken Moon Wharf and the last crate.'
    );
  }
  return 'This path is not open yet.';
}

export type MapNodeState = 'current' | 'adjacent' | 'visited' | 'locked' | 'hidden' | 'known';

export function mapNodeState(
  place: string,
  character: Character,
  locations: LocationReference[],
): MapNodeState {
  const visited = new Set(character.visited_locations ?? [character.location]);
  const quests = character.quest_flags ?? {};
  const current = character.location;
  const node = locations.find(item => item.name === current);

  if (place === current) return 'current';
  if (!CHAPTER_ONE_LAYOUT[place]) return 'hidden';

  const isVaultRoute = place === 'The Vault of Echoes' || place === BELL_WARDEN_PIT;
  if (isVaultRoute && !routeOpen(place, quests, character)) {
    return visited.has(current) || visited.has('The Sunken Corridor') ? 'locked' : 'hidden';
  }

  if (visited.has(place)) return 'visited';

  const neighborOfCurrent = node?.connections.includes(place) ?? false;
  if (neighborOfCurrent && routeOpen(place, quests, character)) return 'adjacent';

  const anyVisitedConnects = locations.some(
    loc => visited.has(loc.name) && loc.connections.includes(place) && routeOpen(place, quests, character),
  );
  if (anyVisitedConnects) return 'known';

  return 'hidden';
}

const LOCATION_EMOJI: Record<string, string> = {
  'The Whispering Cellar': '🕸️',
  'The Sunken Corridor': '🌊',
  'The Shrine of the Forgotten': '🏛️',
  'The Goblin Market': '🏮',
  'The Bandit Camp': '⛺',
  'The Vault of Echoes': '🔔',
  'The Forgotten Crypt': '⚰️',
  'The Underground River': '💧',
  [BELL_WARDEN_PIT]: '⛓️',
};

export function mapLocationEmoji(place: string): string {
  return LOCATION_EMOJI[place] ?? '⌖';
}

export function mapEdges(locations: LocationReference[]) {
  const seen = new Set<string>();
  const edges: Array<{ from: string; to: string }> = [];
  for (const loc of locations) {
    for (const to of loc.connections) {
      if (!CHAPTER_ONE_LAYOUT[loc.name] || !CHAPTER_ONE_LAYOUT[to]) continue;
      const key = [loc.name, to].sort().join('|');
      if (seen.has(key)) continue;
      seen.add(key);
      edges.push({ from: loc.name, to });
    }
  }
  return edges;
}
