import { act, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { CombatVictoryOverlay, DefeatOverlay } from './TurnMoments';

vi.mock('../i18n', () => ({
  useI18n: () => ({
    t: (key: string) => key,
    locale: 'cs' as const,
  }),
}));

describe('AC16-3 combat outcome overlays', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders victory card with rewards', () => {
    render(
      <CombatVictoryOverlay
        rewards={{ xp: 50, gold: 0, lootLines: [], foeName: 'Goblin scout' }}
        onDismiss={() => undefined}
      />,
    );
    expect(screen.getByRole('heading', { name: 'Victory' })).toBeInTheDocument();
    expect(screen.getByText(/Experience gained/)).toBeInTheDocument();
  });

  it('keeps victory rewards visible until the player continues', () => {
    const onDismiss = vi.fn();
    render(
      <CombatVictoryOverlay
        rewards={{ xp: 40, gold: 5, lootLines: ['Rusty key'], foeName: 'Alerted bandit captain' }}
        onDismiss={onDismiss}
      />,
    );
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText(/Experience gained/)).toBeInTheDocument();
    expect(screen.getByText(/Gold gained/)).toBeInTheDocument();

    act(() => {
      vi.advanceTimersByTime(60_000);
    });
    expect(onDismiss).not.toHaveBeenCalled();
    expect(screen.getByText(/Experience gained/)).toBeInTheDocument();
    expect(screen.getByText(/Gold gained/)).toBeInTheDocument();

    screen.getByRole('button', { name: /Continue adventure/ }).click();
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  it('Escape dismisses victory immediately', () => {
    const onDismiss = vi.fn();
    render(
      <CombatVictoryOverlay
        rewards={{ xp: 10, gold: 0, lootLines: [], foeName: 'Goblin scout' }}
        onDismiss={onDismiss}
      />,
    );
    act(() => {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    });
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  it('renders defeat card with recovery hint', () => {
    render(<DefeatOverlay onDismiss={() => undefined} />);
    expect(screen.getByRole('heading', { name: 'You have been defeated' })).toBeInTheDocument();
    expect(screen.getByText(/try the fight again/i)).toBeInTheDocument();
  });
});
