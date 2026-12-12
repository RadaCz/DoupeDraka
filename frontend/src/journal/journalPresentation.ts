import type { Locale } from '../i18n';
import type { JournalEvent } from '../types';
import { storySnippetFromJournalEvent } from './chronicle';

function truncateProse(text: string, maxLen: number): string {
  const flat = text.replace(/\s+/g, ' ').trim();
  if (flat.length <= maxLen) return flat;
  return `${flat.slice(0, maxLen - 1).trim()}…`;
}

/**
 * Player-facing story snippet for Overview / hub cards — contract-backed chronicle helper.
 */
export function latestStoryBeatForOverview(events: JournalEvent[], locale: Locale): string {
  const last = events[events.length - 1];
  if (!last) return '';
  const snippet = storySnippetFromJournalEvent(last, locale);
  return snippet ? truncateProse(snippet, 240) : '';
}