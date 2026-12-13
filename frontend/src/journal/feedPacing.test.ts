import { describe, expect, it } from 'vitest';
import type { JournalEvent } from '../types';
import {
  collapseAdjacentPlayFeedDuplicates,
  isPlayFeedTurnBoundary,
} from './feedPacing';

function beat(partial: Partial<JournalEvent> & Pick<JournalEvent, 'id'>): JournalEvent {
  return {
    character_id: 'c1',
    action: 'search',
    result: 'Quiet air.',
    created_at: '2026-01-01T12:00:00Z',
    ...partial,
  };
}

describe('play feed pacing', () => {
  it('collapses adjacent beats with identical story snippets', () => {
    const a = beat({
      id: 1,
      result: 'Cold stone.\n\nExploration roll: 4 on a six-sided die.',
    });
    const b = beat({
      id: 2,
      created_at: '2026-01-01T12:00:05Z',
      result: 'Cold stone.\n\nExploration roll: 5 on a six-sided die.',
      resolution: {
        beats: [{ kind: 'quest', message: 'Cold stone.' }],
      },
    });
    const collapsed = collapseAdjacentPlayFeedDuplicates([a, b], 'en');
    expect(collapsed).toHaveLength(1);
    expect(collapsed[0].id).toBe(2);
  });

  it('keeps mechanic-only streaming row until prose arrives on same action', () => {
    const mechanics = beat({
      id: 1,
      action: 'inspect altar',
      result: 'Intelligence check: 14 vs DC 12 — success.',
      created_at: '2026-01-01T12:00:00Z',
    });
    const narrated = beat({
      id: 2,
      action: 'inspect altar',
      result: 'The runes whisper back.\n\nIntelligence check: 14 vs DC 12 — success.',
      created_at: '2026-01-01T12:00:03Z',
    });
    const collapsed = collapseAdjacentPlayFeedDuplicates([mechanics, narrated], 'en');
    expect(collapsed).toHaveLength(1);
    expect(collapsed[0].id).toBe(2);
    expect(collapsed[0].result).toMatch(/runes whisper/i);
  });

  it('marks turn boundaries on action change or long pause', () => {
    const first = beat({ id: 1, action: 'search' });
    const second = beat({ id: 2, action: 'talk to mara', created_at: '2026-01-01T12:01:00Z' });
    expect(isPlayFeedTurnBoundary(undefined, first)).toBe(false);
    expect(isPlayFeedTurnBoundary(first, second)).toBe(true);
    const sameAction = beat({ id: 3, action: 'search', created_at: '2026-01-01T13:00:00Z' });
    expect(isPlayFeedTurnBoundary(second, sameAction)).toBe(true);
    const quickRepeat = beat({ id: 4, action: 'search', created_at: '2026-01-01T13:00:30Z' });
    expect(isPlayFeedTurnBoundary(sameAction, quickRepeat)).toBe(false);
  });
});