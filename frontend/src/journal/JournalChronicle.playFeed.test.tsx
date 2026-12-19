import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { LocaleProvider } from '../i18n';
import type { JournalEvent } from '../types';
import { JournalChronicle } from './JournalChronicle';

const events: JournalEvent[] = [
  {
    id: 1,
    action: 'search cellar',
    result: 'You find chalk marks.',
    created_at: '2025-01-01T10:00:00Z',
  },
  {
    id: 2,
    action: 'inspect panel',
    result: 'The stone panel hums softly.',
    created_at: '2025-01-01T10:01:00Z',
  },
];

describe('JournalChronicle play feed', () => {
  it('folds prior beats when latestPrimary is set', () => {
    render(
      <LocaleProvider>
        <JournalChronicle events={events} mode="play" latestPrimary />
      </LocaleProvider>,
    );
    expect(screen.getByTestId('play-earlier-beats-fold')).toBeInTheDocument();
    expect(screen.getByText(/The stone panel hums softly/)).toBeInTheDocument();
    expect(screen.queryByText(/You find chalk marks/)).not.toBeVisible();
  });
});