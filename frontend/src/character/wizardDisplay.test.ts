import { describe, expect, it } from 'vitest';
import {
  abilityAbbrevKey,
  CS_METRE_SUFFIX,
  formatAbilityIncreaseLabel,
  formatBeyondTrackDistanceFt,
  formatWeaponRangeFromFt,
  formatWizardSpeedFt,
} from './wizardDisplay';

const tCs = (label: string) => {
  const cs: Record<string, string> = {
    STR: 'SIL',
    DEX: 'OBR',
    CON: 'ODL',
    INT: 'INT',
    WIS: 'MDR',
    CHA: 'CHA',
  };
  return cs[label] ?? label;
};

describe('wizardDisplay', () => {
  it('maps catalog foot speeds to Czech metres on race cards', () => {
    expect(formatWizardSpeedFt(30, 'cs')).toBe(`9${CS_METRE_SUFFIX}`);
    expect(formatWizardSpeedFt(25, 'cs')).toBe(`7,5${CS_METRE_SUFFIX}`);
    expect(formatWizardSpeedFt(60, 'cs')).toBe(`18${CS_METRE_SUFFIX}`);
    expect(formatWizardSpeedFt(30, 'en')).toBe('30 ft.');
    expect(formatWizardSpeedFt(15, 'cs')).toBe(`4,5${CS_METRE_SUFFIX}`);
    expect(formatWizardSpeedFt(5, 'cs')).toBe(`1,5${CS_METRE_SUFFIX}`);
  });

  it('uses U+00A0 before m in Czech labels (not an ASCII space)', () => {
    const sample = formatWizardSpeedFt(60, 'cs');
    expect(sample).toContain('\u00A0');
    expect(sample).not.toMatch(/^\d+ m$/);
    expect(`${sample.charAt(sample.length - 2)}${sample.charAt(sample.length - 1)}`).toBe('\u00A0m');
  });

  it('formats weapon range and beyond-track labels via formatWizardSpeedFt', () => {
    expect(formatWeaponRangeFromFt(5, 150, 'cs')).toBe(`1,5${CS_METRE_SUFFIX}/45${CS_METRE_SUFFIX}`);
    expect(formatWeaponRangeFromFt(5, null, 'en')).toBe('5 ft.');
    expect(formatBeyondTrackDistanceFt(60, 'cs')).toBe(`18+${CS_METRE_SUFFIX}`);
    expect(formatBeyondTrackDistanceFt(60, 'en')).toBe('60+ ft');
  });

  it('uses Czech ability abbreviations via i18n keys', () => {
    expect(abilityAbbrevKey('strength')).toBe('STR');
    expect(formatAbilityIncreaseLabel('dexterity', 2, tCs)).toBe('OBR +2');
    expect(formatAbilityIncreaseLabel('constitution', 2, tCs)).toBe('ODL +2');
  });
});