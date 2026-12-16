import { describe, expect, it } from 'vitest';
import type { JournalEvent } from './types';
import {
  dedupeJournalEvents,
  formatJournalStreamResult,
  mergeJournalAfterRefresh,
  patchPendingJournalEvent,
} from './journalFormat';

describe('formatJournalStreamResult', () => {
  it('shows mechanics immediately when narration prose is still empty', () => {
    expect(formatJournalStreamResult('', ['Attack roll: 18 — hit.'])).toContain('Attack roll');
  });

  it('orders story before mechanics', () => {
    const blob = formatJournalStreamResult('The blade flashes.', ['Attack roll: 18 — hit.']);
    expect(blob.startsWith('The blade flashes.')).toBe(true);
    expect(blob).toContain('Attack roll');
  });

  it('localizes streamed facts for CS locale', () => {
    const blob = formatJournalStreamResult('Tiše čekáš.', ['Exploration roll: 4 on a six-sided die.'], 'cs');
    expect(blob).toMatch(/Průzkum: 4/);
    expect(blob).not.toMatch(/Exploration roll/i);
  });

  it('localizes spell range denial facts in cs stream', () => {
    const facts = ['Fire Bolt has a range of 120 ft. The enemy is 121 ft away.'];
    const blob = formatJournalStreamResult('Kouzlo se nedostane na dosah.', facts, 'cs');
    expect(blob).toMatch(/Ohnivý paprsek má dosah 36\u00A0m/);
    expect(blob).toMatch(/Nepřítel je 36,3\u00A0m daleko/);
  });

  it('dedupes repeated representations by event ID, not matching content', () => {
    const beat: JournalEvent = {
      id: 1,
      action: 'look',
      result: 'Story.\n\nExploration roll: 3.',
      created_at: '2026-01-01T12:00:00Z',
    };
    const sameEvent = { ...beat, result: `${beat.result}\nNarration arrived.` };
    const distinctEvent = { ...beat, id: 2 };
    const events = dedupeJournalEvents([beat, distinctEvent, sameEvent]);
    expect(events).toHaveLength(2);
    expect(events.map(event => event.id)).toEqual([1, 2]);
    expect(events[0].result).toContain('Narration arrived.');
  });

  it('reconciles an optimistic row only when its server event ID matches', () => {
    const serverBeat: JournalEvent = {
      id: 9,
      action: 'attack',
      result: 'Steel rings.\n\nAttack roll: hit.',
      created_at: '2026-01-01T12:01:00Z',
    };
    const pending: JournalEvent = {
      id: 9,
      client_event_id: -1,
      action: 'attack',
      result: 'Steel rings.\n\nAttack roll: hit.',
      created_at: '2026-01-01T12:00:50Z',
    };
    const merged = mergeJournalAfterRefresh([serverBeat], [pending]);
    expect(merged).toHaveLength(1);
    expect(merged[0].id).toBe(9);
  });

  it('keeps separate turns with identical action, prose, and structured rolls', () => {
    const first: JournalEvent = {
      id: 21,
      action: 'attack the bell warden',
      result: 'The bells ring.\n\nWisdom save: 16 vs DC 11 — success.',
      created_at: '2026-01-01T12:01:00Z',
      resolution: {
        beats: [{ kind: 'saving_throw', ability: 'wisdom', dc: 11, roll: { total: 16, modifier: 0 } }],
      },
    };
    const second = { ...first, id: 22, created_at: '2026-01-01T12:01:03Z' };
    expect(dedupeJournalEvents([first, second])).toEqual([first, second]);
    expect(mergeJournalAfterRefresh([first], [
      { ...second, id: -2, client_event_id: -2 },
    ])).toHaveLength(2);
  });

  it('preserves every structured outcome beat attached to one action event', () => {
    const turn: JournalEvent = {
      id: 31,
      action: 'attack the bell warden',
      result: 'The strike rings against the bell.',
      created_at: '2026-01-01T12:03:00Z',
      resolution: {
        beats: [
          { kind: 'attack', actor: 'hero', attack_roll: { total: 19, modifier: 5 } },
          { kind: 'damage', source: 'shortsword', damage: 6 },
          { kind: 'saving_throw', source_id: 'bell_warden_bell_chorus', ability: 'wisdom', dc: 11 },
        ],
      },
    };
    const deduped = dedupeJournalEvents([turn, { ...turn }]);
    expect(deduped).toHaveLength(1);
    expect(deduped[0].resolution?.beats).toHaveLength(3);
    expect(deduped[0].resolution?.beats?.map(beat => beat.kind)).toEqual([
      'attack', 'damage', 'saving_throw',
    ]);
  });

  it('keeps structured beats from optimistic pending when server row lacks resolution_json', () => {
    const serverBeat: JournalEvent = {
      id: 10,
      action: 'attack',
      result: 'Combat shift — The Bell Chorus: the shackled bells ring!',
      created_at: '2026-01-01T12:02:00Z',
    };
    const pending: JournalEvent = {
      id: 10,
      client_event_id: -1,
      action: 'attack',
      result: '',
      created_at: '2026-01-01T12:01:55Z',
      resolution: {
        beats: [
          { kind: 'saving_throw', source_id: 'bell_warden_bell_chorus', ability: 'wisdom', dc: 13 },
        ],
      },
    };
    const merged = mergeJournalAfterRefresh([serverBeat], [pending]);
    expect(merged).toHaveLength(1);
    expect(merged[0].resolution?.beats?.[0]?.source_id).toBe('bell_warden_bell_chorus');
  });

  it('patchPendingJournalEvent keeps resolution when only result text updates', () => {
    const pending: JournalEvent = {
      id: -99,
      action: 'attack',
      result: '',
      created_at: '2026-01-01T12:00:00Z',
      resolution: { beats: [{ kind: 'attack', attack_roll: { total: 18, modifier: 4 } }] },
    };
    const patched = patchPendingJournalEvent(
      [pending],
      -99,
      { result: 'Steel rings.\n\nAttack roll: 18 — hit.' },
    );
    expect(patched[0].resolution?.beats?.[0]?.kind).toBe('attack');
    expect(patched[0].result).toContain('Steel rings');
  });
});
