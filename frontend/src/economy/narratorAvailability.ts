import type { Economy } from '../types';

/** Lite-only deployments do not use or display the paid narration balance in play. */
export function isLiteOnlyNarration(economy: Pick<Economy, 'tier' | 'tiers'> | null | undefined): boolean {
  return Boolean(
    economy
      && economy.tier === 'lite'
      && !economy.tiers.some(tier => tier.key === 'normal'),
  );
}
