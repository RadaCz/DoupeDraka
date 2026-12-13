import type { JournalEvent } from '../types';
import type { Locale } from '../i18n';
import {
  hasStructuredResolutionBeats,
  narrationProseFromJournalEvent,
  storySnippetFromJournalEvent,
} from './chronicle';

function normalizeAction(action: string): string {
  return action.trim().toLowerCase();
}

function eventRichness(event: JournalEvent): number {
  const proseLen = narrationProseFromJournalEvent(event, 'en').length;
  const resultLen = event.result.trim().length;
  const structured = hasStructuredResolutionBeats(event) ? 120 : 0;
  return proseLen * 3 + resultLen + structured;
}

/**
 * Play-feed collapse: drop adjacent echo rows after SSE refresh or mechanic→prose streaming.
 * Presentation only — does not mutate persisted journal data.
 */
export function collapseAdjacentPlayFeedDuplicates(
  events: JournalEvent[],
  locale: Locale,
): JournalEvent[] {
  if (events.length < 2) return events;
  const out: JournalEvent[] = [];
  for (const event of events) {
    const prev = out[out.length - 1];
    if (prev) {
      const prevSnippet = storySnippetFromJournalEvent(prev, locale).trim().toLowerCase();
      const nextSnippet = storySnippetFromJournalEvent(event, locale).trim().toLowerCase();
      if (prevSnippet && nextSnippet && prevSnippet === nextSnippet) {
        out[out.length - 1] = event.id >= prev.id ? event : prev;
        continue;
      }
      const sameAction = normalizeAction(prev.action) === normalizeAction(event.action);
      const ta = Date.parse(prev.created_at);
      const tb = Date.parse(event.created_at);
      const closeInTime = Number.isFinite(ta) && Number.isFinite(tb) && Math.abs(tb - ta) < 120_000;
      if (sameAction && closeInTime) {
        const prevProse = Boolean(narrationProseFromJournalEvent(prev, locale).trim());
        const nextProse = Boolean(narrationProseFromJournalEvent(event, locale).trim());
        if (prevProse && !nextProse && eventRichness(prev) >= eventRichness(event)) {
          continue;
        }
        if (!prevProse && nextProse) {
          out[out.length - 1] = event;
          continue;
        }
        if (!prevSnippet && !nextSnippet && eventRichness(event) <= eventRichness(prev)) {
          continue;
        }
      }
    }
    out.push(event);
  }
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