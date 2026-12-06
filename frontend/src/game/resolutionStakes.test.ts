import { describe, expect, it } from 'vitest';
import type { TurnResolution } from '../types';
import { formatResolutionStakes, mergeTurnDeltaWithStakes } from './resolutionStakes';

describe('formatResolutionStakes', () => {
  it('surfaces skill-check dice and DC for Play tension', () => {
    const resolution: TurnResolution = {
      status: 'resolved',
      beats: [
        {
          kind: 'check',
          skill: 'Perception',
          ability: 'wisdom',
          dc: 12,
          success: true,
          outcome: 'success',
          roll: { natural: 11, modifier: 3, total: 14 },
          message: 'Perception check: 14 vs DC 12 — success.',
        },
      ],
    };
    expect(formatResolutionStakes(resolution, 'en')).toMatch(/14.*DC 12.*success/i);
  });

  it('surfaces attack roll vs AC when check beats are absent', () => {
    const resolution: TurnResolution = {
      status: 'resolved',
      beats: [
        {
          kind: 'attack',
          attack_roll: { natural: 8, modifier: 5, total: 13 },
          target_ac: 14,
          outcome: 'miss',
        },
      ],
    };
    expect(formatResolutionStakes(resolution, 'en')).toMatch(/Attack 13 vs AC 14 — miss/);
  });

  it('merges stakes ahead of HP delta', () => {
    expect(mergeTurnDeltaWithStakes('HP -2 (10/12)', 'Stealth 9 vs DC 13 — failure')).toBe(
      'Stealth 9 vs DC 13 — failure · HP -2 (10/12)',
    );
  });
});
