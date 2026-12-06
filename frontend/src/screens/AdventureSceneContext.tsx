import { useEffect, useMemo, useState } from 'react';
import type { Character } from '../types';
import { useI18n } from '../i18n';
import { displayLocation, presentEngineEventLine } from '../i18n/gameDisplay';
import {
  buildSceneContextView,
  sceneContextHasDetails,
  type SceneContextView,
} from '../game/sceneContextModel';

const ROLE_LABELS: Record<string, string> = {
  caretaker: 'Caretaker',
  trader: 'Trader',
  scavenger: 'Scavenger',
};

const STATE_LABELS: Record<string, string> = {
  open: 'open',
  sealed: 'sealed',
  secured: 'secured',
  broken: 'broken',
  chained: 'chained',
  claimed: 'claimed',
  hostile: 'hostile',
};

function localizeFact(text: string, locale: string, t: (value: string) => string): string {
  const translated = t(text);
  if (translated !== text) return translated;
  return presentEngineEventLine(text, locale as 'en' | 'cs');
}

function roughlySameFact(a: string, b: string): boolean {
  const tokens = (text: string) => new Set(
    text.toLowerCase().split(/\W+/).filter(token => token.length > 3),
  );
  const left = tokens(a);
  const right = tokens(b);
  let overlap = 0;
  for (const token of left) {
    if (right.has(token)) overlap += 1;
    if (overlap >= 2) return true;
  }
  return false;
}

function SceneContextBody({
  view,
  busy,
  onAction,
  t,
  locale,
}: {
  view: SceneContextView;
  busy: boolean;
  onAction?: (action: string) => void;
  t: (value: string) => string;
  locale: string;
}) {
  return (
    <>
      {view.atmosphere ? (
        <p className="adventure-scene-atmosphere">
          {localizeFact(view.atmosphere, locale, t)}
        </p>
      ) : null}

      {view.extraFacts.length > 0 ? (
        <ul className="adventure-scene-facts">
          {view.extraFacts.map(fact => (
            <li key={fact}>{localizeFact(fact, locale, t)}</li>
          ))}
        </ul>
      ) : null}

      {view.npcs.length > 0 ? (
        <section className="adventure-scene-section" aria-label={t('Nearby')}>
          <p className="adventure-scene-section-label">{t('Nearby')}</p>
          <ul className="adventure-scene-npcs">
            {view.npcs.map(npc => {
              const roleKey = ROLE_LABELS[npc.role] ?? npc.role;
              return (
                <li key={npc.npcId} className="adventure-scene-npc">
                  <div className="adventure-scene-npc-copy">
                    <strong>{t(npc.name)}</strong>
                    {roleKey ? <span>{t(roleKey)}</span> : null}
                  </div>
                  {npc.talkAction && onAction ? (
                    <button
                      type="button"
                      className="adventure-scene-inline-action"
                      disabled={busy}
                      data-action={npc.talkAction}
                      onClick={() => onAction(npc.talkAction!)}
                    >
                      {t('Talk')}
                    </button>
                  ) : null}
                </li>
              );
            })}
          </ul>
        </section>
      ) : null}

      {view.objects.length > 0 ? (
        <section className="adventure-scene-section" aria-label={t('What you see')}>
          <p className="adventure-scene-section-label">{t('What you see')}</p>
          <ul className="adventure-scene-objects">
            {view.objects.map(object => {
              const stateKey = STATE_LABELS[object.state] ?? object.state;
              return (
                <li key={object.objectId} className="adventure-scene-object">
                  <div className="adventure-scene-object-copy">
                    <strong>{t(object.label)}</strong>
                    {stateKey ? <span>{t(stateKey)}</span> : null}
                  </div>
                  {object.inspectAction && onAction ? (
                    <button
                      type="button"
                      className="adventure-scene-inline-action"
                      disabled={busy}
                      data-action={object.inspectAction}
                      onClick={() => onAction(object.inspectAction!)}
                    >
                      {t('Inspect')}
                    </button>
                  ) : null}
                </li>
              );
            })}
          </ul>
        </section>
      ) : null}

      {view.risks.length > 0 ? (
        <section className="adventure-scene-section adventure-scene-risks" aria-label={t('Threats')}>
          <p className="adventure-scene-section-label">{t('Threats')}</p>
          <ul>
            {view.risks.map(risk => (
              <li key={risk.riskId}>{localizeFact(risk.summary, locale, t)}</li>
            ))}
          </ul>
        </section>
      ) : null}

      {view.objective ? (
        <section className="adventure-scene-section adventure-scene-objective" aria-label={t('CURRENT OBJECTIVE')}>
          <p className="adventure-scene-section-label">{t('CURRENT OBJECTIVE')}</p>
          <p className="adventure-scene-objective-label">{t(view.objective.label)}</p>
          <p className="adventure-scene-objective-hint">{t(view.objective.hint)}</p>
        </section>
      ) : null}
    </>
  );
}

/**
 * Persistent adventure scene context from character.scene_package.
 * Stays visible after the first turn and after reload; updates with location/package.
 */
export function AdventureSceneContext({
  character,
  busy = false,
  expandedByDefault = false,
  atmosphereOnIllustration = false,
  onAction,
  onOpenQuests,
}: {
  character: Character;
  busy?: boolean;
  /** Prefer compact parchment — illustration + journal own the story beat. */
  expandedByDefault?: boolean;
  /** When Play already paints atmosphere on the scene band, skip duplicating it here. */
  atmosphereOnIllustration?: boolean;
  onAction?: (action: string) => void;
  onOpenQuests?: () => void;
}) {
  const { t, locale } = useI18n();
  const view = useMemo(() => buildSceneContextView(character), [character]);
  const [open, setOpen] = useState(expandedByDefault);

  useEffect(() => {
    // New location / package → reset fold so travel never keeps a stale open panel habit.
    setOpen(expandedByDefault);
  }, [character.location, character.scene_package?.scene_id, expandedByDefault]);

  if (!view || !sceneContextHasDetails(view)) return null;

  const place = displayLocation(view.locationId, locale);
  const focalObject = view.objects[0] ?? null;
  const sceneTitle = focalObject
    ? `${t(focalObject.label)}${focalObject.state ? ` · ${t(STATE_LABELS[focalObject.state] ?? focalObject.state)}` : ''}`
    : place;
  const riskSummary = view.risks[0]?.summary ?? null;
  const echoSummary = view.echoLine;
  const rawFact = view.extraFacts[0] || (focalObject && !atmosphereOnIllustration ? view.atmosphere : null) || null;
  const factSummary = rawFact
    && !(atmosphereOnIllustration && rawFact === view.atmosphere)
    && !(echoSummary && roughlySameFact(rawFact, echoSummary))
    ? rawFact
    : null;
  const hasSecondaryStatus = Boolean(riskSummary || echoSummary || factSummary);

  return (
    <aside
      className={`adventure-scene-context adventure-scene-parchment${open ? ' is-open' : ' is-collapsed'}`}
      data-testid="adventure-scene-context"
      data-location={view.locationId}
      aria-label={t('Scene')}
    >
      <div className="adventure-scene-head">
        <div className="adventure-scene-thumb" aria-hidden="true">
          <span className="adventure-scene-thumb-seal" />
        </div>
        <div className="adventure-scene-head-copy">
          <p className="eyebrow">{t('Scene')}</p>
          <p className="adventure-scene-place">{sceneTitle}</p>
          {!open && view.atmosphere && !atmosphereOnIllustration ? (
            <p className="adventure-scene-summary-line">
              {localizeFact(view.atmosphere, locale, t)}
            </p>
          ) : null}
        </div>
        <button
          type="button"
          className="adventure-scene-toggle"
          aria-expanded={open}
          onClick={() => setOpen(value => !value)}
        >
          {open ? t('Hide scene') : t('Show scene')}
        </button>
      </div>

      {view.objective ? (
        <section
          className="adventure-scene-objective-compact"
          aria-label={t('CURRENT OBJECTIVE')}
          data-testid="adventure-scene-objective"
          data-what-next="true"
          data-still-open="true"
        >
          <span className="adventure-scene-status-glyph" aria-hidden="true">◎</span>
          <span className="adventure-scene-objective-label">
            <span className="adventure-scene-objective-kicker">
              {t('Still open')}
              <span aria-hidden="true"> · </span>
              {t('What next?')}
            </span>
            {t(view.objective.label)}
          </span>
        </section>
      ) : null}
      {hasSecondaryStatus ? (
        <ul className="adventure-scene-status-row" aria-label={t('Scene')}>
          {riskSummary ? (
            <li className="adventure-scene-status adventure-scene-status-risk">
              <span className="adventure-scene-status-glyph" aria-hidden="true">⚠</span>
              <span>{localizeFact(riskSummary, locale, t)}</span>
            </li>
          ) : null}
          {echoSummary ? (
            <li
              className="adventure-scene-status adventure-scene-status-echo"
              data-testid="adventure-scene-echo"
            >
              <span className="adventure-scene-status-glyph" aria-hidden="true">◉</span>
              <span>
                <span className="adventure-scene-echo-kicker">{t('They remember')}</span>
                {localizeFact(echoSummary, locale, t)}
              </span>
            </li>
          ) : null}
          {factSummary ? (
            <li className="adventure-scene-status adventure-scene-status-fact">
              <span className="adventure-scene-status-glyph" aria-hidden="true">ℹ</span>
              <span>{localizeFact(factSummary, locale, t)}</span>
            </li>
          ) : null}
        </ul>
      ) : null}

      {open ? (
        <div className="adventure-scene-body">
          <SceneContextBody
            view={view}
            busy={busy}
            onAction={onAction}
            t={t}
            locale={locale}
          />
          {onOpenQuests && view.objective ? (
            <button type="button" className="text-button adventure-scene-quest-link" onClick={onOpenQuests}>
              {t('View current quest')}
            </button>
          ) : null}
        </div>
      ) : null}
    </aside>
  );
}
