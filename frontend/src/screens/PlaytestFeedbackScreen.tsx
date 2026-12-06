import { useState } from 'react';
import { useI18n } from '../i18n';
import type { Character } from '../types';

const API_URL = import.meta.env.VITE_API_URL ?? '';

export function PlaytestFeedbackScreen({
  character,
  onBack,
  authToken,
}: {
  character: Character | null;
  onBack: () => void;
  authToken?: string | null;
}) {
  const { t, locale } = useI18n();
  const [rating, setRating] = useState<number | null>(null);
  const [broke, setBroke] = useState('');
  const [fun, setFun] = useState('');
  const [confusing, setConfusing] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [issueUrl, setIssueUrl] = useState<string | null>(null);
  const [sent, setSent] = useState(false);

  const canSubmit = Boolean(rating || broke.trim() || fun.trim() || confusing.trim());

  const submit = async () => {
    if (!canSubmit || busy) return;
    setBusy(true);
    setError(null);
    try {
      const headers: Record<string, string> = { 'Content-Type': 'application/json' };
      if (authToken) headers.Authorization = `Bearer ${authToken}`;
      const response = await fetch(`${API_URL}/playtest/feedback`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          rating: rating ?? undefined,
          broke: broke.trim() || undefined,
          fun: fun.trim() || undefined,
          confusing: confusing.trim() || undefined,
          locale,
          screen: 'feedback',
          character_id: character?.id,
        }),
      });
      if (!response.ok) throw new Error(`${response.status}`);
      const payload = (await response.json()) as { issue_url: string };
      setIssueUrl(payload.issue_url);
      setSent(true);
    } catch {
      setError(t('Could not send feedback.'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="screen playtest-feedback-screen" data-testid="playtest-feedback-screen">
      <div className="page-title">
        <p className="eyebrow">{t('Support')}</p>
        <h1>{t('Playtest feedback')}</h1>
        <p>{t('Help us improve before friends play — short notes are enough.')}</p>
      </div>

      {sent ? (
        <div className="playtest-feedback-sent" role="status">
          <p>{t('Feedback sent — thank you!')}</p>
          {issueUrl ? (
            <a className="primary" href={issueUrl} target="_blank" rel="noopener noreferrer">
              {t('Report a bug on GitHub')}
            </a>
          ) : null}
          <button type="button" className="text-button" onClick={onBack}>{t('Back')}</button>
        </div>
      ) : (
        <form
          className="playtest-feedback-form"
          onSubmit={event => {
            event.preventDefault();
            void submit();
          }}
        >
          <fieldset disabled={busy}>
            <legend>{t('Rate this session (1–5)')}</legend>
            <div className="playtest-rating-row" role="radiogroup" aria-label={t('Rate this session (1–5)')}>
              {[1, 2, 3, 4, 5].map(value => (
                <button
                  key={value}
                  type="button"
                  role="radio"
                  aria-checked={rating === value}
                  className={rating === value ? 'playtest-rating active' : 'playtest-rating'}
                  onClick={() => setRating(value)}
                >
                  {value}
                </button>
              ))}
            </div>
          </fieldset>

          <label className="playtest-field">
            <span>{t('What broke?')}</span>
            <textarea
              value={broke}
              onChange={event => setBroke(event.target.value)}
              rows={3}
              maxLength={2000}
              placeholder={t('Soft-lock, crash, wrong outcome…')}
            />
          </label>
          <label className="playtest-field">
            <span>{t('What was fun?')}</span>
            <textarea
              value={fun}
              onChange={event => setFun(event.target.value)}
              rows={2}
              maxLength={2000}
            />
          </label>
          <label className="playtest-field">
            <span>{t('What was confusing?')}</span>
            <textarea
              value={confusing}
              onChange={event => setConfusing(event.target.value)}
              rows={2}
              maxLength={2000}
            />
          </label>

          {error ? <p className="error" role="alert">{error}</p> : null}

          <button type="submit" className="primary" disabled={!canSubmit || busy}>
            {busy ? t('Sending…') : t('Send feedback')}
          </button>
          <button type="button" className="text-button" onClick={onBack}>{t('Back')}</button>
        </form>
      )}
    </section>
  );
}