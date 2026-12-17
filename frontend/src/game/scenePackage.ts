import type { Character, ScenePackage, ScenePackageUiSuggestion } from '../types';

/** Chapter One locations with ScenePackage (must match ``app/engine/locations.py``). */
export const CHAPTER_ONE_SCENE_LOCATIONS = new Set([
  'The Whispering Cellar',
  'The Sunken Corridor',
  'The Shrine of the Forgotten',
  'The Goblin Market',
  'The Moonbroken Landing',
  'The Soft Ledger Cut',
  'The North Brass Yard',
  'The Broken Moon Wharf',
  'The Vault of Echoes',
  "The Bell Warden's Pit",
  'The Forgotten Crypt',
  'The Bandit Camp',
  'The Underground River',
]);

const ACTIVE_CONTENT_VERSIONS = new Set(['chapter_one_v1', 'chapter_one_slice_v1']);

export function scenePackageForCharacter(character: Character): ScenePackage | null {
  const pkg = character.scene_package;
  if (!pkg || pkg.schema_version !== 1) return null;
  if (!CHAPTER_ONE_SCENE_LOCATIONS.has(character.location)) return null;
  if (!ACTIVE_CONTENT_VERSIONS.has(pkg.content_version)) return null;
  if (pkg.location_id !== character.location) return null;
  if (!Array.isArray(pkg.ui_suggestions)) return null;
  return pkg;
}

export function orderedSceneSuggestions(pkg: ScenePackage): ScenePackageUiSuggestion[] {
  return [...pkg.ui_suggestions].sort((a, b) => b.priority - a.priority);
}