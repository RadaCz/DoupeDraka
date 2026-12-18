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

/** Play chips: engine ui_suggestions first; otherwise interaction rows from the same package. */
export function playChipRowsFromScenePackage(
  pkg: ScenePackage,
): Array<{ interaction_id: string; label_key: string; action: string; priority: number }> {
  const suggestions = orderedSceneSuggestions(pkg);
  if (suggestions.length > 0) {
    return suggestions.map(s => ({
      interaction_id: s.interaction_id,
      label_key: s.label_key,
      action: s.action,
      priority: s.priority,
    }));
  }
  return (pkg.interactions ?? [])
    .map(ix => {
      const action = ix.suggested_action_text?.trim();
      if (!action) return null;
      return {
        interaction_id: ix.interaction_id,
        label_key: ix.label,
        action,
        priority: 50,
      };
    })
    .filter((row): row is NonNullable<typeof row> => row !== null);
}