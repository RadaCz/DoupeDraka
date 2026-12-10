import { describe, expect, it } from 'vitest';
import { playActionChips, resolveMarketShopChips } from './gameActions';
import type { Character } from '../types';

const t = (s: string) => s;

const base: Character = {
  id: '1',
  name: 'T',
  race: 'human',
  character_class: 'fighter',
  abilities: {},
  level: 1,
  hp: 10,
  max_hp: 10,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 20,
  inventory: [],
  location: 'The Goblin Market',
  in_combat: false,
  spell_slots: {},
  max_spell_slots: {},
  known_spells: [],
  prepared_spells: [],
  spellcasting_ability: 'int',
  difficulty: 'normal',
  tone: 'balanced',
  humor: 'rare',
  verbose: false,
};

const marketOffers = {
  nib_shop_offers: [
    {
      kind: 'buy' as const,
      listing_key: 'healing_potion',
      action: 'buy healing potion',
      display_name: 'Healing Potion (2d4+2 HP)',
      price_gp: 45,
      afford: true,
    },
    {
      kind: 'buy' as const,
      listing_key: 'shortsword_plus_1',
      action: 'buy shortsword +1',
      display_name: 'Shortsword +1',
      price_gp: 95,
      afford: false,
    },
  ],
};

describe('resolveMarketShopChips', () => {
  it('surfaces engine gp prices from nib_shop_offers', () => {
    const chips = resolveMarketShopChips({ ...base, ...marketOffers }, t);
    const potion = chips.find(c => c.action === 'buy healing potion');
    expect(potion?.priceGp).toBe(45);
    expect(potion?.afford).toBe(true);
    const blade = chips.find(c => c.action === 'buy shortsword +1');
    expect(blade?.priceGp).toBe(95);
    expect(blade?.afford).toBe(false);
  });

  it('offers buy at Goblin Market', () => {
    const chips = resolveMarketShopChips(base, t);
    expect(chips.some(c => c.action === 'buy healing potion')).toBe(true);
  });

  it('offers sell when hero carries a potion', () => {
    const chips = resolveMarketShopChips(
      { ...base, inventory: ['healing potion'] },
      t,
    );
    expect(chips.some(c => c.action === 'sell healing potion')).toBe(true);
  });

  it('offers sell for owned gear such as shortsword', () => {
    const chips = resolveMarketShopChips({ ...base, inventory: ['shortsword'] }, t);
    expect(chips.some(c => c.action === 'sell shortsword')).toBe(true);
  });

  it('hides during combat', () => {
    expect(resolveMarketShopChips({ ...base, in_combat: true }, t)).toEqual([]);
  });
});

describe('playActionChips market integration', () => {
  it('includes buy chip at market in legacy mode', () => {
    const chips = playActionChips(base, [], [], t, false, false);
    expect(chips.some(c => c.action === 'buy healing potion')).toBe(true);
  });
});