import {
  CHAPTER_ONE_LAYOUT,
  mapLockReason,
  mapNodeState,
  travelAllowedDestination,
  type MapNodeState,
} from '../chapterOneMap';
import type { Character, LocationReference } from '../types';
import type { QuestStep } from '../questProgress';

export function buildTravelAction(destination: string): string {
  return `travel to ${destination}`;
}

export interface TravelEligibility {
  canTravel: boolean;
  reasonKey: string | null;
}

export function travelEligibility(
  destination: string,
  character: Character,
  locations: LocationReference[],
): TravelEligibility {
  const current = character.location;
  const quests = character.quest_flags ?? {};
  const node = locations.find(item => item.name === current);

  if (destination === current) {
    return { canTravel: false, reasonKey: 'You are already here.' };
  }
  if (!node?.connections.includes(destination)) {
    return {
      canTravel: false,
      reasonKey: 'You cannot reach this place from here — travel from a connected location first.',
    };
  }
  if (!travelAllowedDestination(destination, quests, character)) {
    const reason = mapLockReason(destination, quests, character);
    return { canTravel: false, reasonKey: reason ?? 'This path is not open yet.' };
  }
  const state = mapNodeState(destination, character, locations);
  if (state === 'locked' || state === 'hidden') {
    const reason = mapLockReason(destination, quests, character);
    return { canTravel: false, reasonKey: reason ?? 'This path is not open yet.' };
  }
  return { canTravel: true, reasonKey: null };
}

/** Mirrors `app.engine.locations.visible_connections` for the current location. */
export function engineVisibleConnections(
  currentLocation: string,
  quests: Record<string, boolean>,
  locations: LocationReference[],
  character?: Character,
): string[] {
  const node = locations.find(item => item.name === currentLocation);
  if (!node) return [];
  return node.connections.filter(route => travelAllowedDestination(route, quests, character));
}

export function reachableFromCurrent(
  character: Character,
  locations: LocationReference[],
): string[] {
  const quests = character.quest_flags ?? {};
  return engineVisibleConnections(character.location, quests, locations, character).filter(
    dest => travelEligibility(dest, character, locations).canTravel,
  );
}

/** Finds the first visible, legal hop toward a quest destination using only known map routes. */
export function nextReachableStepToward(
  character: Character,
  destination: string,
  locations: LocationReference[],
): string | null {
  const current = character.location;
  if (!destination || destination === current) return null;

  const locationByName = new Map(locations.map(location => [location.name, location]));
  if (!locationByName.has(current) || !locationByName.has(destination)) return null;

  const stateFor = (place: string) => mapNodeState(place, character, locations);
  const destinationState = stateFor(destination);
  if (destinationState === 'hidden' || destinationState === 'locked') return null;

  const quests = character.quest_flags ?? {};
  const canFollowKnownRoute = (place: string) => {
    const state = stateFor(place);
    return travelAllowedDestination(place, quests, character) && state !== 'hidden' && state !== 'locked';
  };

  const firstLocation = locationByName.get(current);
  if (!firstLocation) return null;

  const visited = new Set([current]);
  const queue: Array<{ place: string; firstHop: string }> = [];

  for (const neighbor of firstLocation.connections) {
    if (!travelEligibility(neighbor, character, locations).canTravel || !canFollowKnownRoute(neighbor)) {
      continue;
    }
    if (neighbor === destination) return neighbor;
    visited.add(neighbor);
    queue.push({ place: neighbor, firstHop: neighbor });
  }

  for (let cursor = 0; cursor < queue.length; cursor += 1) {
    const route = queue[cursor];
    const location = locationByName.get(route.place);
    if (!location) continue;

    for (const neighbor of location.connections) {
      if (visited.has(neighbor) || !canFollowKnownRoute(neighbor)) continue;
      if (neighbor === destination) return route.firstHop;
      visited.add(neighbor);
      queue.push({ place: neighbor, firstHop: route.firstHop });
    }
  }

  return null;
}

export function visibleChapterPlaces(
  character: Character,
  locations: LocationReference[],
): Array<{ name: string; state: MapNodeState }> {
  const places = Object.keys(CHAPTER_ONE_LAYOUT);
  return places
    .map(name => ({ name, state: mapNodeState(name, character, locations) }))
    .filter(item => item.state !== 'hidden');
}

const STATE_SORT: Record<MapNodeState, number> = {
  current: 0,
  adjacent: 1,
  visited: 2,
  known: 3,
  locked: 4,
  hidden: 5,
};

export function sortPlacesByRelevance(
  places: Array<{ name: string; state: MapNodeState }>,
): Array<{ name: string; state: MapNodeState }> {
  return [...places].sort((a, b) => STATE_SORT[a.state] - STATE_SORT[b.state] || a.name.localeCompare(b.name));
}

export function isQuestDestination(place: string, active: QuestStep | null): boolean {
  return Boolean(active?.location && active.location === place);
}

export function mapStatusLabelKey(state: MapNodeState): string {
  switch (state) {
    case 'current':
      return 'You are here';
    case 'adjacent':
      return 'Available route';
    case 'visited':
      return 'Visited';
    case 'locked':
      return 'Locked route';
    case 'known':
      return 'Discovered';
    default:
      return 'Discovered';
  }
}

export function locationDescription(
  place: string,
  locations: LocationReference[],
): string | null {
  const ref = locations.find(item => item.name === place);
  return ref?.arrival_beat ?? null;
}
