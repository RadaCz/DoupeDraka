import { describe, expect, it } from 'vitest';
import { advanceReplyReveal, replyScrollDelta, type ReplyRevealState } from './adventureReplyReveal';

const initial: ReplyRevealState = { heroId: 'hero-a', settledEventId: 1, submitted: false };

describe('adventure reply reveal', () => {
  it('reveals only once after a submitted turn settles, including streamed events', () => {
    const pending = advanceReplyReveal(initial, 'hero-a', 1, true);
    const streamed = advanceReplyReveal(pending.state, 'hero-a', 2, true);
    expect(streamed.reveal).toBe(false);
    const settled = advanceReplyReveal(streamed.state, 'hero-a', 2, false);
    expect(settled.reveal).toBe(true);
    expect(advanceReplyReveal(settled.state, 'hero-a', 2, false).reveal).toBe(false);
  });
  it('does not jump on reload, background updates, rejected turns or hero changes', () => {
    expect(advanceReplyReveal(initial, 'hero-a', 2, false).reveal).toBe(false);
    const pending = advanceReplyReveal(initial, 'hero-a', 1, true).state;
    expect(advanceReplyReveal(pending, 'hero-a', 1, false).reveal).toBe(false);
    const switched = advanceReplyReveal(pending, 'hero-b', 9, false);
    expect(switched.reveal).toBe(false);
    expect(switched.state.submitted).toBe(false);
    expect(advanceReplyReveal(switched.state, 'hero-b', 10, false).reveal).toBe(false);
  });
  it('does not reveal an absent event', () => {
    const pending = advanceReplyReveal(initial, 'hero-a', 1, true).state;
    expect(advanceReplyReveal(pending, 'hero-a', undefined, false).reveal).toBe(false);
  });
  it('reveals a reply clipped below the scrollport (newest lines first)', () => {
    const viewport = { top: 100, bottom: 300 };
    expect(replyScrollDelta(viewport, { top: 320, bottom: 400 })).toBe(100);
    expect(replyScrollDelta(viewport, { top: 320, bottom: 720 })).toBe(420);
    expect(replyScrollDelta(viewport, { top: 70, bottom: 400 })).toBe(100);
    expect(replyScrollDelta(viewport, { top: 70, bottom: 150 })).toBe(-30);
    expect(replyScrollDelta(viewport, { top: 120, bottom: 250 })).toBe(0);
    expect(replyScrollDelta(viewport, { top: 120, bottom: 120 })).toBe(0);
  });
});
