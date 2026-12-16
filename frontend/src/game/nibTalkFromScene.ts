import type { Character } from '../types';
import { npcTalkActionHintFromScene, npcTalkChipFromSceneHint } from './npcTalkFromScene';

/** Engine-authored Talk verb for Nib (`npcs_present[].talk_action_hint`). */
export function nibTalkActionHintFromScene(character: Character): string | null {
  return npcTalkActionHintFromScene(character, 'nib');
}

export function nibTalkChipFromSceneHint(
  character: Character,
  actionHint: string,
  t: (value: string) => string,
): { label: string; action: string; blurb: string | null } {
  return npcTalkChipFromSceneHint(character, actionHint, t);
}