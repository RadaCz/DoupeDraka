import type { Character } from '../types';
import { sneakAttackDiceLabel } from '../character/classFeatures';

export type SneakAttackCombatStatus = {
  label: string;
  detail: string;
  ready: boolean;
};

/** Rogue Sneak Attack eligibility mirrored from engine combat_flags (no invented damage). */
export function sneakAttackCombatStatus(
  character: Character,
  t: (value: string) => string,
): SneakAttackCombatStatus | null {
  if (character.character_class !== 'rogue' || !character.in_combat) return null;
  const flags = character.combat_flags ?? {};
  const dice = sneakAttackDiceLabel(character.level ?? 1);
  if (flags.sneak_attack_used) {
    return {
      label: t('Sneak Attack spent'),
      detail: t('Extra damage from Sneak Attack already applied this turn.'),
      ready: false,
    };
  }
  const advantage =
    Boolean(flags.attack_advantage)
    || Boolean(flags.hidden)
    || Boolean(flags.bell_warden_weakness_advantage);
  if (advantage) {
    return {
      label: t('Sneak Attack ready'),
      detail: t('{dice} extra on a hit with a finesse weapon — strike to apply.').replace('{dice}', dice),
      ready: true,
    };
  }
  return {
    label: t('Sneak Attack'),
    detail: t('{dice} when you attack with advantage or while hidden — Hide or gain advantage first.').replace(
      '{dice}',
      dice,
    ),
    ready: false,
  };
}