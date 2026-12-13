import type { Character } from '../types';
import { latestExplorationRollFromEvents } from './exploreDice';

const EXPLORE_COACH_KEY = 'explore_dice_coach_done';

export function isTelegramMiniApp(): boolean {
  if (typeof window === 'undefined') return false;
  const initData = window.Telegram?.WebApp?.initData;
  return Boolean(initData && initData.length > 0);
}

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

const COLD_PLAY_KEY = 'cold_telegram_play_routed';

export function coldTelegramPlayRoutedKey(characterId: string): string {
  return `${COLD_PLAY_KEY}_${characterId}`;
}

export function markColdTelegramPlayRouted(characterId: string): void {
  if (typeof localStorage === 'undefined') return;
  localStorage.setItem(coldTelegramPlayRoutedKey(characterId), '1');
}

export function hasColdTelegramPlayRouted(characterId: string): boolean {
  if (typeof localStorage === 'undefined') return false;
  return localStorage.getItem(coldTelegramPlayRoutedKey(characterId)) === '1';
}