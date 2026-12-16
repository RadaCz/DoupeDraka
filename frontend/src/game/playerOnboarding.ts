import { isPlayerCombatTurn } from '../combat/combatActions';
import { isFirstCombatEncounter, isPreStrikeCombatBeat } from '../combat/combatDisplay';
import type { Character, JournalEvent } from '../types';
import { latestExplorationRollFromEvents } from './exploreDice';

const EXPLORE_COACH_KEY = 'explore_dice_coach_done';
const COMBAT_BASICS_COACH_KEY = 'combat_basics_coach_done';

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

function combatBasicsCoachStorageKey(characterId: string): string {
  return `${COMBAT_BASICS_COACH_KEY}_${characterId}`;
}

export function combatBasicsCoachDismissed(characterId: string): boolean {
  if (typeof localStorage === 'undefined') return true;
  return localStorage.getItem(combatBasicsCoachStorageKey(characterId)) === '1';
}

export function dismissCombatBasicsCoach(characterId: string): void {
  if (typeof localStorage === 'undefined') return;
  localStorage.setItem(combatBasicsCoachStorageKey(characterId), '1');
}

/** Pin combat Attack / End turn coaching during the first encounter's opening hero turn. */
export function shouldShowCombatBasicsCoach(
  character: Character,
  events: JournalEvent[],
): boolean {
  if (!character.in_combat || character.hp <= 0) return false;
  if (combatBasicsCoachDismissed(character.id)) return false;
  if (!isFirstCombatEncounter(events) || !isPreStrikeCombatBeat(events)) return false;
  return isPlayerCombatTurn(character);
}
