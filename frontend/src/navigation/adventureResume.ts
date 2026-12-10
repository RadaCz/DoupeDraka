import type { AppScreen } from '../types';

/** Single Continue / Map→Quests→Adventure resume target — always engine Play, never parallel routes. */
export function continueToAdventure(navigate: (screen: AppScreen) => void) {
  navigate('game');
}