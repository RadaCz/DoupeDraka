import { useEffect, useState } from 'react';
import { useI18n } from '../i18n';

const API_URL = import.meta.env.VITE_API_URL ?? '';

interface PrivacySection {
  heading: string;
  body: string;
}

interface PrivacyLocale {
  title: string;
  updated: string;
  sections: PrivacySection[];
}

interface PrivacyPayload {
  draft: boolean;
  contact: { label: string; url: string };
  locales: Record<'en' | 'cs', PrivacyLocale>;
}

export function PrivacyScreen({
  onBack,
  onOpenFeedback,
}: {
  onBack: () => void;
  onOpenFeedback?: () => void;
}) {
  const { t, locale } = useI18n();
  const [payload, setPayload] = useState<PrivacyPayload | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      try {
        const response = await fetch(`${API_URL}/legal/privacy`);
        if (!response.ok) throw new Error(`${response.status}`);
        const data = (await response.json()) as PrivacyPayload;
        if (!cancelled) setPayload(data);
      } catch {
        if (!cancelled) setLoadError(t('Could not load the privacy policy.'));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [t]);

  const copy = payload?.locales[locale === 'cs' ? 'cs' : 'en'];
  const contact = payload?.contact;

  return (
    <section className="screen privacy-screen">
      <div className="page-title">
        <p className="eyebrow">{t('LEGAL')}</p>
        <h1>{copy?.title ?? t('Privacy policy (draft)')}</h1>
        {payload?.draft && (
          <p className="privacy-draft-badge" role="status">{t('Draft — closed friends playtest only. Not legal advice.')}</p>
        )}
        {copy?.updated && (
          <p className="muted privacy-updated">{t('Last updated')}: {copy.updated}</p>
        )}
      </div>
      {loadError && <p className="error" role="alert">{loadError}</p>}
      {copy?.sections.map(section => (
        <article key={section.heading} className="section-block privacy-section">
          <h2>{section.heading}</h2>
          <p>{section.body}</p>
        </article>
      ))}
      {contact && (
        <p className="privacy-contact">
          <a href={contact.url} target="_blank" rel="noopener noreferrer">{contact.label}</a>
        </p>
      )}
      {onOpenFeedback ? (
        <button type="button" className="text-button" onClick={onOpenFeedback} data-testid="privacy-open-feedback">
          {t('Playtest feedback')}
        </button>
      ) : null}
      <button type="button" className="primary" onClick={onBack}>{t('Back to settings')}</button>
    </section>
  );
}