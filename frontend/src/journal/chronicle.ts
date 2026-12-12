import type { JournalEvent } from '../types';
import { blocksFromResolution, splitNarrationAndFacts } from '../components/journalBlocks';
import { isExploreActionRedundant } from '../journalDisplay';
import type { JournalCategory } from '../journalCategories';
import { classifyJournalCategory } from '../journalCategories';
import type { Locale } from '../i18n';
import { presentEngineEventLine } from '../i18n/gameDisplay';
import { presentNarrationProse } from '../i18n/narrationPresent';

const INTERNAL_ACTION = /^(system|debug|__)/i;
const JSON_LIKE = /^\s*[\[{]/;

/** Fact-line detector shared by overview cards and chronicle (presentation only). */
export const MECHANIC_EVENT_LINE =
  /^(Attack roll:|Attack with\b|.*\bdamage\b|Saving throw:|Exploration roll:|Intelligence check:|Wisdom check:|Strength check:|Dexterity check:|Constitution check:|Charisma check:|.* vs (DC|AC) \d+|Initiative:)/i;

const COMBAT_RESOLUTION_KINDS = new Set([
  'attack',
  'damage',
  'healing',
  'spell_damage',
  'saving_throw',
  'check',
  'defend',
  'movement',
  'reaction',
  'spell_effect',
]);

export function sortJournalChronologically(events: JournalEvent[]): JournalEvent[] {
  return [...events].sort((a, b) => {
    const ta = Date.parse(a.created_at);
    const tb = Date.parse(b.created_at);
    if (Number.isFinite(ta) && Number.isFinite(tb) && ta !== tb) return ta - tb;
    return a.id - b.id;
  });
}

export function hasStructuredResolutionBeats(event: JournalEvent): boolean {
  const beats = event.resolution?.beats;
  return Array.isArray(beats) && beats.length > 0;
}

export function hasCombatResolutionBeats(event: JournalEvent): boolean {
  const beats = event.resolution?.beats;
  if (!Array.isArray(beats) || !beats.length) return false;
  return beats.some(beat => COMBAT_RESOLUTION_KINDS.has(String(beat.kind)));
}

export function narrationProseFromJournalEvent(event: JournalEvent, locale: Locale): string {
  const { narration } = splitNarrationAndFacts(event.result);
  return presentNarrationProse(narration, locale).trim();
}

/**
 * Player-facing story snippet — prefers narrator prose, then resolution messages,
 * then legacy result lines (rows without structured beats).
 */
export function storySnippetFromJournalEvent(event: JournalEvent, locale: Locale): string {
  const prose = narrationProseFromJournalEvent(event, locale);
  if (prose && !MECHANIC_EVENT_LINE.test(prose)) return prose;

  const structured = blocksFromResolution(event.resolution, locale);
  for (const block of structured) {
    if (block.kind === 'mechanic') continue;
    const text = block.text.trim();
    if (text && !MECHANIC_EVENT_LINE.test(text)) {
      return locale === 'cs' ? presentEngineEventLine(text, locale) : text;
    }
  }

  if (hasStructuredResolutionBeats(event)) return '';

  const factLines = event.result.split('\n').map(entry => entry.trim()).filter(Boolean);
  for (const line of factLines) {
    if (MECHANIC_EVENT_LINE.test(line)) continue;
    const localized = presentEngineEventLine(line, locale);
    if (localized) return localized;
  }
  return '';
}

export function isPlayerVisibleJournalEvent(event: JournalEvent): boolean {
  const trimmed = event.result.trim();
  if (trimmed && JSON_LIKE.test(trimmed)) return false;
  const { narration } = splitNarrationAndFacts(event.result);
  if (!narration && trimmed && /^[a-z0-9_]+$/i.test(trimmed)) {
    return false;
  }
  const action = event.action?.trim() ?? '';
  if (!action || INTERNAL_ACTION.test(action)) return false;
  return Boolean(narration || trimmed || hasStructuredResolutionBeats(event));
}

export function shouldShowJournalActionLine(event: JournalEvent, location?: string): boolean {
  const action = event.action?.trim() ?? '';
  if (!action || INTERNAL_ACTION.test(action)) return false;
  if (location && isExploreActionRedundant(action, location)) return false;
  return true;
}

export function journalBeatTimeLabel(
  createdAt: string,
  mode: 'play' | 'page',
  locale: string,
): string {
  const date = new Date(createdAt);
  if (Number.isNaN(date.getTime())) return '';
  if (mode === 'play') {
    return date.toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit' });
  }
  return date.toLocaleDateString(locale, { weekday: 'short', month: 'short', day: 'numeric' });
}

export function categoryLabelKey(category: JournalCategory): string {
  switch (category) {
    case 'talk':
      return 'Talk & NPCs';
    case 'discover':
      return 'Discoveries';
    case 'combat':
      return 'Combat';
    case 'quest':
      return 'Quest beats';
    case 'rewards':
      return 'Rewards & consequences';
    default:
      return 'Story';
  }
}

export function categoryGlyph(category: JournalCategory): string {
  switch (category) {
    case 'talk':
      return '💬';
    case 'discover':
      return '🔍';
    case 'combat':
      return '⚔';
    case 'quest':
      return '🎯';
    case 'rewards':
      return '✦';
    default:
      return '📖';
  }
}

export function journalBeatCategory(event: JournalEvent): JournalCategory {
  return classifyJournalCategory(event);
}
