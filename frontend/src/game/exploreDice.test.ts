import { describe, expect, it } from 'vitest';
import {
  exploreDiceLandDelayMs,
  firstExplorationRollAfterIndex,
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

  it('finds the first roll only among events after a click baseline', () => {
    const events = [
      { result: 'Exploration roll: 2 on a six-sided die.\n\nTracks.' },
      { result: 'Story beat without a roll.' },
      { result: 'Exploration roll: 5 on a six-sided die.\n\nQuiet.' },
    ];
    expect(firstExplorationRollAfterIndex(events, 0)).toBe(2);
    expect(firstExplorationRollAfterIndex(events, 1)).toBe(5);
    expect(firstExplorationRollAfterIndex(events, 3)).toBeNull();
  });

  it('enforces a minimum spin before the chip can land', () => {
    const started = 1_000;
    expect(exploreDiceLandDelayMs(started, started + 100)).toBe(220);
    expect(exploreDiceLandDelayMs(started, started + 400)).toBe(0);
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
    expect(isExploreDiceChip({
      key: 'bandit.survey_camp',
      label: 'Survey the camp',
      action: 'survey the camp',
    })).toBe(false);
    expect(isExploreDiceChip({
      key: 'market.search_runner_cache',
      label: 'Search the loose fence board behind Nib\'s stall',
      action: 'search the loose fence board behind Nib\'s stall',
    })).toBe(false);
  });

});