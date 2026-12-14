import type { Character } from '../types';

export interface LevelUpNotice {
  level: number;
  hpGained: number;
  levelUpGained?: boolean;
  classFeatures?: string[];
  classFeaturesDeferred?: string[];
  spellSlotSummary?: string;
  abilityScoreImprovements?: AbilityScoreImprovementFact[];
  constitutionHpGain?: number;
  armorClassBefore?: number;
  armorClassAfter?: number;
}

export interface AbilityScoreImprovementFact {
  ability: string;
  before_score: number;
  after_score: number;
  before_modifier: number;
  after_modifier: number;
}

export interface LevelUpFacts {
  new_level?: number;
  hp_gained?: number;
  class_features_gained?: string[];
  class_features_deferred?: string[];
  max_spell_slots?: Record<string, number>;
  ability_score_improvements?: AbilityScoreImprovementFact[];
  constitution_hp_gain?: number;
  armor_class_before?: number;
  armor_class_after?: number;
}

const DEFEAT_EVENT_PREFIX = 'Defeated in combat.';

export function isCombatDefeatRespawn(events: string[]): boolean {
  return events.some((line) => line.startsWith(DEFEAT_EVENT_PREFIX));
}

export function noticeFromLevelUp(
  before: Character,
  after: Character,
  facts?: LevelUpFacts | null,
): LevelUpNotice | null {
  const spellSlotSummary = formatSpellSlotSummary(facts?.max_spell_slots ?? after.max_spell_slots);
  const abilityScoreImprovements = facts?.ability_score_improvements?.length
    ? [...facts.ability_score_improvements]
    : undefined;
  const hasLevelUp = typeof facts?.new_level === 'number' || after.level > before.level;
  if (!hasLevelUp && !abilityScoreImprovements?.length) return null;

  const hpGained = typeof facts?.hp_gained === 'number'
    ? facts.hp_gained
    : typeof facts?.constitution_hp_gain === 'number'
      ? facts.constitution_hp_gain
      : Math.max(0, after.max_hp - before.max_hp);
  const notice: LevelUpNotice = {
    level: typeof facts?.new_level === 'number' ? facts.new_level : after.level,
    hpGained,
  };
  if (!hasLevelUp) notice.levelUpGained = false;
  if (typeof facts?.new_level === 'number') {
    notice.classFeatures = facts.class_features_gained?.length
      ? [...facts.class_features_gained]
      : undefined;
    notice.spellSlotSummary = spellSlotSummary;
  } else if (hasLevelUp) {
    notice.spellSlotSummary = spellSlotSummary;
  }
  if (facts?.class_features_deferred?.length) {
    notice.classFeaturesDeferred = [...facts.class_features_deferred];
  }
  if (abilityScoreImprovements) notice.abilityScoreImprovements = abilityScoreImprovements;
  if (typeof facts?.constitution_hp_gain === 'number') notice.constitutionHpGain = facts.constitution_hp_gain;
  if (typeof facts?.armor_class_before === 'number') notice.armorClassBefore = facts.armor_class_before;
  if (typeof facts?.armor_class_after === 'number') notice.armorClassAfter = facts.armor_class_after;
  return notice;
}

function formatSpellSlotSummary(slots?: Record<string, number>): string | undefined {
  if (!slots || Object.keys(slots).length === 0) return undefined;
  return Object.entries(slots)
    .sort(([a], [b]) => Number(a) - Number(b))
    .map(([level, count]) => `L${level}×${count}`)
    .join(', ');
}
