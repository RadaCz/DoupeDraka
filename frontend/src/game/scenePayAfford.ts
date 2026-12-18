import type { Character } from '../types';

export function sceneUiSuggestion(character: Character, interactionId: string) {
  const rows = character.scene_package?.ui_suggestions;
  if (!Array.isArray(rows)) return undefined;
  return rows.find(row => row.interaction_id === interactionId);
}

export function scenePayPriceGp(character: Character, interactionId: string): number | undefined {
  const price = sceneUiSuggestion(character, interactionId)?.price_gp;
  return typeof price === 'number' ? price : undefined;
}

export function scenePayAffordable(character: Character, interactionId: string): boolean | undefined {
  const afford = sceneUiSuggestion(character, interactionId)?.afford;
  return typeof afford === 'boolean' ? afford : undefined;
}