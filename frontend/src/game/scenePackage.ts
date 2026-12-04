import type { Character, ScenePackage, ScenePackageUiSuggestion } from '../types';

/** Must match ``app/director/chapter_one_scenes.SUPPORTED_LOCATIONS``. */
export const SCENE_PACKAGE_SLICE_LOCATIONS = new Set([
  'The Vault of Echoes',
  'The Forgotten Crypt',
  'The Shrine of the Forgotten',
]);

export function scenePackageForCharacter(character: Character): ScenePackage | null {
  const pkg = character.scene_package;
  if (!pkg || pkg.schema_version !== 1) return null;
  if (!SCENE_PACKAGE_SLICE_LOCATIONS.has(character.location)) return null;
  if (pkg.location_id !== character.location) return null;
  if (!Array.isArray(pkg.ui_suggestions)) return null;
  return pkg;
}

export function orderedSceneSuggestions(pkg: ScenePackage): ScenePackageUiSuggestion[] {
  return [...pkg.ui_suggestions].sort((a, b) => b.priority - a.priority);
}