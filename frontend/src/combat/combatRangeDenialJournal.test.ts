import { describe, expect, it } from 'vitest';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { localizeCombatRangeDenialLine } from './combatRangeDenialJournal';
import { presentEngineEventLine } from '../i18n/gameDisplay';

describe('localizeCombatRangeDenialLine', () => {
  it('localizes Fire Bolt spell denial at 121 ft for journal stream', () => {
    const en = 'Fire Bolt has a range of 120 ft. The enemy is 121 ft away.';
    const cs = localizeCombatRangeDenialLine(en, 'cs');
    expect(cs).toBe(
      `Ohnivý paprsek má dosah ${formatWizardSpeedFt(120, 'cs')}. Nepřítel je ${formatWizardSpeedFt(121, 'cs')} daleko.`,
    );
    expect(presentEngineEventLine(en, 'cs')).toBe(cs);
  });

  it('localizes melee weapon denial', () => {
    const en = 'Shortsword cannot reach — 60 ft away (melee reach 5 ft). Move closer first.';
    const cs = localizeCombatRangeDenialLine(en, 'cs');
    expect(cs).toContain('Krátký meč');
    expect(cs).toContain(formatWizardSpeedFt(60, 'cs'));
    expect(cs).toContain(formatWizardSpeedFt(5, 'cs'));
  });
});