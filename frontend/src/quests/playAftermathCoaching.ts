import type { Character } from '../types';
import { optionalLeads } from './adventureChronicle';

/** First optional-lead card Play should coach toward when the engine timeline is idle. */
export function firstActionablePlayLead(
  character: Character,
): { label: string; hint: string } | null {
  const card = optionalLeads(character).find(entry => entry.status === 'actionable');
  if (!card) return null;
  return { label: card.titleKey, hint: card.bodyKey };
}