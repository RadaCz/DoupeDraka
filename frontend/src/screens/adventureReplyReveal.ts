/** UI-only lifecycle for revealing a settled adventure reply. Never changes game state. */
export interface ReplyRevealState {
  heroId: string;
  settledEventId: number | undefined;
  submitted: boolean;
}

export function advanceReplyReveal(
  previous: ReplyRevealState,
  heroId: string,
  eventId: number | undefined,
  busy: boolean,
): { state: ReplyRevealState; reveal: boolean } {
  // A different hero's history is not the result of the previous hero's action.
  if (previous.heroId !== heroId) {
    return { state: { heroId, settledEventId: eventId, submitted: false }, reveal: false };
  }
  if (busy) {
    return { state: { ...previous, submitted: true }, reveal: false };
  }
  return {
    state: { heroId, settledEventId: eventId, submitted: false },
    reveal: previous.submitted && eventId !== undefined && eventId !== previous.settledEventId,
  };
}

/** Reveal a settled reply inside the adventure scrollport (prefer the newest lines when clipped below). */
export function replyScrollDelta(
  viewport: { top: number; bottom: number },
  reply: { top: number; bottom: number },
): number {
  if (viewport.bottom <= viewport.top || reply.bottom <= reply.top) return 0;
  if (reply.top >= viewport.top && reply.bottom <= viewport.bottom) return 0;
  if (reply.bottom > viewport.bottom) return reply.bottom - viewport.bottom;
  if (reply.top < viewport.top) return reply.top - viewport.top;
  return 0;
}
