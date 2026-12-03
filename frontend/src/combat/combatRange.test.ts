import { describe, expect, it } from 'vitest';
import { rangeDisadvantageLabel } from './combatRange';

const tEn = (s: string) => s;
const tCs = (s: string) => {
  if (s === 'Long range — disadvantage on attack') return 'Dlouhý dostřel – útok s nevýhodou.';
  if (s === 'Foe within 5 ft — ranged attack at disadvantage') return 'Nevýhoda: nepřítel je těsně u tebe.';
  return s;
};

describe('combatRange', () => {
  it('labels disadvantage reasons', () => {
    expect(rangeDisadvantageLabel('long range', tEn)).toContain('Long range');
    expect(rangeDisadvantageLabel('ranged in melee', tEn)).toContain('5 ft');
  });

  it('uses Designer #43 Czech copy with short dash for long range', () => {
    expect(rangeDisadvantageLabel('long range', tCs)).toBe('Dlouhý dostřel – útok s nevýhodou.');
    expect(rangeDisadvantageLabel('ranged in melee', tCs)).toBe('Nevýhoda: nepřítel je těsně u tebe.');
  });
});
