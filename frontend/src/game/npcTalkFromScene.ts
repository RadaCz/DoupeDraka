import type { Character } from '../types';
import { scenePackageForCharacter } from './scenePackage';

const LOCATION_NPC: Record<string, string> = {
  'The Shrine of the Forgotten': 'caldus',
  'The Goblin Market': 'nib',
  'The Sunken Corridor': 'mara',
};

/** Engine-authored Talk verb (`npcs_present[].talk_action_hint`). */
export function npcTalkActionHintFromScene(character: Character, npcId?: string): string | null {
  const resolvedId = npcId ?? LOCATION_NPC[character.location ?? ''];
  if (!resolvedId) return null;
  const pkg = scenePackageForCharacter(character);
  const npc = pkg?.npcs_present?.find(row => row.npc_id === resolvedId);
  if (!npc?.talk_available) return null;
  const hint = (npc.talk_action_hint ?? '').trim();
  return hint || null;
}

function interactionForTalkAction(character: Character, action: string) {
  const pkg = scenePackageForCharacter(character);
  if (!pkg?.interactions?.length) return null;
  const needle = action.toLowerCase();
  return pkg.interactions.find(
    ix => (ix.suggested_action_text ?? '').trim().toLowerCase() === needle,
  ) ?? null;
}

/** Presentation-only chip from server hint + optional interaction label/summary. */
export function npcTalkChipFromSceneHint(
  character: Character,
  actionHint: string,
  t: (value: string) => string,
): { label: string; action: string; blurb: string | null } {
  const action = actionHint.trim();
  const ix = interactionForTalkAction(character, action);
  if (ix?.label) {
    return {
      label: t(ix.label),
      action: ix.suggested_action_text?.trim() || action,
      blurb: ix.outcomes_summary?.trim() ? t(ix.outcomes_summary.trim()) : null,
    };
  }
  if (action.includes('; bluff')) {
    return { label: t('Bluff Nib'), action, blurb: null };
  }
  if (action.includes('; threaten')) {
    return { label: t('Threaten Nib'), action, blurb: null };
  }
  if (action.startsWith('trade the Shrine')) {
    return {
      label: t('Trade the bandit ledger for the shrine bell'),
      action,
      blurb: null,
    };
  }
  if (action.startsWith('confront Nib with the broken-moon')) {
    return {
      label: t('Show Nib the broken-moon token'),
      action,
      blurb: null,
    };
  }
  if (/^ask nib about the shrine bell$/i.test(action)) {
    return { label: t('Persuade Nib'), action, blurb: null };
  }
  if (/^return the shrine bell to caldus$/i.test(action)) {
    return { label: t('Return the shrine bell'), action, blurb: null };
  }
  if (/vault of echoes/i.test(action)) {
    return { label: t('Ask Caldus about the Vault'), action, blurb: null };
  }
  if (/bell warden/i.test(action)) {
    return { label: t('Tell Caldus the Warden fell'), action, blurb: null };
  }
  if (/shrine bell/i.test(action) && /caldus|talk to caldus/i.test(action)) {
    return { label: t('Talk to Caldus about the shrine bell'), action, blurb: null };
  }
  if (/^talk to nib$/i.test(action)) {
    return { label: t('Talk to Nib'), action, blurb: null };
  }
  if (/^ask mara about the deeper pulse$/i.test(action)) {
    return { label: t('Ask Mara about the deeper pulse'), action, blurb: null };
  }
  if (/^ask mara about the silt-heart$/i.test(action)) {
    return { label: t('Ask Mara about the silt-heart'), action, blurb: null };
  }
  if (/^ask mara about the brass token$/i.test(action)) {
    return { label: t('Ask Mara about the brass token'), action, blurb: null };
  }
  if (/^ask mara about the wet footprints$/i.test(action)) {
    return { label: t('Ask Mara about the wet footprints'), action, blurb: null };
  }
  if (/^ask mara about the pilgrim pier$/i.test(action)) {
    return { label: t('Ask Mara about the pilgrim pier'), action, blurb: null };
  }
  if (/^talk to mara$/i.test(action) || /ask mara/i.test(action)) {
    return { label: t('Talk to Mara'), action, blurb: null };
  }
  if (/^talk to caldus$/i.test(action)) {
    return { label: t('Talk to Caldus'), action, blurb: null };
  }
  return { label: t('Talk'), action, blurb: null };
}