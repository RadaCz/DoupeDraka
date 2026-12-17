/**
 * Chapter One generic explore / explore.survey — engine path GameEngine._explore (1d6).
 * UI-only helpers; outcomes remain authoritative in app/engine/service_exploration.py.
 */

const EXPLORATION_ROLL_RE = /Exploration roll:\s*(\d+)\s+on a six-sided die/i;

/** Face cycling interval while waiting for the engine journal line (UI only). */
export const EXPLORE_DICE_SPIN_MS = 70;

/** Minimum spin before showing the landed face — keeps a readable spin→beat handoff. */
export const EXPLORE_DICE_MIN_LAND_MS = 320;

export function exploreDiceLandDelayMs(spinStartedAtMs: number, nowMs = Date.now()): number {
  return Math.max(0, EXPLORE_DICE_MIN_LAND_MS - (nowMs - spinStartedAtMs));
}

/** ScenePackage explore.survey and legacy generic search/explore chips. */
export function isExploreDiceChip(chip: { key: string; action?: string; label: string }): boolean {
  const key = chip.key.toLowerCase();
  const action = (chip.action ?? '').toLowerCase();
  if (key === 'explore' || key === 'explore.survey' || key.startsWith('explore.')) return true;
  if (action === 'explore' || action.startsWith('search the area')) return true;
  // Legacy generic explore chip (key `explore`) — not authored ScenePackage search verbs (dotted ids).
  if (!key.includes('.') && action.startsWith('search ')) return true;
  const label = chip.label.toLowerCase();
  return label === 'survey the area' || label === 'prozkoumat okolí'
    || label === 'look around again' || label === 'rozhlédnout se znovu';
}

export function parseExplorationRollFromText(text: string): number | null {
  const match = text.match(EXPLORATION_ROLL_RE);
  if (!match) return null;
  const value = Number.parseInt(match[1] ?? '', 10);
  if (!Number.isFinite(value) || value < 1 || value > 6) return null;
  return value;
}

export function latestExplorationRollFromEvents(events: Array<{ result: string }>): number | null {
  for (let i = events.length - 1; i >= 0; i -= 1) {
    const roll = parseExplorationRollFromText(events[i]?.result ?? '');
    if (roll !== null) return roll;
  }
  return null;
}

/** First roll appended after `afterIndex` — ties chip settle to the new journal beat. */
export function firstExplorationRollAfterIndex(
  events: Array<{ result: string }>,
  afterIndex: number,
): number | null {
  for (let i = Math.max(0, afterIndex); i < events.length; i += 1) {
    const roll = parseExplorationRollFromText(events[i]?.result ?? '');
    if (roll !== null) return roll;
  }
  return null;
}