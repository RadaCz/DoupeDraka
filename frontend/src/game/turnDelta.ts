import type { Character } from '../types';
import type { Locale } from '../i18n';
import { displayCreature } from '../i18n/gameDisplay';
import { shouldOfferCombatVictory } from '../combat/combatOutcome';
import { isCombatDefeatRespawn } from './turnMoments';
import { ENGINE_CHAPTER_ONE_QUEST_STEPS } from '../questProgress';

const MAIN_QUEST_STEP_IDS = new Set(ENGINE_CHAPTER_ONE_QUEST_STEPS.map(step => step.id));

function foeName(character: Character, locale: Locale): string {
  const raw = character.combatant?.name?.trim();
  if (!raw) return locale === 'cs' ? 'Nepřítel' : 'Enemy';
  return displayCreature(raw, locale);
}

/**
 * Compact player-facing delta after a resolved turn.
 * Includes enemy HP so combat hits are visible even when hero HP is unchanged.
 */
export function formatTurnDelta(
  before: Character,
  after: Character,
  locale: Locale = 'en',
  localizeLabel: (label: string) => string = value => value,
  events: string[] = [],
): string | null {
  const parts: string[] = [];
  const hpLabel = locale === 'cs' ? 'Životy' : 'HP';

  if (before.hp !== after.hp) {
    const diff = after.hp - before.hp;
    parts.push(`${hpLabel} ${diff >= 0 ? '+' : ''}${diff} (${after.hp}/${after.max_hp})`);
  }

  const beforeFoe = before.combatant;
  const afterFoe = after.combatant;
  if (beforeFoe && afterFoe && beforeFoe.name === afterFoe.name && beforeFoe.hp !== afterFoe.hp) {
    const diff = afterFoe.hp - beforeFoe.hp;
    const name = foeName(after, locale);
    parts.push(
      `${name} ${hpLabel} ${diff >= 0 ? '+' : ''}${diff} (${afterFoe.hp}/${afterFoe.max_hp})`,
    );
  } else if (beforeFoe && !afterFoe && before.in_combat && !after.in_combat) {
    const name = displayCreature(beforeFoe.name, locale);
    if (isCombatDefeatRespawn(events) || after.hp <= 0) {
      parts.push(locale === 'cs' ? 'Porážka hrdiny' : 'Hero defeated');
    } else if (shouldOfferCombatVictory(before.in_combat, after.in_combat, after.hp, events)) {
      parts.push(locale === 'cs' ? `${name} poražen` : `${name} defeated`);
    } else {
      parts.push(locale === 'cs' ? 'Boj ukončen' : 'Combat ended');
    }
  } else if (!beforeFoe && afterFoe) {
    const name = foeName(after, locale);
    parts.push(`${name} ${afterFoe.hp}/${afterFoe.max_hp} ${hpLabel}`);
  }

  if (before.gold !== after.gold) {
    const diff = after.gold - before.gold;
    const goldLabel = locale === 'cs' ? 'Zlato' : 'Gold';
    parts.push(`${goldLabel} ${diff >= 0 ? '+' : ''}${diff} zl`);
  }
  if (after.level > before.level) {
    // XP is a per-level remainder, not a lifetime total. A reset on level-up
    // must never look like lost experience (including multiple levels at once).
    parts.push(locale === 'cs' ? `Úroveň ${after.level}` : `Level ${after.level}`);
  } else if (before.xp !== after.xp) {
    const diff = after.xp - before.xp;
    parts.push(`XP ${diff >= 0 ? '+' : ''}${diff}`);
  }
  const beforeFlags = before.quest_flags ?? {};
  const afterFlags = after.quest_flags ?? {};
  for (const [key, value] of Object.entries(afterFlags)) {
    if (!value || beforeFlags[key] || !MAIN_QUEST_STEP_IDS.has(key)) continue;
    const step = ENGINE_CHAPTER_ONE_QUEST_STEPS.find(row => row.id === key);
    if (!step) continue;
    const prefix = locale === 'cs' ? 'Úkol' : 'Quest';
    parts.push(`${prefix}: ${localizeLabel(step.label)}`);
  }
  return parts.length ? parts.join(' · ') : null;
}
