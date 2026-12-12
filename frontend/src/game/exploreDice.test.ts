import { describe, expect, it } from 'vitest';
import {
  EXPLORE_DICE_SPIN_MS,
  isExploreDiceChip,
  latestExplorationRollFromEvents,
  parseExplorationRollFromText,
} from './exploreDice';

describe('exploreDice', () => {
  it('parses engine exploration roll lines', () => {
    expect(parseExplorationRollFromText('Exploration roll: 4 on a six-sided die.')).toBe(4);
    expect(parseExplorationRollFromText('Story.\n\nExploration roll: 1 on a six-sided die.')).toBe(1);
    expect(parseExplorationRollFromText('Průzkum bez kostky.')).toBeNull();
  });

  it('reads the latest roll from journal events', () => {
    const roll = latestExplorationRollFromEvents([
      { result: 'Exploration roll: 2 on a six-sided die.\n\nTracks.' },
      { result: 'Exploration roll: 6 on a six-sided die.\n\nQuiet.' },
    ]);
    expect(roll).toBe(6);
  });

  it('flags explore.survey and generic search chips', () => {
    expect(isExploreDiceChip({
      key: 'explore.survey',
      label: 'Survey the area',
      action: 'search The Whispering Cellar',
    })).toBe(true);
    expect(isExploreDiceChip({
      key: 'cellar.inspect_panel',
      label: 'Inspect the stone panel',
      action: 'inspect the stone panel',
    })).toBe(false);
  });

  it('uses a Telegram-fast spin budget', () => {
    expect(EXPLORE_DICE_SPIN_MS).toBeGreaterThanOrEqual(500);
    expect(EXPLORE_DICE_SPIN_MS).toBeLessThanOrEqual(1200);
  });
});