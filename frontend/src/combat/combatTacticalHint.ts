import { formatWizardSpeedFt } from '../character/wizardDisplay';
import type { Locale } from '../i18n';
import { displaySpell } from '../i18n/gameDisplay';
import { slotAvailableForSpell, spellEngineKind, type SpellEngineKind } from '../spells/spellbook';
import type { Character, Spell } from '../types';
import { readCombatEconomy } from './combatEconomy';
import { rangeDisadvantageLabel, readCombatTactics } from './combatRange';

const MELEE_REACH_FT = 5;
const RANGED_HINT_KINDS: Set<SpellEngineKind> = new Set(['attack', 'save']);

export interface CombatTacticalHint {
  summary: string;
  detail?: string;
}

function feetToCloseMelee(distanceFt: number, reachFt: number): number {
  return Math.max(0, distanceFt - reachFt);
}

function fmtFt(ft: number, locale: Locale): string {
  return locale === 'cs' ? formatWizardSpeedFt(ft, locale) : `${ft} ft`;
}

function replaceAll(haystack: string, replacements: Record<string, string>): string {
  return Object.entries(replacements).reduce(
    (acc, [key, value]) => acc.split(`{${key}}`).join(value),
    haystack,
  );
}

function spellLevelFromCatalog(spellName: string, spells: Spell[]): number {
  const row = spells.find(s => s.name === spellName);
  return row?.level ?? 0;
}

function spellModeledInCombat(spellName: string, spells: Spell[]): boolean {
  const row = spells.find(s => s.name === spellName);
  return row?.effect_modeled === true;
}

/** Engine-backed spell row: in-range + modeled + slot/cantrip (when catalog provided). */
function firstViableRangedSpell(
  character: Character,
  tactics: NonNullable<ReturnType<typeof readCombatTactics>>,
  spells: Spell[],
): { name: string } | null {
  const rows = tactics.spells;
  if (!Array.isArray(rows)) return null;
  for (const row of rows) {
    if (row.can_cast !== true) continue;
    if (!spellModeledInCombat(row.name, spells)) continue;
    const kind = spells.find(s => s.name === row.name);
    const engineKind = kind ? spellEngineKind(kind) : 'attack';
    if (!RANGED_HINT_KINDS.has(engineKind)) continue;
    const level = spellLevelFromCatalog(row.name, spells);
    if (!slotAvailableForSpell(character, level)) continue;
    return { name: row.name };
  }
  return null;
}

function meleeClosureDetail(
  t: (key: string) => string,
  locale: Locale,
  distanceFt: number,
  moveLeft: number,
  speedFt: number,
  reachFt: number,
  gap: number,
  economy: ReturnType<typeof readCombatEconomy>,
): string {
  const sprintFt = economy.actionAvailable ? speedFt : 0;
  const totalClose = moveLeft + sprintFt;
  const advStep = moveLeft >= 15 ? 15 : moveLeft > 0 ? moveLeft : 0;

  const base = replaceAll(
    t('Combat hint: foe {distance} · move {move} · speed {speed} · reach {reach}.'),
    {
      distance: fmtFt(distanceFt, locale),
      move: fmtFt(moveLeft, locale),
      speed: fmtFt(speedFt, locale),
      reach: fmtFt(reachFt, locale),
    },
  );

  const needLine = replaceAll(t('Combat hint: need {gap} to melee.'), {
    gap: fmtFt(gap, locale),
  });

  if (totalClose >= gap) {
    let extra = '';
    if (sprintFt > 0) {
      extra = replaceAll(t('Combat hint: sprint adds {sprint} — can reach melee.'), {
        sprint: fmtFt(sprintFt, locale),
      });
    } else {
      extra = t('Combat hint: action spent — sprint unavailable.');
    }
    const advanceHint =
      advStep > 0
        ? replaceAll(t('Combat hint: use advance {step} or sprint.'), { step: fmtFt(advStep, locale) })
        : economy.actionAvailable
          ? t('Combat hint: use sprint (no movement left).')
          : t('Combat hint: no movement or action left this turn.');
    return `${base} ${needLine} ${extra} ${advanceHint}`;
  }

  let tail = replaceAll(t('Combat hint: move and sprint not enough — {remaining} left.'), {
    remaining: fmtFt(gap - totalClose, locale),
  });
  if (!economy.actionAvailable) {
    tail = `${tail} ${t('Combat hint: action spent — sprint unavailable.')}`;
  }
  return `${base} ${needLine} ${tail}`;
}

function meleeClosureSummary(
  t: (key: string) => string,
  locale: Locale,
  moveLeft: number,
  speedFt: number,
  gap: number,
  economy: ReturnType<typeof readCombatEconomy>,
): string {
  const sprintFt = economy.actionAvailable ? speedFt : 0;
  const totalClose = moveLeft + sprintFt;
  const advStep = moveLeft >= 15 ? 15 : moveLeft > 0 ? moveLeft : 0;
  if (totalClose >= gap) {
    if (moveLeft >= gap) {
      return replaceAll(t('Combat hint short: advance {step} then attack'), {
        step: fmtFt(gap, locale),
      });
    }
    if (advStep > 0 && sprintFt > 0) {
      return replaceAll(t('Combat hint short: advance {step} or sprint'), {
        step: fmtFt(advStep, locale),
      });
    }
    if (sprintFt > 0) {
      if (moveLeft === 0) {
        return t('Combat hint short: sprint to melee');
      }
      return t('Combat hint short: far sprint');
    }
    if (!economy.actionAvailable) {
      return t('Combat hint short: action spent');
    }
    return t('Combat hint short: no economy');
  }

  return replaceAll(t('Combat hint short: gap remains {gap}'), {
    gap: fmtFt(gap - totalClose, locale),
  });
}

/**
 * Engine-backed tactical hint for combat UI (distance, movement, sprint, spells).
 * When API omits combat_tactics, returns a safe generic line (no invented options).
 */
export function buildTacticalCombatHint(
  character: Character,
  locale: Locale,
  t: (key: string) => string,
  spells: Spell[] = [],
): CombatTacticalHint | null {
  if (!character.in_combat || character.combat_turn === 'enemy') {
    return { summary: t('Wait for the enemy turn.') };
  }

  const tactics = readCombatTactics(character);
  if (!tactics) {
    return {
      summary: t('Combat tactics unavailable. Use movement and range actions below.'),
    };
  }

  const economy = readCombatEconomy(character);
  const distanceFt = tactics.distance_ft ?? 0;
  const moveLeft = Math.max(0, tactics.movement_remaining_ft ?? 0);
  const speedFt = tactics.speed_ft ?? character.speed ?? 30;
  const wr = tactics.weapon_range;
  const reachFt = wr?.normal_ft ?? MELEE_REACH_FT;

  const rangedSpell = wr?.can_attack === false
    ? firstViableRangedSpell(character, tactics, spells)
    : null;
  if (rangedSpell) {
    const spellLabel = displaySpell(rangedSpell.name, locale);
    const summary = replaceAll(t('Combat hint short: cast {spell} at range'), { spell: spellLabel });
    const detail = replaceAll(t('Combat hint: cast {spell} at range or close — {move} move left.'), {
      spell: spellLabel,
      move: fmtFt(moveLeft, locale),
    });
    return { summary, detail };
  }

  if (wr?.can_attack === false) {
    const gap = feetToCloseMelee(distanceFt, reachFt);
    if (gap <= 0) return null;

    return {
      summary: meleeClosureSummary(t, locale, moveLeft, speedFt, gap, economy),
      detail: meleeClosureDetail(
        t,
        locale,
        distanceFt,
        moveLeft,
        speedFt,
        reachFt,
        gap,
        economy,
      ),
    };
  }

  if (wr?.can_attack === true && wr.disadvantage_reason) {
    const reason = rangeDisadvantageLabel(wr.disadvantage_reason, t) ?? wr.disadvantage_reason;
    const summary = replaceAll(t('Combat hint short: disadv {reason}'), { reason });
    const detail = replaceAll(t('Combat hint: attack possible with disadvantage — {reason}.'), { reason });
    return { summary, detail };
  }

  return null;
}