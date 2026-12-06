import { describe, expect, it } from 'vitest';
import { defaultSpellPicks } from './creation';
import type { CreationMeta } from './creation';

const meta: CreationMeta = {
  standard_array: [15, 14, 13, 12, 10, 8],
  backgrounds: [],
  ability_order: [],
  skill_abilities: {},
  class_skill_picks: {},
  equipment_packages: {},
  personality_fields: [],
  spell_pick_limits: {
    wizard: { cantrips: 3, level_one_known: 4 },
    cleric: { cantrips: 3, level_one_prepared: 4 },
  },
  spell_options: {
    wizard: {
      cantrips: ['Fire Bolt', 'Light', 'Mage Hand'],
      level_one: ['Magic Missile', 'Burning Hands', 'Shield', 'Mage Armor', 'Sleep'],
    },
    cleric: {
      cantrips: ['Sacred Flame', 'Guidance', 'Spare the Dying'],
      level_one: ['Cure Wounds', 'Healing Word', 'Bless', 'Shield of Faith'],
    },
  },
};

describe('defaultSpellPicks', () => {
  it('returns empty for martial classes', () => {
    expect(defaultSpellPicks('fighter', meta)).toEqual({ cantrips: [], level_one_spells: [] });
  });

  it('returns wizard defaults from catalog options', () => {
    const picks = defaultSpellPicks('wizard', meta);
    expect(picks.cantrips).toHaveLength(3);
    expect(picks.cantrips).toEqual(['Fire Bolt', 'Mage Hand', 'Light']);
    expect(picks.level_one_spells).toHaveLength(4);
    expect(picks.level_one_spells).toContain('Magic Missile');
    expect(picks.level_one_spells).not.toContain('Detect Magic');
  });

  it('skips preferred cantrips missing from the pool and still meets the count', () => {
    const sparse: CreationMeta = {
      ...meta,
      spell_options: {
        ...meta.spell_options!,
        wizard: {
          // Light omitted from the allowed pool (engine would also exclude it).
          cantrips: ['Fire Bolt', 'Mage Hand', 'Dancing Lights', 'Prestidigitation'],
          level_one: ['Magic Missile', 'Shield', 'Burning Hands', 'Mage Armor'],
        },
      },
    };
    const picks = defaultSpellPicks('wizard', sparse);
    expect(picks.cantrips).toHaveLength(3);
    expect(picks.cantrips).not.toContain('Light');
    expect(picks.cantrips).toEqual(['Fire Bolt', 'Mage Hand', 'Dancing Lights']);
    expect(picks.cantrips.every(spell => sparse.spell_options!.wizard.cantrips.includes(spell))).toBe(true);
  });

  it('returns cleric preferred cantrips when present in the pool', () => {
    const picks = defaultSpellPicks('cleric', meta);
    expect(picks.cantrips).toEqual(['Guidance', 'Sacred Flame', 'Spare the Dying']);
    expect(picks.level_one_spells).toHaveLength(4);
  });
});
