import { describe, expect, it } from 'vitest';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { formatSpellRangeDenial, spellRangeRow, type CombatSpellTacticRow } from './combatSpellRange';
import type { Character } from '../types';

const t = (s: string) => {
  if (s === 'Sacred Flame') return 'Posvátný plamen';
  if (s === 'Burning Hands') return 'Hořící ruce';
  return s;
};

describe('combatSpellRange', () => {
  const character = {
    combat_tactics: {
      distance_ft: 120,
      spells: [
        {
          name: 'Sacred Flame',
          range_ft: 60,
          can_cast: false,
          denial: 'Sacred Flame has a range of 60 ft. The enemy is 120 ft away.',
        },
        {
          name: 'Fire Bolt',
          range_ft: 120,
          can_cast: true,
          denial: null,
        },
      ],
    },
  } as Character;

  it('finds spell row by name', () => {
    expect(spellRangeRow(character, 'sacred flame')?.can_cast).toBe(false);
  });

  it('formats Czech denial with engine distance in meters', () => {
    const row = spellRangeRow(character, 'Sacred Flame')!;
    const text = formatSpellRangeDenial(row, 'cs', t, 120);
    expect(text).toBe(
      `Posvátný plamen má dosah ${formatWizardSpeedFt(60, 'cs')}. Nepřítel je ${formatWizardSpeedFt(120, 'cs')} daleko.`,
    );
  });

  it('formats Czech denial without distance as range-only', () => {
    const row = spellRangeRow(character, 'Sacred Flame')!;
    const text = formatSpellRangeDenial(row, 'cs', t, undefined);
    expect(text).toBe(`Posvátný plamen má dosah ${formatWizardSpeedFt(60, 'cs')}.`);
    expect(text).not.toMatch(/Nepřítel/);
  });

  it('formats Burning Hands cone denial in Czech without generic reach copy', () => {
    const row: CombatSpellTacticRow = {
      name: 'Burning Hands',
      range_ft: 15,
      can_cast: false,
      denial: 'Burning Hands has a range of 15 ft. The enemy is 60 ft away.',
    };
    const cone = `Hořící ruce zasáhnou jen do ${formatWizardSpeedFt(15, 'cs')} od tebe.`;
    expect(formatSpellRangeDenial(row, 'cs', t, 60)).toBe(cone);
    expect(formatSpellRangeDenial(row, 'cs', t, undefined)).toBe(cone);
  });
});