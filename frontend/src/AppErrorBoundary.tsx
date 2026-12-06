import { Component, type ErrorInfo, type ReactNode } from 'react';
import { useI18n } from './i18n';

interface AppErrorBoundaryProps {
  children: ReactNode;
}

interface AppErrorBoundaryState {
  error: Error | null;
}

function AppFatalErrorFallback({
  error,
  onRetry,
  onReload,
}: {
  error: Error | null;
  onRetry: () => void;
  onReload: () => void;
}) {
  const { t } = useI18n();
  return (
    <main className="app-fatal-error" role="alert" data-testid="app-fatal-error">
      <span className="loading-sigil" aria-hidden="true">✦</span>
      <p className="eyebrow">{t('THE WHISPERING CELLAR')}</p>
      <h1>{t('Something went wrong in the Mini App.')}</h1>
      <p className="app-fatal-error-body">
        {t('Your hero stays saved on the server. Reload to continue with the same character, or try again if the screen just glitched.')}
      </p>
      <div className="error-panel-actions app-fatal-error-actions">
        <button type="button" className="primary" onClick={onReload}>
          {t('Reload app')}
        </button>
        <button type="button" className="ghost" onClick={onRetry}>
          {t('Try again')}
        </button>
      </div>
      {error && (
        <details className="error-panel-technical">
          <summary>{t('Technical detail')}</summary>
          <code>{error.message}</code>
        </details>
      )}
    </main>
  );
}

export class AppErrorBoundary extends Component<AppErrorBoundaryProps, AppErrorBoundaryState> {
  state: AppErrorBoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): AppErrorBoundaryState {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error('Mini App render error', error, info.componentStack);
  }

  private handleRetry = () => {
    this.setState({ error: null });
  };

  private handleReload = () => {
    window.location.reload();
  };

  render(): ReactNode {
    if (this.state.error) {
      return (
        <AppFatalErrorFallback
          error={this.state.error}
          onRetry={this.handleRetry}
          onReload={this.handleReload}
        />
      );
    }
    return this.props.children;
  }
}