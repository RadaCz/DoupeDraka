import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { LocaleProvider } from '../i18n';
import { PlaytestFeedbackScreen } from './PlaytestFeedbackScreen';

describe('PlaytestFeedbackScreen', () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('opens form and submits feedback', async () => {
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({ issue_url: 'https://github.com/example/issues/new' }),
    });

    render(
      <LocaleProvider>
        <PlaytestFeedbackScreen character={null} onBack={() => undefined} />
      </LocaleProvider>,
    );

    expect(screen.getByTestId('playtest-feedback-screen')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: '4' }));
    fireEvent.change(screen.getByLabelText(/What broke/i), { target: { value: 'Map clipped on phone.' } });
    fireEvent.click(screen.getByRole('button', { name: /Send feedback/i }));

    await waitFor(() => {
      expect(screen.getByText(/thank you/i)).toBeInTheDocument();
    });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/playtest/feedback'),
      expect.objectContaining({ method: 'POST' }),
    );
  });
});