import { describe, expect, it } from 'vitest';
import type { JournalEvent } from '../types';
import {
  questJournalSnippets,
  questLearnedFromFlags,
  questStakesMessage,
} from './questStory';

describe('questStory', () => {
  it('lists learned milestones from flags only', () => {
    const learned = questLearnedFromFlags({ bell_quest_accepted: true, bell_acquired: true });
    expect(learned.length).toBe(2);
    expect(learned[0]).toMatch(/Caldus/);
    expect(learned[1]).toMatch(/Nib/);
  });

  it('changes stakes with progression', () => {
    expect(questStakesMessage({})).toMatch(/shrine/i);
    expect(questStakesMessage({ bell_quest_accepted: true })).toMatch(/Without the bell/i);
    expect(questStakesMessage({ chapter_one_complete: true })).toMatch(/cellar/i);
  });

  it('names Echo Ward after Green Hand campaign closes', () => {
    expect(
      questStakesMessage({
        green_hand_campaign_complete: true,
        echo_ward_quest_offered: true,
      }),
    ).toMatch(/Echo Ward/i);
  });

  it('differentiates echo fight and silence stakes', () => {
    expect(
      questStakesMessage({
        echo_ward_complete: true,
        echo_ward_fought: true,
      }),
    ).toMatch(/muted brass dust/i);
    expect(
      questStakesMessage({
        echo_ward_complete: true,
        echo_ward_silenced: true,
      }),
    ).toMatch(/mute/i);
    expect(
      questStakesMessage({
        echo_ward_complete: true,
        echo_ward_bound: true,
      }),
    ).toMatch(/warning charm/i);
  });

  it('links recent quest journal beats', () => {
    const events: JournalEvent[] = [
      { id: 1, character_id: 'c', action: 'search', result: 'Dust.', created_at: '2026-01-01T10:00:00Z' },
      { id: 2, character_id: 'c', action: 'talk to Caldus', result: 'Caldus asks about the bell.', created_at: '2026-01-01T11:00:00Z' },
    ];
    const snippets = questJournalSnippets(events, ['quest', 'talk'], 2);
    expect(snippets).toHaveLength(1);
    expect(snippets[0].id).toBe(2);
  });
});
