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

/** Drop duplicate ids or identical action+result pairs after SSE recovery refresh. */
export function dedupeJournalEvents(events: JournalEvent[]): JournalEvent[] {
  const seenIds = new Set<number>();
  const seenFingerprints = new Set<string>();
  const ordered: JournalEvent[] = [];
  for (const event of events) {
    if (seenIds.has(event.id)) continue;
    seenIds.add(event.id);
    const fingerprint = `${event.action}\n${event.result.trim()}`;
    if (seenFingerprints.has(fingerprint)) continue;
    seenFingerprints.add(fingerprint);
    ordered.push(event);
  }
  return ordered;
}

export function mergeJournalAfterRefresh(
  server: JournalEvent[],
  previous: JournalEvent[],
): JournalEvent[] {
  const pending = previous.find(event => event.id < 0);
  const mergedServer = dedupeJournalEvents(server).map(event => {
    if (!pending || pending.id >= 0 || event.action !== pending.action) return event;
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
  const duplicate = mergedServer.some(
    event => event.action === pending.action && event.result.trim() === pending.result.trim(),
  );
  if (duplicate) return mergedServer;
  const serverCoveredPending = mergedServer.some(
    event => event.action === pending.action && event.result.trim().length > 0,
  );
  if (serverCoveredPending) return mergedServer;
  return dedupeJournalEvents([...mergedServer, pending]);
}

/** Stream/SSE updates for the single optimistic row (id < 0) — never drop structured resolution. */
export function patchPendingJournalEvent(
  events: JournalEvent[],
  pendingEventId: number,
  patch: Partial<Pick<JournalEvent, 'result' | 'resolution'>>,
): JournalEvent[] {
  return events.map(event => {
    if (event.id !== pendingEventId) return event;
    return {
      ...event,
      ...(patch.result !== undefined ? { result: patch.result } : {}),
      resolution: patch.resolution ?? event.resolution,
    };
  });
}
