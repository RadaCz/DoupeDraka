export { playStreamResponse } from '../telegram.ts';

/** Pending-turn recovery control. Specs must not invent a second retry label. */
export const PENDING_TURN_RETRY_NAME = /Zkusit znovu|Try again/i;
