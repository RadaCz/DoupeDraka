import type { Character, Combatant } from '../types';

const BELL_WARDEN_NAME = /bell warden|strážce zvonu/i;
const CHORUS_EVENT = /combat shift —|bell chorus|sbor zvonů/i;

export function isBellWardenCombatant(combatant: Combatant | null | undefined): combatant is Combatant {
  if (!combatant) return false;
  if (combatant.template_key === 'bell_warden') return true;
  return BELL_WARDEN_NAME.test(String(combatant.name ?? ''));
}

export function streamMentionsBellChorus(events: string[]): boolean {
  const blob = events.join('\n');
  return CHORUS_EVENT.test(blob);
}

/** Merge engine Bell Chorus phase into the streamed character snapshot (no HP-based guessing). */
export function mergeBellWardenChorusFromTurn(
  previous: Character,
  incoming: Character,
  events: string[],
  classFacts?: { boss_phase?: number; bell_warden_phase?: string } | null,
): Character {
  const chorusFromEngine = classFacts?.boss_phase === 2 || streamMentionsBellChorus(events);
  if (!chorusFromEngine) return incoming;

  const streamCombatant = incoming.combatant;
  const fallbackCombatant = previous.combatant;
  const combatant = streamCombatant ?? fallbackCombatant;
  if (!isBellWardenCombatant(combatant)) return incoming;

  const mergedCombatant: Combatant = streamCombatant
    ? {
        ...streamCombatant,
        template_key: streamCombatant.template_key ?? 'bell_warden',
        boss_phase: 2,
      }
    : {
        ...combatant,
        template_key: combatant.template_key ?? 'bell_warden',
        boss_phase: 2,
      };

  let merged: Character = { ...incoming, combatant: mergedCombatant };

  // Same-turn chorus + lethal: engine may clear combat before the UI paints phase II.
  if (!incoming.in_combat && previous.in_combat && streamMentionsBellChorus(events)) {
    merged = { ...merged, in_combat: true };
  }

  return merged;
}