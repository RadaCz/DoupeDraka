/**
 * Inventory labels the engine can wield — mirrors `app/engine/equipment.INVENTORY_GEAR`
 * weapon entries (definition key present; excludes ammo/consumables).
 */
export const WIELDABLE_INVENTORY_LABELS = new Set([
  'shortsword +1',
  'shortsword',
  'scimitar',
  'longsword',
  'rapier',
  'mace',
  'dagger',
  'longbow',
  'shortbow',
  'light crossbow',
  'heavy crossbow',
  'javelin',
  'spear',
  'handaxe',
  'quarterstaff',
]);

export function isWieldableInventoryLabel(label: string): boolean {
  return WIELDABLE_INVENTORY_LABELS.has(label.toLowerCase().trim());
}