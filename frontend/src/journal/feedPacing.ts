import type { JournalEvent } from '../types';
import type { Locale } from '../i18n';
import { hasStructuredResolutionBeats } from './chronicle';

function normalizeAction(action: string): string {
  return action.trim().toLowerCase();
}

/**
 * Play-feed collapse is identity-only. Similar prose, actions, or rolls can belong
 * to distinct turns; only two representations with the same event ID are one beat.
 */
export function collapseAdjacentPlayFeedDuplicates(
  events: JournalEvent[],
  locale: Locale,
): JournalEvent[] {
  if (events.length < 2) return events;
  const out: JournalEvent[] = [];
  const indexById = new Map<number, number>();
  for (const event of events) {
    const existingIndex = indexById.get(event.id);
    if (existingIndex !== undefined) {
      const current = out[existingIndex];
      const eventHasResolution = hasStructuredResolutionBeats(event);
      const currentHasResolution = hasStructuredResolutionBeats(current);
      out[existingIndex] = {
        ...current,
        ...(event.result.trim().length > current.result.trim().length ? { result: event.result } : {}),
        ...(eventHasResolution && !currentHasResolution ? { resolution: event.resolution } : {}),
      };
      continue;
    }
    indexById.set(event.id, out.length);
    out.push(event);
  }
  void locale; // Locale is retained in the API for existing callers; identity is locale-independent.
  return out;
}

/** Visible turn boundary between chronicle beats on the Play feed. */
export function isPlayFeedTurnBoundary(
  previous: JournalEvent | undefined,
  next: JournalEvent,
): boolean {
  if (!previous) return false;
  if (normalizeAction(previous.action) !== normalizeAction(next.action)) return true;
  const ta = Date.parse(previous.created_at);
  const tb = Date.parse(next.created_at);
  if (Number.isFinite(ta) && Number.isFinite(tb) && tb - ta > 180_000) return true;
  return false;
}
