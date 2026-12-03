import type { Locale } from '../i18n';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { displayInventoryLabel, displaySpell } from '../i18n/gameDisplay';
import { formatSpellRangeDenial, type CombatSpellTacticRow } from './combatSpellRange';

const MELEE_DENIAL =
  /^(.+?) cannot reach — (\d+) ft away \(melee reach (\d+) ft\)\. Move closer first\.?$/i;
const RANGED_MAX_DENIAL =
  /^Target is (\d+) ft away — beyond (.+?) maximum range \((\d+) ft\)\.?$/i;
const SPELL_DENIAL =
  /^(.+?) has a range of (\d+) ft\. The enemy is (\d+) ft away\.?$/i;

function capitalizeCs(label: string): string {
  if (!label) return label;
  return label.charAt(0).toUpperCase() + label.slice(1);
}

/** Journal / stream facts: engine EN denial → localized copy (cs UI). */
export function localizeCombatRangeDenialLine(line: string, locale: Locale): string | null {
  if (locale !== 'cs') return null;
  const trimmed = line.trim();

  const spellMatch = SPELL_DENIAL.exec(trimmed);
  if (spellMatch) {
    const [, spellName, rangeFt, distanceFt] = spellMatch;
    const row: CombatSpellTacticRow = {
      name: spellName.trim(),
      range_ft: Number.parseInt(rangeFt, 10),
      can_cast: false,
      denial: trimmed,
    };
    return formatSpellRangeDenial(row, 'cs', key => displaySpell(key, 'cs'), Number.parseInt(distanceFt, 10));
  }

  const meleeMatch = MELEE_DENIAL.exec(trimmed);
  if (meleeMatch) {
    const [, weaponEn, distanceFt, reachFt] = meleeMatch;
    const weaponLabel = capitalizeCs(displayInventoryLabel(weaponEn.trim(), 'cs'));
    const distLabel = formatWizardSpeedFt(Number.parseInt(distanceFt, 10), 'cs');
    const reachLabel = formatWizardSpeedFt(Number.parseInt(reachFt, 10), 'cs');
    return `${weaponLabel} nedosáhne — nepřítel je ${distLabel} daleko (dosah na blízko ${reachLabel}). Nejdřív se přibliž.`;
  }

  const rangedMatch = RANGED_MAX_DENIAL.exec(trimmed);
  if (rangedMatch) {
    const [, distanceFt, weaponEn, longFt] = rangedMatch;
    const weaponLabel = capitalizeCs(displayInventoryLabel(weaponEn.trim(), 'cs'));
    const distLabel = formatWizardSpeedFt(Number.parseInt(distanceFt, 10), 'cs');
    const maxLabel = formatWizardSpeedFt(Number.parseInt(longFt, 10), 'cs');
    return `Nepřítel je ${distLabel} daleko — mimo maximální dosah zbraně ${weaponLabel} (${maxLabel}).`;
  }

  return null;
}