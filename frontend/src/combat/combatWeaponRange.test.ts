import { describe, expect, it } from 'vitest';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { formatWeaponRangeDenial } from './combatWeaponRange';

describe('formatWeaponRangeDenial', () => {
  it('formats melee denial in Czech with formatWizardSpeedFt distances', () => {
    const text = formatWeaponRangeDenial(
      {
        weapon_key: 'mace',
        weapon_type: 'melee',
        normal_ft: 5,
        can_attack: false,
        denial:
          'Mace cannot reach — 120 ft away (melee reach 5 ft). Move closer first.',
      },
      'cs',
      120,
    );
    expect(text).toBe(
      `Palcát nedosáhne — nepřítel je ${formatWizardSpeedFt(120, 'cs')} daleko (dosah na blízko ${formatWizardSpeedFt(5, 'cs')}). Nejdřív se přibliž.`,
    );
  });

  it('passes through English denial', () => {
    const denial = 'Mace cannot reach — 60 ft away (melee reach 5 ft). Move closer first.';
    expect(
      formatWeaponRangeDenial(
        { weapon_key: 'mace', can_attack: false, denial },
        'en',
        60,
      ),
    ).toBe(denial);
  });
});