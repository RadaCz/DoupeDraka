import type { Locale } from '../i18n';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { displayInventoryLabel } from '../i18n/gameDisplay';

const MELEE_REACH_FT = 5;

export interface WeaponRangeFacts {
  weapon_key?: string;
  weapon_type?: string;
  normal_ft?: number;
  long_ft?: number | null;
  can_attack?: boolean;
  distance_ft?: number;
  denial?: string;
}

function capitalizeCs(label: string): string {
  if (!label) return label;
  return label.charAt(0).toUpperCase() + label.slice(1);
}

function isRangedWeapon(wr: WeaponRangeFacts): boolean {
  if (wr.weapon_type === 'ranged') return true;
  const normal = wr.normal_ft ?? MELEE_REACH_FT;
  const longFt = wr.long_ft;
  return typeof longFt === 'number' && longFt > normal;
}

/** One-line denial for action deck / status (detail in tactical hint or expand). */
export function formatWeaponRangeDenialShort(
  wr: WeaponRangeFacts,
  locale: Locale,
  distanceFt?: number | null,
): string {
  const dist =
    typeof distanceFt === 'number' && Number.isFinite(distanceFt)
      ? distanceFt
      : typeof wr.distance_ft === 'number'
        ? wr.distance_ft
        : null;
  if (locale === 'cs') {
    const distLabel = typeof dist === 'number' ? formatWizardSpeedFt(dist, locale) : '—';
    return `Mimo dosah (${distLabel}). Přibliž se.`;
  }
  const distEn = typeof dist === 'number' ? `${dist} ft` : '—';
  return `Out of reach (${distEn}). Close in.`;
}

/** Full denial copy for tooltips and expanded panels. */
export function formatWeaponRangeDenialDetail(
  wr: WeaponRangeFacts,
  locale: Locale,
  distanceFt?: number | null,
): string {
  return formatWeaponRangeDenial(wr, locale, distanceFt);
}

/** Czech/EN player copy from API weapon_range facts (engine denial stays EN). */
export function formatWeaponRangeDenial(
  wr: WeaponRangeFacts,
  locale: Locale,
  distanceFt?: number | null,
): string {
  if (locale === 'en' && wr.denial) return wr.denial;
  if (wr.can_attack !== false) return wr.denial ?? '';

  const dist =
    typeof distanceFt === 'number' && Number.isFinite(distanceFt)
      ? distanceFt
      : typeof wr.distance_ft === 'number'
        ? wr.distance_ft
        : null;

  const weaponKey = wr.weapon_key ?? 'weapon';
  const weaponLabel =
    locale === 'cs' ? capitalizeCs(displayInventoryLabel(weaponKey, locale)) : weaponKey;

  if (locale === 'cs') {
    if (!isRangedWeapon(wr) && typeof dist === 'number') {
      const distLabel = formatWizardSpeedFt(dist, locale);
      const reachLabel = formatWizardSpeedFt(MELEE_REACH_FT, locale);
      return `${weaponLabel} nedosáhne — nepřítel je ${distLabel} daleko (dosah na blízko ${reachLabel}). Nejdřív se přibliž.`;
    }
    if (isRangedWeapon(wr) && typeof dist === 'number' && typeof wr.long_ft === 'number') {
      const distLabel = formatWizardSpeedFt(dist, locale);
      const maxLabel = formatWizardSpeedFt(wr.long_ft, locale);
      return `Nepřítel je ${distLabel} daleko — mimo maximální dosah zbraně ${weaponLabel} (${maxLabel}).`;
    }
  }

  return wr.denial ?? '';
}