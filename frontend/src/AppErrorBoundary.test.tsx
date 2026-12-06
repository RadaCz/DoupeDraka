import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from './i18n';
import { AppErrorBoundary } from './AppErrorBoundary';
import './styles.css';

function BrokenWhenAsked({ boom }: { boom: boolean }) {
  if (boom) throw new Error('render exploded');
  return <p>ok</p>;
}

describe('AppErrorBoundary', () => {
  it('shows Czech recovery with reload and clears on try again', () => {
    localStorage.setItem('app_locale', 'cs');
    const reload = vi.fn();
    vi.stubGlobal('location', { ...window.location, reload });

    const { rerender } = render(
      <LocaleProvider>
        <AppErrorBoundary>
          <BrokenWhenAsked boom />
        </AppErrorBoundary>
      </LocaleProvider>,
    );

    expect(screen.getByTestId('app-fatal-error')).toBeInTheDocument();
    expect(screen.getByText(/V Mini aplikaci se něco pokazilo/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Obnovit aplikaci/i }));
    expect(reload).toHaveBeenCalled();

    rerender(
      <LocaleProvider>
        <AppErrorBoundary>
          <BrokenWhenAsked boom={false} />
        </AppErrorBoundary>
      </LocaleProvider>,
    );
    fireEvent.click(screen.getByRole('button', { name: /Zkusit znovu/i }));
    expect(screen.getByText('ok')).toBeInTheDocument();

    vi.unstubAllGlobals();
  });
});