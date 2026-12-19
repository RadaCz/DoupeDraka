import { useEffect, useMemo, useRef, useState } from 'react';
import type { Character, ScenePackageCampaignRecallFact } from '../types';
import { useI18n } from '../i18n';
import {
  displaySceneApproachesHeading,
  presentEngineEventLine,
} from '../i18n/gameDisplay';
import { displayCampaignRecallLine } from '../i18n/campaignRecallDisplay';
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
  warded: 'warded',
  hostile: 'hostile',
  fresh: 'fresh',
  lit: 'lit',
  still: 'still',
  marked: 'scratched',
  full: 'full',
  empty: 'empty',
  respected: 'respected',
  studied: 'studied',
  closed: 'closed',
  loose: 'loose',
  pinned: 'pinned',
  bleeding: 'wounded',
  hidden: 'hidden',
  looted: 'looted',
  logged: 'logged',
  ominous: 'ominous',
  smeared: 'smeared',
  ruined: 'ruined',
};

function localizeFact(
  text: string,
  locale: string,
  t: (value: string) => string,
  campaignRecall: ScenePackageCampaignRecallFact[] = [],
): string {
  const recalled = displayCampaignRecallLine(text, campaignRecall, locale as 'en' | 'cs');
  if (recalled !== null) return recalled;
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
  campaignRecall,
  skipObjective,
}: {
  view: SceneContextView;
  busy: boolean;
  onAction?: (action: string) => void;
  t: (value: string) => string;
  locale: string;
  campaignRecall: ScenePackageCampaignRecallFact[];
  skipObjective?: boolean;
}) {
  const presentFact = (text: string) => localizeFact(text, locale, t, campaignRecall);
  return (
    <>
      {view.atmosphere ? (
        <p className="adventure-scene-atmosphere" data-testid="scene-full-atmosphere">
          {presentFact(view.atmosphere)}
        </p>
      ) : null}

      {view.extraFacts.length > 0 ? (
        <ul className="adventure-scene-facts">
          {view.extraFacts.map(fact => (
            <li key={fact}>{presentFact(fact)}</li>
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
                      {t(
                        object.actionVerb === 'free'
                          ? 'Free'
                          : object.actionVerb === 'help'
                            ? 'Help'
                            : object.actionVerb === 'search'
                              ? 'Search'
                              : object.actionVerb === 'study'
                                ? 'Study'
                                : 'Inspect',
                      )}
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
              <li key={risk.riskId}>{presentFact(risk.summary)}</li>
            ))}
          </ul>
        </section>
      ) : null}

      {view.approaches.length > 0 ? (
        <section
          className="adventure-scene-section"
          aria-label={displaySceneApproachesHeading(locale as 'en' | 'cs')}
          data-testid="scene-context-approaches"
        >
          <p className="adventure-scene-section-label">
            {displaySceneApproachesHeading(locale as 'en' | 'cs')}
          </p>
          <ul className="adventure-scene-approaches">
            {view.approaches.map(approach => (
              <li key={approach.interactionId} data-interaction-id={approach.interactionId}>
                {onAction && approach.action ? (
                  <button
                    type="button"
                    className="adventure-scene-approach-choice"
                    data-testid={`scene-approach-${approach.interactionId}`}
                    disabled={busy}
                    onClick={() => onAction(approach.action!)}
                  >
                    <span className="adventure-scene-approach-copy">
                      <strong>{presentFact(approach.label)}</strong>
                      <span>{presentFact(approach.summary)}</span>
                    </span>
                    <span className="adventure-scene-approach-arrow" aria-hidden="true">→</span>
                  </button>
                ) : (
                  <><strong>{presentFact(approach.label)}:</strong> {presentFact(approach.summary)}</>
                )}
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      {!skipObjective && view.objective ? (
        <section className="adventure-scene-section adventure-scene-objective" aria-label={t('CURRENT OBJECTIVE')}>
          <p className="adventure-scene-section-label">{t('CURRENT OBJECTIVE')}</p>
          <p className="adventure-scene-objective-label">{t(view.objective.label)}</p>
          <p className="adventure-scene-objective-hint">{t(view.objective.hint)}</p>
        </section>
      ) : null}
      {skipObjective && view.objective?.hint ? (
        <p className="play-situation-objective-hint">{t(view.objective.hint)}</p>
      ) : null}
    </>
  );
}

/**
 * Situation layer from character.scene_package — what matters now (not World, not DM).
 * Stays visible after the first turn and after reload; updates with location/package.
 */
export function AdventureSceneContext({
  character,
  busy = false,
  expandedByDefault = false,
  autoExpandOnArrive = true,
  playerFacingCompact = false,
  atmosphereOnIllustration = false,
  readOnly = false,
  onAction,
  onOpenQuests,
}: {
  character: Character;
  busy?: boolean;
  expandedByDefault?: boolean;
  /** When true (default), open furniture on location change so Inspect is reachable in isolation tests. */
  autoExpandOnArrive?: boolean;
  /** Adventure play layout: objective lives in the top bar; collapsed shows only a Details affordance. */
  playerFacingCompact?: boolean;
  /** When Play already paints atmosphere on the scene band, skip duplicating it here. */
  atmosphereOnIllustration?: boolean;
  /** Combat scene mode: show stakes only — no inline scene actions. */
  readOnly?: boolean;
  onAction?: (action: string) => void;
  onOpenQuests?: () => void;
}) {
  const { t, locale } = useI18n();
  const campaignRecall = character.scene_package?.campaign_recall ?? [];
  const view = useMemo(
    () => buildSceneContextView(character, { includeDuringCombat: readOnly && character.in_combat }),
    [character, readOnly],
  );
  const sceneAction = readOnly ? undefined : onAction;
  const [open, setOpen] = useState(expandedByDefault);
  const wasBusy = useRef(busy);

  // Keep the reviewed stakes available before a choice, then get the long
  // details out of the way when the action resolves so the DM's answer can be
  // read in the same scene flow.
  useEffect(() => {
    const actionFinished = wasBusy.current && !busy;
    wasBusy.current = busy;
    if (playerFacingCompact && actionFinished) setOpen(false);
  }, [busy, playerFacingCompact]);

  // On arrive / reload: open place furniture so Inspect isn't buried behind Details.
  // Re-run only on location/scene change so a manual collapse survives later turns.
  useEffect(() => {
    const glance = buildSceneContextView(character);
    if (!glance) {
      setOpen(expandedByDefault);
      return;
    }
    const placeNeedsGlance = autoExpandOnArrive
      && (glance.objects.length > 0 || glance.risks.length > 0 || glance.approaches.length > 0);
    setOpen(expandedByDefault || placeNeedsGlance);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- character identity via location/scene_id
  }, [character.location, character.scene_package?.scene_id, expandedByDefault, autoExpandOnArrive]);

  if (!view || !sceneContextHasDetails(view)) return null;

  const focalObject = view.objects[0] ?? null;
  const focalNpc = view.npcs[0] ?? null;
  // Priority: danger / NPC awaiting talk / sealed object — never restate location name.
  const situationTitle = focalObject
    ? `${t(focalObject.label)}${focalObject.state ? ` · ${t(STATE_LABELS[focalObject.state] ?? focalObject.state)}` : ''}`
    : focalNpc
      ? t(focalNpc.name)
      : null;
  const riskSummary = view.risks[0]?.summary ?? null;
  const echoSummary = view.echoLine;
  const rawFact = view.extraFacts[0]
    || (focalObject && !atmosphereOnIllustration ? view.atmosphere : null)
    || null;
  const factSummary = rawFact
    && !(atmosphereOnIllustration && rawFact === view.atmosphere)
    && !(echoSummary && roughlySameFact(rawFact, echoSummary))
    ? rawFact
    : null;
  const hasPrioritySignal = Boolean(riskSummary || echoSummary || view.objective || factSummary || situationTitle);
  const hasExpandableDetails = Boolean(view.atmosphere)
    || view.npcs.length > 0
    || view.objects.length > 0
    || view.extraFacts.length > 0
    || view.risks.length > 1
    || view.approaches.length > 0
    || Boolean(view.objective?.hint);

  if (!hasPrioritySignal && !hasExpandableDetails) return null;

  if (playerFacingCompact && !open) {
    return (
      <aside
        className="adventure-scene-context play-situation is-collapsed play-situation-compact-closed"
        data-testid="adventure-scene-context"
        data-location={view.locationId}
        aria-label={t('What matters now')}
      >
        <div className="play-situation-compact-closed-row">
          <div className="play-situation-collapsed-glance">
            {situationTitle ? (
              <p className="play-situation-title" data-testid="play-situation-title">{situationTitle}</p>
            ) : null}
            {view.atmosphere ? (
              <p className="play-situation-atmosphere-line" data-testid="play-situation-atmosphere">
                {localizeFact(view.atmosphere, locale, t, campaignRecall)}
              </p>
            ) : null}
            {riskSummary ? (
              <p className="play-situation-risk" data-testid="play-situation-risk">
                <span className="play-situation-glyph" aria-hidden="true">⚠</span>
                <span>{localizeFact(riskSummary, locale, t, campaignRecall)}</span>
              </p>
            ) : null}
            {echoSummary ? (
              <p className="play-situation-echo" data-testid="adventure-scene-echo">
                <span className="play-situation-echo-kicker">{t('They remember')}</span>
                {localizeFact(echoSummary, locale, t, campaignRecall)}
              </p>
            ) : null}
            {view.objective?.hint ? (
              <p
                className="play-situation-objective-hint play-situation-objective-hint-collapsed"
                data-testid="play-situation-objective-hint"
              >
                {t(view.objective.hint)}
              </p>
            ) : null}
            {!situationTitle && factSummary ? (
              <p className="play-situation-lede">{localizeFact(factSummary, locale, t, campaignRecall)}</p>
            ) : null}
          </div>
          <button
            type="button"
            className="play-situation-toggle play-situation-toggle-sole"
            aria-expanded={false}
            onClick={() => setOpen(true)}
          >
            {t('Scene details')}
          </button>
        </div>
      </aside>
    );
  }

  return (
    <aside
      className={`adventure-scene-context play-situation${open ? ' is-open' : ' is-collapsed'}${riskSummary ? ' has-risk' : ''}${focalNpc ? ' has-npc' : ''}${readOnly ? ' is-combat-readonly' : ''}${playerFacingCompact ? ' play-situation-player-compact' : ''}`}
      data-testid="adventure-scene-context"
      data-location={view.locationId}
      data-combat-readonly={readOnly || undefined}
      aria-label={t('What matters now')}
    >
      {(situationTitle || factSummary || (playerFacingCompact && hasExpandableDetails)) ? (
        <div className="play-situation-head">
          <div className="play-situation-head-copy">
            {situationTitle ? (
              <p className="play-situation-title" data-testid="play-situation-title">{situationTitle}</p>
            ) : null}
            {!open && factSummary ? (
              <p className="play-situation-lede">
                {localizeFact(factSummary, locale, t, campaignRecall)}
              </p>
            ) : null}
          </div>
          {hasExpandableDetails && (situationTitle || playerFacingCompact) ? (
            <button
              type="button"
              className="play-situation-toggle"
              aria-expanded={open}
              onClick={() => setOpen(value => !value)}
            >
              {open ? t('Hide details') : t('Details')}
            </button>
          ) : null}
        </div>
      ) : null}

      {riskSummary ? (
        <p className="play-situation-risk" data-testid="play-situation-risk">
          <span className="play-situation-glyph" aria-hidden="true">⚠</span>
          <span>{localizeFact(riskSummary, locale, t, campaignRecall)}</span>
        </p>
      ) : null}

      {echoSummary ? (
        <p className="play-situation-echo" data-testid="adventure-scene-echo">
          <span className="play-situation-echo-kicker">{t('They remember')}</span>
          {localizeFact(echoSummary, locale, t, campaignRecall)}
        </p>
      ) : null}

      {view.objective && !playerFacingCompact ? (
        <section
          className="play-situation-objective"
          aria-label={t('CURRENT OBJECTIVE')}
          data-testid="adventure-scene-objective"
          data-what-next="true"
          data-still-open="true"
        >
          <span className="play-situation-objective-label">{t(view.objective.label)}</span>
          {!open && view.objective.hint ? (
            <p className="play-situation-objective-hint play-situation-objective-hint-collapsed">
              {t(view.objective.hint)}
            </p>
          ) : null}
          {onOpenQuests && !open ? (
            <button
              type="button"
              className="text-button adventure-scene-quest-link adventure-scene-quest-link-inline"
              onClick={onOpenQuests}
            >
              {t('View current quest')}
            </button>
          ) : null}
          {hasExpandableDetails && !situationTitle ? (
            <button
              type="button"
              className="play-situation-toggle"
              aria-expanded={open}
              onClick={() => setOpen(value => !value)}
            >
              {open ? t('Hide details') : t('Details')}
            </button>
          ) : null}
        </section>
      ) : null}

      {open ? (
        <div className="play-situation-body">
          <SceneContextBody
            view={view}
            busy={busy}
            onAction={sceneAction}
            t={t}
            locale={locale}
            campaignRecall={campaignRecall}
            skipObjective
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
