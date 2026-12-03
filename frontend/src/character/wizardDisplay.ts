import type { Locale } from '../i18n';

/** Non-breaking space before Czech metre suffix (prevents mid-value wraps in combat UI). */
export const CS_METRE_SUFFIX = '\u00A0m';

/** Czech distance labels — API/engine values stay in feet (5 ft = 1,5 m). */
const WIZARD_DISTANCE_CS_M: Record<number, string> = {
  30: `9${CS_METRE_SUFFIX}`,
  25: `7,5${CS_METRE_SUFFIX}`,
  60: `18${CS_METRE_SUFFIX}`,
};

function formatFeetAsDistance(ft: number, locale: Locale): string {
  if (locale === 'cs') {
    const mapped = WIZARD_DISTANCE_CS_M[ft];
    if (mapped) return mapped;
    const meters = ft * 0.3;
    const label = Number.isInteger(meters)
      ? String(meters)
      : meters.toLocaleString('cs', { maximumFractionDigits: 1 });
    return `${label}${CS_METRE_SUFFIX}`;
  }
  return `${ft} ft.`;
}

export function formatWizardSpeedFt(speedFt: number, locale: Locale): string {
  return formatFeetAsDistance(speedFt, locale);
}

/** Weapon normal/long reach for combat tactics strip (values stay ft in engine). */
export function formatWeaponRangeFromFt(
  normalFt: number,
  longFt: number | null | undefined,
  locale: Locale,
): string {
  if (locale !== 'cs') {
    const suffix = longFt != null && longFt !== normalFt ? `/${longFt}` : '';
    return `${normalFt}${suffix} ft.`;
  }
  const normal = formatWizardSpeedFt(normalFt, locale);
  if (longFt != null && longFt !== normalFt) {
    return `${normal}/${formatWizardSpeedFt(longFt, locale)}`;
  }
  return normal;
}

/** Battlefield track cap label when foe is farther than the visual scale (e.g. 60+ ft → 18+ m). */
export function formatBeyondTrackDistanceFt(maxFt: number, locale: Locale): string {
  if (locale !== 'cs') return `${maxFt}+ ft`;
  return formatWizardSpeedFt(maxFt, locale).replace(new RegExp(`${CS_METRE_SUFFIX}$`), `+${CS_METRE_SUFFIX}`);
}

const ABILITY_EN_ABBR: Record<string, string> = {
  strength: 'STR',
  dexterity: 'DEX',
  constitution: 'CON',
  intelligence: 'INT',
  wisdom: 'WIS',
  charisma: 'CHA',
};

export function abilityAbbrevKey(ability: string): string {
  return ABILITY_EN_ABBR[ability] ?? ability.slice(0, 3).toUpperCase();
}

export function formatAbilityIncreaseLabel(
  ability: string,
  value: number,
  t: (label: string) => string,
): string {
  return `${t(abilityAbbrevKey(ability))} +${value}`;
}

export function formatAbilityIncreases(
  values: Record<string, number>,
  t: (label: string) => string,
): string {
  return Object.entries(values)
    .map(([ability, value]) => formatAbilityIncreaseLabel(ability, value, t))
    .join(' · ');
}