import { useEffect, useMemo, useRef } from 'react';
import type { Character, JournalEvent } from '../types';
import { useI18n } from '../i18n';
import { dedupeJournalEvents } from '../journalFormat';
import { filterJournalEvents, type JournalFilter } from '../journalCategories';
import { JournalBeatCard } from './JournalBeatCard';
import { isPlayerVisibleJournalEvent, sortJournalChronologically } from './chronicle';
import { collapseAdjacentPlayFeedDuplicates, isPlayFeedTurnBoundary } from './feedPacing';
import { filterObsoleteTravelFailures } from './travelJournal';

export function JournalChronicle({
  events,
  character,
  filter = 'all',
  mode,
  scrollOnChange,
  scrollKey,
  latestPrimary = false,
}: {
  events: JournalEvent[];
  character?: Character | null;
  filter?: JournalFilter;
  mode: 'play' | 'page';
  scrollOnChange?: boolean;
  scrollKey?: string | number;
  /** Mobile play: fold prior beats so the newest narration owns the viewport. */
  latestPrimary?: boolean;
}) {
  const { t, locale } = useI18n();
  const scrollRef = useRef<HTMLDivElement>(null);
  const chronicle = useMemo(() => {
    const ordered = sortJournalChronologically(dedupeJournalEvents(events));
    const visible = ordered.filter(isPlayerVisibleJournalEvent);
    const withoutStaleTravel =
      mode === 'play'
        ? filterObsoleteTravelFailures(visible, character?.location)
        : visible;
    const filtered = filterJournalEvents(withoutStaleTravel, filter);
    return mode === 'play' ? collapseAdjacentPlayFeedDuplicates(filtered, locale) : filtered;
  }, [character?.location, events, filter, locale, mode]);

  useEffect(() => {
    if (!scrollOnChange) return;
    const node = scrollRef.current;
    if (!node) return;
    const top = node.scrollHeight;
    if (mode === 'play' && typeof node.scrollTo === 'function') {
      try {
        node.scrollTo({ top, behavior: mode === 'play' ? 'auto' : chronicle.length > 1 ? 'smooth' : 'auto' });
        return;
      } catch {
        // fall through
      }
    }
    node.scrollTop = top;
  }, [chronicle.length, filter, mode, scrollOnChange, scrollKey]);

  const className = mode === 'page'
    ? 'journal-chronicle journal-chronicle-page'
    : 'journal-scene journal-presentation-text-first play-feed-pacing';

  const renderBeat = (
    event: JournalEvent,
    index: number,
    chronicleList: JournalEvent[],
    forceNotLatest = false,
  ) => {
    const isLatestPlayBeat = !forceNotLatest && mode === 'play' && index === chronicleList.length - 1;
    const isLatestPageEntry = mode === 'page' && index === chronicleList.length - 1;
    return (
      <JournalBeatCard
        key={event.id}
        event={event}
        anchorId={isLatestPageEntry ? 'journal-latest-entry' : undefined}
        character={character}
        mode={mode}
        collapseMechanics
        showTurnBoundary={
          mode === 'play'
          && !isLatestPlayBeat
          && isPlayFeedTurnBoundary(chronicleList[index - 1], event)
        }
        playFeedCompact={mode === 'play'}
        isLatestPlayBeat={isLatestPlayBeat}
      />
    );
  };

  const useLatestPrimaryFold = mode === 'play' && latestPrimary && chronicle.length > 1;
  const priorBeats = useLatestPrimaryFold ? chronicle.slice(0, -1) : [];
  const visibleBeats = useLatestPrimaryFold ? chronicle.slice(-1) : chronicle;

  return (
    <div className={className} ref={scrollRef} role="log" aria-label={t('Adventure journal')} aria-live={mode === 'play' ? 'polite' : undefined}>
      {chronicle.length === 0 && (
        <p className="journal-chronicle-empty">
          {events.length === 0 ? t('Your story has not begun yet.') : t('No entries match this filter yet.')}
        </p>
      )}
      {useLatestPrimaryFold && (
        <details className="play-earlier-beats-fold" data-testid="play-earlier-beats-fold">
          <summary>
            {t('Earlier story')} ({priorBeats.length})
          </summary>
          <div className="play-earlier-beats-body">
            {priorBeats.map((event, index) => renderBeat(event, index, priorBeats, true))}
          </div>
        </details>
      )}
      {visibleBeats.map((event, index) => {
        const globalIndex = useLatestPrimaryFold ? chronicle.length - visibleBeats.length + index : index;
        return renderBeat(event, globalIndex, chronicle);
      })}
    </div>
  );
}
