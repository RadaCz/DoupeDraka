import type { Locale } from './i18n';
import { presentEngineEventLine } from './i18n/gameDisplay';
import { presentNarrationProse } from './i18n/narrationPresent';
import type { JournalEvent } from './types';

/** Journal result blob: story first; hide mechanics until narrator prose exists. */
export function formatJournalStreamResult(
  narration: string,
  facts: string[],
  locale: Locale = 'en',
): string {
  const prose = presentNarrationProse(narration.trim(), locale);
  const mechanics = facts.map(fact => presentEngineEventLine(fact.trim(), locale)).join('\n').trim();
  // Show engine facts immediately even while narration is still empty so combat
  // miss/hit lines are visible before the storyteller finishes streaming.
  if (!prose) {
    return mechanics;
  }
  return mechanics ? `${prose}\n\n${mechanics}` : prose;
}

/** Deduplicate representations only when they share the authoritative event ID. */
export function dedupeJournalEvents(events: JournalEvent[]): JournalEvent[] {
  const indexById = new Map<number, number>();
  const ordered: JournalEvent[] = [];
  for (const event of events) {
    const index = indexById.get(event.id);
    if (index !== undefined) {
      const current = ordered[index];
      const incomingHasResolution = Boolean(event.resolution?.beats?.length);
      const currentHasResolution = Boolean(current.resolution?.beats?.length);
      ordered[index] = {
        ...current,
        ...(event.result.trim().length > current.result.trim().length ? { result: event.result } : {}),
        ...(incomingHasResolution && !currentHasResolution ? { resolution: event.resolution } : {}),
        ...(current.client_event_id === undefined && event.client_event_id !== undefined
          ? { client_event_id: event.client_event_id }
          : {}),
      };
      continue;
    }
    indexById.set(event.id, ordered.length);
    ordered.push(event);
  }
  return ordered;
}

export function mergeJournalAfterRefresh(
  server: JournalEvent[],
  previous: JournalEvent[],
): JournalEvent[] {
  const pending = previous.find(event => event.client_event_id !== undefined || event.id < 0);
  const mergedServer = dedupeJournalEvents(server).map(event => {
    if (!pending || event.id !== pending.id) return event;
    const serverHasResolution = Boolean(
      event.resolution
      && Array.isArray(event.resolution.beats)
      && event.resolution.beats.length > 0,
    );
    const pendingHasResolution = Boolean(
      pending.resolution
      && Array.isArray(pending.resolution.beats)
      && pending.resolution.beats.length > 0,
    );
    if (!serverHasResolution && pendingHasResolution) {
      return { ...event, resolution: pending.resolution };
    }
    return event;
  });
  if (!pending) return mergedServer;
  // Without a matching server ID this is still an unconfirmed event, even if its
  // text and rolls happen to match another turn. Keep it until identity is known.
  if (mergedServer.some(event => event.id === pending.id)) return mergedServer;
  return dedupeJournalEvents([...mergedServer, pending]);
}

/** Stream/SSE updates for the single optimistic row (id < 0) — never drop structured resolution. */
export function patchPendingJournalEvent(
  events: JournalEvent[],
  pendingEventId: number,
  patch: Partial<Pick<JournalEvent, 'result' | 'resolution'>>,
): JournalEvent[] {
  return events.map(event => {
    if (event.id !== pendingEventId && event.client_event_id !== pendingEventId) return event;
    return {
      ...event,
      ...(patch.result !== undefined ? { result: patch.result } : {}),
      resolution: patch.resolution ?? event.resolution,
    };
  });
}
