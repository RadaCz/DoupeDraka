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
      level_one: ['Magic Missile', 'Burning Hands', 'Shield', 'Detect Magic', 'Sleep'],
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
    expect(picks.level_one_spells).toHaveLength(4);
    expect(picks.level_one_spells).toContain('Magic Missile');
  });
});