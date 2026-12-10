import type { Character } from '../types';
import { isPlayerCombatTurn } from './combatActions';

/** Shared mid-fight orientation for Home / Character / Inventory / Journal after interrupt. */
export interface CombatInterruptView {
  enemyName: string | null;
  enemyHpLine: string | null;
  playerTurn: boolean;
}

export function combatInterruptView(character: Character | null | undefined): CombatInterruptView | null {
  if (!character?.in_combat) return null;
  const enemy = character.combatant;
  return {
    enemyName: enemy?.name?.trim() || null,
    enemyHpLine: enemy
      ? `${enemy.hp}/${enemy.max_hp}`
      : null,
    playerTurn: isPlayerCombatTurn(character),
  };
}
