import { describe, expect, it } from 'vitest';
import type { JournalEvent } from '../types';
import { filterObsoleteTravelFailures } from './travelJournal';

function beat(partial: Partial<JournalEvent> & Pick<JournalEvent, 'id'>): JournalEvent {
  return {
    character_id: 'c1',
    action: 'search',
    result: 'Quiet air.',
    created_at: '2026-01-01T12:00:00Z',
    ...partial,
  };
}

describe('filterObsoleteTravelFailures', () => {
  it('drops a failed travel beat when the hero is already at that destination', () => {
    const stale = beat({
      id: 1,
      action: 'travel to The Forgotten Crypt',
      result: 'That route is not open. Nearby destinations: The Sunken Corridor.',
    });
    const filtered = filterObsoleteTravelFailures([stale], 'The Forgotten Crypt');
    expect(filtered).toHaveLength(0);
  });

  it('drops a failed travel beat superseded by a later arrival at the same goal', () => {
    const stale = beat({
      id: 1,
      action: 'travel to Vault of Echoes',
      result: 'That route is not open. Nearby destinations: The Sunken Corridor.',
      created_at: '2026-01-01T12:00:00Z',
    });
    const arrival = beat({
      id: 2,
      action: 'travel to The Vault of Echoes',
      result: 'You travel to The Vault of Echoes.',
      created_at: '2026-01-01T12:05:00Z',
    });
    const filtered = filterObsoleteTravelFailures([stale, arrival], 'The Vault of Echoes');
    expect(filtered.map(e => e.id)).toEqual([2]);
  });

  it('keeps a failed travel beat when the hero never reached that goal', () => {
    const failure = beat({
      id: 1,
      action: 'travel to The Vault of Echoes',
      result: 'That route is not open. Nearby destinations: The Sunken Corridor.',
    });
    const filtered = filterObsoleteTravelFailures([failure], 'The Underground River');
    expect(filtered).toHaveLength(1);
  });
});