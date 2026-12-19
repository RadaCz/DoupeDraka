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
}: {
  events: JournalEvent[];
  character?: Character | null;
  filter?: JournalFilter;
  mode: 'play' | 'page';
  scrollOnChange?: boolean;
  scrollKey?: string | number;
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

  return (
    <div className={className} ref={scrollRef} role="log" aria-label={t('Adventure journal')} aria-live={mode === 'play' ? 'polite' : undefined}>
      {chronicle.length === 0 && (
        <p className="journal-chronicle-empty">
          {events.length === 0 ? t('Your story has not begun yet.') : t('No entries match this filter yet.')}
        </p>
      )}
      {chronicle.map((event, index) => {
        const isLatestPlayBeat = mode === 'play' && index === chronicle.length - 1;
        const isLatestPageEntry = mode === 'page' && index === chronicle.length - 1;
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
              && isPlayFeedTurnBoundary(chronicle[index - 1], event)
            }
            playFeedCompact={mode === 'play'}
            isLatestPlayBeat={isLatestPlayBeat}
          />
        );
      })}
    </div>
  );
}
