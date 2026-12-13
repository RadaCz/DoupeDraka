import type { Character } from '../types';
import { latestExplorationRollFromEvents } from './exploreDice';

const EXPLORE_COACH_KEY = 'explore_dice_coach_done';

function exploreCoachStorageKey(characterId: string): string {
  return `${EXPLORE_COACH_KEY}_${characterId}`;
}

export function exploreDiceCoachDismissed(characterId: string): boolean {
  if (typeof localStorage === 'undefined') return true;
  return localStorage.getItem(exploreCoachStorageKey(characterId)) === '1';
}

export function dismissExploreDiceCoach(characterId: string): void {
  if (typeof localStorage === 'undefined') return;
  localStorage.setItem(exploreCoachStorageKey(characterId), '1');
}

export function shouldShowExploreDiceCoach(
  character: Character,
  events: Array<{ result: string }>,
): boolean {
  if (character.in_combat || character.hp <= 0) return false;
  if (exploreDiceCoachDismissed(character.id)) return false;
  if (latestExplorationRollFromEvents(events) !== null) return false;
  return true;
}
