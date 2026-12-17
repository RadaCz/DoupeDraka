import type { TurnPhase } from '../pendingTurn';
import type { Character } from '../types';
import { isPlayerCombatTurn, isReactionWindow, playerParalyzed } from './combatActions';

/** Single source for combat turn copy (arena pill, immersive banner, a11y status). */
export function combatTurnStatusLine(
  character: Character,
  t: (key: string) => string,
  opts?: { busy?: boolean; turnPhase?: TurnPhase; liteNarratorOnly?: boolean },
): string {
  if (opts?.busy) {
    const lite = opts.liteNarratorOnly;
    if (opts.turnPhase === 'sending') return t('Sending your action…');
    if (opts.turnPhase === 'resolved') {
      return lite
        ? t('Dice settled — story text is on its way…')
        : t('The dice have spoken. The narrator continues…');
    }
    if (opts.turnPhase === 'recovering') return t('Restoring the saved result…');
    return lite
      ? t('Lite narrator is shaping your beat…')
      : t('The narrator is shaping the moment…');
  }
  if (isReactionWindow(character)) {
    return t('Reaction — choose Shield or decline.');
  }
  if (isPlayerCombatTurn(character) && playerParalyzed(character)) {
    return t('You are paralyzed this turn and cannot act.');
  }
  if (isPlayerCombatTurn(character)) {
    return t('Your turn — choose an action.');
  }
  return t('Enemy turn — wait for the outcome.');
}