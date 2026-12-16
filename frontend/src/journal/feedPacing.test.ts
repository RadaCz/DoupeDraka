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
  it('keeps distinct turns with identical story and different rolls', () => {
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
    expect(collapsed).toHaveLength(2);
    expect(collapsed.map(event => event.id)).toEqual([1, 2]);
  });

  it('keeps same-content events with identical structured dice when IDs differ', () => {
    const a = beat({
      id: 1,
      action: 'attack the bell warden',
      result: 'The bells ring.\n\nWisdom save: 16 vs DC 11 — success.',
      resolution: {
        beats: [{ kind: 'saving_throw', ability: 'wisdom', dc: 11, roll: { total: 16, modifier: 0 } }],
      },
    });
    const b = { ...a, id: 2, created_at: '2026-01-01T12:00:02Z' };
    expect(collapseAdjacentPlayFeedDuplicates([a, b], 'en')).toHaveLength(2);
  });

  it('collapses only two representations carrying the same event ID', () => {
    const mechanics = beat({
      id: 1,
      action: 'inspect altar',
      result: 'Intelligence check: 14 vs DC 12 — success.',
      created_at: '2026-01-01T12:00:00Z',
    });
    const narrated = { ...mechanics, result: 'The runes whisper back.\n\nIntelligence check: 14 vs DC 12 — success.' };
    const collapsed = collapseAdjacentPlayFeedDuplicates([mechanics, narrated], 'en');
    expect(collapsed).toHaveLength(1);
    expect(collapsed[0].id).toBe(1);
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
