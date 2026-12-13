import type { TurnResolution } from '../types';

export type CombatStrikeCue = 'crit' | 'hit' | 'miss';

function outcomeToCue(outcome: string | undefined): CombatStrikeCue | null {
  const o = (outcome ?? '').toLowerCase();
  if (o === 'critical_hit') return 'crit';
  if (o === 'hit') return 'hit';
  if (o === 'miss' || o === 'critical_miss') return 'miss';
  return null;
}

/** Prefer structured resolution beats; fall back to narration text from the engine stream. */
export function combatStrikeCueFromTurn(
  resolution: TurnResolution | null | undefined,
  narrationBlob: string,
): CombatStrikeCue | null {
  const beats = resolution?.beats;
  if (beats?.length) {
    for (const beat of beats) {
      if (beat.kind !== 'attack') continue;
      const cue = outcomeToCue(beat.outcome);
      if (cue) return cue;
    }
  }
  return combatStrikeCueFromNarration(narrationBlob);
}

export function combatStrikeCueFromNarration(blob: string): CombatStrikeCue | null {
  const text = blob.trim();
  if (!text) return null;
  if (/critical hit/i.test(text)) return 'crit';
  if (/critical miss\b|— miss\.|\bmisses\b|— miss\b/i.test(text)) return 'miss';
  if (/— hit\.|— hit\b|attack roll:.*\bhit\b/i.test(text)) return 'hit';
  return null;
}