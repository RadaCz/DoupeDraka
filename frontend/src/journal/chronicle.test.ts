import { describe, expect, it } from 'vitest';
import type { JournalEvent } from '../types';
import {
  hasCombatResolutionBeats,
  isPlayerVisibleJournalEvent,
  sortJournalChronologically,
  storySnippetFromJournalEvent,
} from './chronicle';

function beat(partial: Partial<JournalEvent> & Pick<JournalEvent, 'id'>): JournalEvent {
  return {
    character_id: 'c1',
    action: 'search',
    result: 'Quiet air.',
    created_at: '2026-01-01T12:00:00Z',
    ...partial,
  };
}

describe('chronicle ordering', () => {
  it('sorts by created_at then id', () => {
    const events = [
      beat({ id: 2, created_at: '2026-01-02T12:00:00Z' }),
      beat({ id: 1, created_at: '2026-01-01T12:00:00Z' }),
      beat({ id: 3, created_at: '2026-01-02T12:00:00Z' }),
    ];
    const sorted = sortJournalChronologically(events);
    expect(sorted.map(event => event.id)).toEqual([1, 2, 3]);
  });
});

describe('player-visible journal', () => {
  it('hides internal and json-only dumps', () => {
    expect(isPlayerVisibleJournalEvent(beat({ id: 1, action: 'system_tick', result: '{}' }))).toBe(false);
    expect(isPlayerVisibleJournalEvent(beat({ id: 2, result: '{"handler":"x"}' }))).toBe(false);
    expect(isPlayerVisibleJournalEvent(beat({ id: 3, result: 'Cold stone.' }))).toBe(true);
  });

  it('shows combat beats when stream resolution arrived before persisted result text', () => {
    const event = beat({
      id: 4,
      action: 'cast Fire Bolt',
      result: '',
      resolution: {
        beats: [
          {
            kind: 'saving_throw',
            source_id: 'bell_warden_bell_chorus',
            ability: 'wisdom',
            dc: 13,
            roll: { total: 14, modifier: 0 },
            success: true,
          },
        ],
      },
    });
    expect(isPlayerVisibleJournalEvent(event)).toBe(true);
  });

  it('detects combat rows from structured beats without result text', () => {
    const event = beat({
      id: 5,
      action: 'attack',
      result: '',
      resolution: { beats: [{ kind: 'saving_throw', ability: 'wisdom', dc: 13 }] },
    });
    expect(hasCombatResolutionBeats(event)).toBe(true);
  });

  it('prefers resolution quest messages over mechanic result lines when beats exist', () => {
    const event = beat({
      id: 6,
      action: 'search',
      result: 'Exploration roll: 4 on a six-sided die.\n\nNew discovery: Hidden track.',
      resolution: {
        beats: [{ kind: 'quest', message: 'New discovery: Mosazná žetona v blátě.' }],
      },
    });
    const snippet = storySnippetFromJournalEvent(event, 'cs');
    expect(snippet).not.toMatch(/Exploration roll/i);
    expect(snippet).toMatch(/žetona|nález/i);
  });
});
