import type { JournalEvent } from '../types';
import { normalizeJournalToken } from '../journalDisplay';

function locationKey(name: string): string {
  const normalized = normalizeJournalToken(name);
  if (normalized.startsWith('the ')) {
    return normalized.slice(4);
  }
  return normalized;
}

export function travelTailFromAction(action: string): string | null {
  const trimmed = action.trim();
  const match = trimmed.match(
    /^(?:travel|go|head|move|cestuj|jdi|vydej se)\s+(?:to|do|k)\s+(.+?)[.!?]*$/i,
  );
  return match ? match[1].trim() : null;
}

export function isTravelFailureMessage(result: string): boolean {
  return /that route is not open|cannot find a known route|path is still sealed|cannot reach this place|this path is not open/i.test(
    result,
  );
}

export function isSuccessfulTravelTo(result: string, goalKey: string): boolean {
  const match = result.match(/You travel to ([^.]+)/i);
  if (!match) return false;
  return locationKey(match[1]) === goalKey;
}

/**
 * Hide failed travel beats that no longer describe the hero's situation (resume / Play feed).
 * Presentation-only — persisted chronicle rows are unchanged.
 */
export function filterObsoleteTravelFailures(
  events: JournalEvent[],
  currentLocation: string | undefined,
): JournalEvent[] {
  if (!currentLocation || events.length === 0) return events;
  const currentKey = locationKey(currentLocation);

  return events.filter((event, index) => {
    const tail = travelTailFromAction(event.action ?? '');
    if (!tail || !isTravelFailureMessage(event.result)) {
      return true;
    }
    const goalKey = locationKey(tail);
    if (goalKey === currentKey) {
      return false;
    }
    const later = events.slice(index + 1);
    if (later.some(other => isSuccessfulTravelTo(other.result, goalKey))) {
      return false;
    }
    return true;
  });
}