import type { Character } from '../types';
import { scenePackageForCharacter } from './scenePackage';

/** Engine-authored Talk verb for Nib (`npcs_present[].talk_action_hint`). */
export function nibTalkActionHintFromScene(character: Character): string | null {
  const pkg = scenePackageForCharacter(character);
  const nib = pkg?.npcs_present?.find(row => row.npc_id === 'nib');
  if (!nib?.talk_available) return null;
  const hint = (nib.talk_action_hint ?? '').trim();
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
export function nibTalkChipFromSceneHint(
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
  if (/^talk to nib$/i.test(action)) {
    return { label: t('Talk to Nib'), action, blurb: null };
  }
  return { label: t('Talk to Nib'), action, blurb: null };
}