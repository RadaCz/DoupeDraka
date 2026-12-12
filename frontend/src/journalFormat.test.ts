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

  it('dedupes identical server beats after reconnect refresh', () => {
    const beat: JournalEvent = {
      id: 1,
      action: 'look',
      result: 'Story.\n\nExploration roll: 3.',
      created_at: '2026-01-01T12:00:00Z',
    };
    const events = dedupeJournalEvents([beat, { ...beat, id: 2 }, beat]);
    expect(events).toHaveLength(1);
  });

  it('drops optimistic pending when server already returned the same turn', () => {
    const serverBeat: JournalEvent = {
      id: 9,
      action: 'attack',
      result: 'Steel rings.\n\nAttack roll: hit.',
      created_at: '2026-01-01T12:01:00Z',
    };
    const pending: JournalEvent = {
      id: -1,
      action: 'attack',
      result: 'Steel rings.\n\nAttack roll: hit.',
      created_at: '2026-01-01T12:00:50Z',
    };
    const merged = mergeJournalAfterRefresh([serverBeat], [pending]);
    expect(merged).toHaveLength(1);
    expect(merged[0].id).toBe(9);
  });

  it('keeps structured beats from optimistic pending when server row lacks resolution_json', () => {
    const serverBeat: JournalEvent = {
      id: 10,
      action: 'attack',
      result: 'Combat shift — The Bell Chorus: the shackled bells ring!',
      created_at: '2026-01-01T12:02:00Z',
    };
    const pending: JournalEvent = {
      id: -1,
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
