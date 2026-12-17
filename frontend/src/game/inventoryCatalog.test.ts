import { describe, expect, it } from 'vitest';
import { inventoryItemCategory, inventoryItemMeta } from './inventoryCatalog';

describe('inventoryItemCategory', () => {
  it('classifies weapons and consumables for inventory UI', () => {
    expect(inventoryItemCategory('healing potion')).toBe('consumable');
    expect(inventoryItemCategory('Muted brass dust')).toBe('consumable');
    expect(inventoryItemCategory('shortsword +1')).toBe('weapon');
    expect(inventoryItemCategory("traveler's clothes")).toBe('gear');
  });
});

describe('inventoryItemMeta echo residue', () => {
  it('names Echo warning charm and muted brass dust for inventory use', () => {
    expect(inventoryItemMeta('Echo warning charm').nameKey).toBe('Echo warning charm');
    expect(inventoryItemMeta('Muted brass dust').nameKey).toBe('Muted brass dust');
  });
});
