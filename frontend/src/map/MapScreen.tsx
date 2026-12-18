import { useCallback, useState, type CSSProperties } from 'react';
import { useOverlayDismiss } from '../hooks/useOverlayDismiss';
import { locationPlateSrc } from '../components/PlaySceneIllustration';
import type { Character, LocationReference, QuestCatalog } from '../types';
import { useI18n } from '../i18n';
import { displayArrivalBeat, displayLocation, displayLocationShort } from '../i18n/gameDisplay';
import { firstCampaignRecallSummary } from '../i18n/campaignRecallDisplay';
import {
  BELL_WARDEN_PIT,
  CHAPTER_ONE_LAYOUT,
  mapEdges,
  mapLockReason,
  mapLocationEmoji,
  mapNodeState,
  pitBlockedByLevel,
  travelAllowedDestination,
} from '../chapterOneMap';
import { combatInterruptView } from '../combat/combatInterruptCopy';
import { bellWardenLevelGateNotice } from '../game/gameActions';
import { questStepsFromCatalog, visibleQuestTimelineForCharacter } from '../questProgress';
import {
  buildTravelAction,
  isQuestDestination,
  locationDescription,
  mapStatusLabelKey,
  nextReachableStepToward,
  reachableFromCurrent,
  sortPlacesByRelevance,
  travelEligibility,
  visibleChapterPlaces,
} from './worldMap';

export function MapScreen({
  character,
  locations,
  busy,
  onTravel,
  onOpenQuests,
  onOpenJournal,
  onContinueAdventure,
  questCatalog,
}: {
  character: Character | null;
  locations: LocationReference[];
  busy?: boolean;
  onTravel: (action: string) => void;
  onOpenQuests?: () => void;
  onOpenJournal?: () => void;
  onContinueAdventure?: () => void;
  questCatalog?: QuestCatalog;
}) {
  const { t, locale } = useI18n();
  const [selected, setSelected] = useState<string | null>(null);
  const closeSheet = useCallback(() => setSelected(null), []);
  useOverlayDismiss(Boolean(selected), closeSheet);

  if (!character) {
    return (
      <section className="screen map-screen map-screen-v2 map-fantasy-screen" data-testid="map-fantasy-screen">
        <p>{t('Choose or create an adventurer to see the map.')}</p>
      </section>
    );
  }

  if (locations.length === 0) {
    return (
      <section className="screen map-screen map-screen-v2 map-fantasy-screen" data-testid="map-fantasy-screen">
        <div className="page-title">
          <p className="eyebrow">{t('CHAPTER ONE')}</p>
          <h1>{t('Map')}</h1>
        </div>
        <p className="map-empty-state">{t('Location data is not available yet. Continue your adventure and try again.')}</p>
        {onContinueAdventure && (
          <button type="button" className="primary" onClick={onContinueAdventure}>
            {t('Continue adventure')}
          </button>
        )}
      </section>
    );
  }

  const quests = character.quest_flags ?? {};
  const exploredCount = new Set([
    ...(character.visited_locations ?? []),
    character.location,
  ]).size;
  const { active } = visibleQuestTimelineForCharacter(character, questStepsFromCatalog(questCatalog));
  const levelGateNotice = bellWardenLevelGateNotice(character, t);
  const questTagLabel = active ? t(active.label) : t('Quest destination');
  const fight = combatInterruptView(character);
  const memoryEcho = firstCampaignRecallSummary(character.scene_package?.campaign_recall, locale);
  const edges = mapEdges(locations);
  const visiblePlaces = sortPlacesByRelevance(visibleChapterPlaces(character, locations));
  const visibleMapX = visiblePlaces.map(({ name }) => CHAPTER_ONE_LAYOUT[name]?.x ?? 50);
  const minMapX = Math.min(...visibleMapX);
  const maxMapX = Math.max(...visibleMapX);
  const mapXSpan = maxMapX - minMapX;
  const mapXScale = mapXSpan > 0 ? 74 / mapXSpan : 0;
  const mapXStart = mapXSpan > 0 ? 13 : 50;
  const mapNodeX = new Map(visiblePlaces.map(({ name }) => [
    name,
    mapXSpan > 0
      ? mapXStart + ((CHAPTER_ONE_LAYOUT[name]?.x ?? minMapX) - minMapX) * mapXScale
      : mapXStart,
  ]));
  const visibleMapY = visiblePlaces.map(({ name }) => CHAPTER_ONE_LAYOUT[name]?.y ?? 0);
  const minMapY = Math.min(...visibleMapY);
  const maxMapY = Math.max(...visibleMapY);
  const mapYSpan = maxMapY - minMapY;
  // Use one projection for the lines and the centres of the illustrated pins.
  // Leave the captions and level requirement outside the plot at the bottom.
  const mapPlotHeight = Math.max(124, Math.ceil(mapYSpan * 3.35));
  const mapNodeY = new Map(visiblePlaces.map(({ name }) => [
    name,
    mapYSpan ? ((CHAPTER_ONE_LAYOUT[name].y - minMapY) / mapYSpan) * mapPlotHeight : mapPlotHeight / 2,
  ]));
  const mapGraphStyle = { '--map-plot-height': `${mapPlotHeight}px` } as CSSProperties;
  const routesHere = fight ? [] : reachableFromCurrent(character, locations);
  const questDestination = active?.location ?? null;
  const nextQuestStep = !fight && questDestination
    ? nextReachableStepToward(character, questDestination, locations)
    : null;
  const currentBeat = locationDescription(character.location, locations);
  const selectedRef = selected ? locations.find(item => item.name === selected) : null;
  const selectedState = selected ? mapNodeState(selected, character, locations) : null;
  const selectedTravel = selected ? travelEligibility(selected, character, locations) : null;
  const questAtSelected = selected ? isQuestDestination(selected, active) : false;
  const selectedLock = selected && selectedState === 'locked'
    ? mapLockReason(selected, quests, character)
    : null;
  const firstStop = selected && !fight && !selectedLock && !selectedTravel?.canTravel
    ? nextReachableStepToward(character, selected, locations)
    : null;
  const selectedPlate = selected && !selectedLock ? locationPlateSrc(selected) : null;

  const travelTo = useCallback(
    (place: string) => {
      if (fight || busy) return;
      const elig = travelEligibility(place, character, locations);
      if (!elig.canTravel) return;
      onTravel(buildTravelAction(place));
      setSelected(null);
    },
    [busy, character, fight, locations, onTravel],
  );

  const handleTravel = () => {
    if (!selected || fight || !selectedTravel?.canTravel || busy) return;
    travelTo(selected);
  };

  /** Legal hops from here travel immediately; distant/locked places open the preview sheet. */
  const pickDestination = (place: string) => {
    if (busy) return;
    if (!fight) {
      const elig = travelEligibility(place, character, locations);
      if (elig.canTravel && routesHere.includes(place)) {
        travelTo(place);
        return;
      }
    }
    setSelected(place);
  };

  const edgeVisible = (from: string, to: string) => {
    const a = mapNodeState(from, character, locations);
    const b = mapNodeState(to, character, locations);
    return a !== 'hidden' && b !== 'hidden';
  };

  return (
    <section className="screen map-screen map-screen-v2 map-fantasy-screen" data-testid="map-fantasy-screen">
      <div className="page-title">
        <p className="eyebrow">{t('CHAPTER ONE')}</p>
        <h1>{t('Map')}</h1>
      </div>

      <p className="map-orientation" data-testid="map-orientation">
        <span>{t('You are here')}:</span>{' '}
        <strong>{displayLocation(character.location, locale)}</strong>
        {nextQuestStep ? (
          <>
            <span className="map-orientation-separator" aria-hidden="true">·</span>
            <span>{t('Next stop')}:</span>{' '}
            <strong>{displayLocation(nextQuestStep, locale)}</strong>
          </>
        ) : null}
      </p>

      <div
        role="region"
        className="map-graph-wrap map-parchment"
        data-descent-side={(mapNodeX.get(BELL_WARDEN_PIT) ?? 0) > 65 ? 'right' : 'left'}
        aria-label={t('Campaign map')}
        style={mapGraphStyle}
      >
        <svg
          className="map-graph"
          viewBox={`0 0 100 ${mapPlotHeight}`}
          preserveAspectRatio="none"
          role="img"
          aria-hidden="true"
        >
          {edges.filter(edge => edgeVisible(edge.from, edge.to)).map(edge => {
            const a = CHAPTER_ONE_LAYOUT[edge.from];
            const b = CHAPTER_ONE_LAYOUT[edge.to];
            const aY = mapNodeY.get(edge.from);
            const bY = mapNodeY.get(edge.to);
            if (!a || !b || aY === undefined || bY === undefined) return null;
            const locked = !travelAllowedDestination(edge.to, quests, character)
              || !travelAllowedDestination(edge.from, quests, character);
            const fromHere = (edge.from === character.location && routesHere.includes(edge.to))
              || (edge.to === character.location && routesHere.includes(edge.from));
            const questNextStepRoute = Boolean(
              nextQuestStep
              && (
                (edge.from === character.location && edge.to === nextQuestStep)
                || (edge.to === character.location && edge.from === nextQuestStep)
              ),
            );
            const edgeClass = locked
              ? 'map-edge locked'
              : questNextStepRoute
                ? 'map-edge quest-next-step-route'
                : fromHere
                  ? 'map-edge from-current'
                  : 'map-edge';
            return (
              <line
                key={`${edge.from}-${edge.to}`}
                x1={mapNodeX.get(edge.from)}
                y1={aY}
                x2={mapNodeX.get(edge.to)}
                y2={bY}
                className={edgeClass}
                data-testid={questNextStepRoute ? 'map-edge-next-step' : undefined}
              />
            );
          })}
        </svg>
        <div className="map-graph-nodes">
          {visiblePlaces.map(({ name: place, state }) => {
            const pos = CHAPTER_ONE_LAYOUT[place];
            const questMark = isQuestDestination(place, active);
            const questNextStep = place === nextQuestStep;
            const canTravel = routesHere.includes(place);
            const plate = state === 'locked' ? null : locationPlateSrc(place);
            return (
              <button
                type="button"
                key={place}
                className={`map-graph-node ${state}${questMark ? ' quest-destination' : ''}${questNextStep ? ' quest-next-step' : ''}`}
                data-reachable={canTravel}
                aria-description={canTravel && state === 'visited' ? t('Available route') : undefined}
                style={{ left: `${mapNodeX.get(place) ?? pos.x}%`, top: `${mapNodeY.get(place) ?? 0}px` }}
                aria-label={`${displayLocation(place, locale)} · ${t(mapStatusLabelKey(state))}${questNextStep ? ` · ${t('Next stop')}` : ''}${questMark ? ` · ${t('Quest destination')}` : ''}`}
                title={displayLocation(place, locale)}
                data-testid={state === 'current' ? 'map-node-current' : questNextStep ? 'map-node-next-step' : undefined}
                onClick={() => pickDestination(place)}
              >
                <span className="map-node-glyph" aria-hidden="true">
                  {plate ? (
                    <span className="map-node-art" style={{ backgroundImage: `url("${plate}")` }} />
                  ) : (
                    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2">
                      <rect x="5" y="10" width="14" height="11" rx="2" />
                      <path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v4" />
                    </svg>
                  )}
                  {questMark && <span className="map-node-quest-tag">✦</span>}
                </span>
                <span className="map-node-label">{displayLocationShort(place, locale)}</span>
                {place === BELL_WARDEN_PIT && pitBlockedByLevel(character.level ?? 1, quests) ? (
                  <span className="map-node-level-tag">{t('From level 3')}</span>
                ) : null}
              </button>
            );
          })}
        </div>
      </div>

      <details className="map-legend-details">
        <summary>{t('Map legend')}</summary>
        <ul className="map-legend" aria-label={t('Map legend')}>
          <li><span className="legend-dot current" /> {t('You are here')}</li>
          <li><span className="legend-dot adjacent" /> {t('Available route')}</li>
          <li><span className="legend-dot visited" /> {t('Visited')}</li>
          <li><span className="legend-dot locked" /> {t('Locked route')}</li>
          <li><span className="legend-dot quest" /> {t('Quest destination')}</li>
          <li><span className="legend-route-line" aria-hidden="true" /> {t('Toward the quest')}</li>
        </ul>
      </details>

      <article
        className="map-current-card map-fantasy-current map-resume-card"
        data-testid="map-resume-card"
        aria-labelledby="map-you-are-here"
      >
        <p className="eyebrow map-you-are-here-label">{t('You are here')}</p>
        <h2 id="map-you-are-here" data-testid="map-resume-location">
          <span aria-hidden="true">{mapLocationEmoji(character.location)}</span>{' '}
          {displayLocation(character.location, locale)}
        </h2>
        {fight ? (
          <div
            className="map-resume-combat"
            data-testid="map-combat-interrupt"
            data-in-combat="true"
            role="status"
          >
            <p className="eyebrow">{t('Combat in progress')}</p>
            <p>
              {fight.enemyName
                ? (
                  <>
                    <strong>{t(fight.enemyName)}</strong>
                    {fight.enemyHpLine ? ` · HP ${fight.enemyHpLine}` : ''}
                  </>
                )
                : t('A fight is still open — return to Play to finish it.')}
            </p>
            <p className="map-resume-combat-turn">
              {fight.playerTurn
                ? t('Your turn — return to Play to choose an action.')
                : t('Enemy turn — return to Play to see the next beat.')}
            </p>
          </div>
        ) : null}
        <p className="map-explored-meta" data-testid="map-explored-count">
          {t('Explored places')}: {exploredCount}
        </p>
        {active && (
          <p
            className="map-quest-context"
            data-testid="map-still-open-objective"
            data-still-open="true"
            data-what-next="true"
          >
            <span className="eyebrow">{t('Still open')} · {t('CURRENT OBJECTIVE')}</span>
            <strong className="map-quest-objective-label">{t(active.label)}</strong>
            {active.location === character.location
              ? t('Your quest leads you here.')
              : active.location
                ? `${t('Quest points toward')}: ${displayLocation(active.location, locale)}`
                : t(active.hint)}
            {nextQuestStep ? (
              <span className="map-next-step" data-testid="map-next-step">
                <span className="eyebrow">{t('NEXT STEP')}</span>
                <strong>{displayLocation(nextQuestStep, locale)}</strong>
                {questDestination && nextQuestStep !== questDestination ? (
                  <small>
                    {t('On the way to')}: {displayLocation(questDestination, locale)}
                  </small>
                ) : null}
                <button
                  type="button"
                  className="primary"
                  data-testid="map-next-step-travel"
                  disabled={busy}
                  onClick={() => onTravel(buildTravelAction(nextQuestStep))}
                >
                  {t('Travel to the next stop')} <span aria-hidden="true">→</span>
                </button>
              </span>
            ) : null}
            {levelGateNotice ? (
              <span className="map-quest-level-gate" role="status">{levelGateNotice}</span>
            ) : null}
          </p>
        )}
        {onContinueAdventure && (
          <button
            type="button"
            className={fight ? 'primary map-resume-continue' : 'text-button map-resume-continue map-return-link'}
            data-testid="map-continue-adventure"
            data-action={fight ? 'return-to-fight' : 'continue-adventure'}
            disabled={busy}
            onClick={onContinueAdventure}
          >
            {fight ? t('Return to the fight') : t('Return to the game')}{' '}
            <span aria-hidden="true">→</span>
          </button>
        )}
        {(currentBeat && !fight) || memoryEcho ? (
          <details className="map-resume-memory">
            <summary>{t('Location notes')}</summary>
            {currentBeat && !fight ? <p className="map-current-beat">{t(currentBeat)}</p> : null}
            {memoryEcho ? (
              <p className="map-resume-echo" data-testid="map-resume-echo">
                <span className="eyebrow">{t('They remember')}</span>
                {memoryEcho}
              </p>
            ) : null}
          </details>
        ) : null}
      </article>

      <div className="map-quick-links" role="navigation" aria-label={t('Map links')}>
        {onOpenQuests && (
          <button type="button" className="text-button" onClick={onOpenQuests}>
            {t('Current quest')}
          </button>
        )}
        {onOpenJournal && (
          <button type="button" className="text-button" onClick={onOpenJournal}>
            {t('Journal')}
          </button>
        )}
      </div>

      {routesHere.length > 0 && (
        <details className="map-routes-card">
          <summary>{t('Reachable from here')} · {routesHere.length}</summary>
          <ol className="map-route-list">
            {routesHere.map(route => (
              <li key={route}>
                <button type="button" className="text-button" onClick={() => pickDestination(route)}>
                  <span aria-hidden="true">{mapLocationEmoji(route)}</span> {displayLocation(route, locale)}
                  {isQuestDestination(route, active) && (
                    <span className="map-quest-tag">{questTagLabel}</span>
                  )}
                </button>
              </li>
            ))}
          </ol>
        </details>
      )}

      <details className="map-known-list">
        <summary>{t('Known places')} · {visiblePlaces.length}</summary>
        <ul>
          {visiblePlaces.map(({ name, state }) => {
            const beat = state === 'locked' ? null : locationDescription(name, locations);
            const questMark = isQuestDestination(name, active);
            return (
              <li key={name}>
                <button type="button" className="map-known-row" onClick={() => pickDestination(name)}>
                  <span className="map-known-icon" aria-hidden="true">{mapLocationEmoji(name)}</span>
                  <span className="map-known-copy">
                    <strong>{displayLocation(name, locale)}</strong>
                    <small>{t(mapStatusLabelKey(state))}{questMark ? ` · ${questTagLabel}` : ''}</small>
                    {beat && <span className="map-known-beat">{displayArrivalBeat(beat, locale)}</span>}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </details>

      {selected && selectedRef && (
        <div
          className="map-location-sheet"
          role="dialog"
          aria-modal="true"
          aria-labelledby="map-sheet-title"
          onClick={closeSheet}
        >
          <article
            className="map-location-sheet-card"
            key={selected}
            onClick={event => event.stopPropagation()}
          >
            {selectedPlate && <div className="map-sheet-art" aria-hidden="true" style={{ backgroundImage: `url("${selectedPlate}")` }} />}
            <button type="button" className="icon-button map-sheet-close" aria-label={t('Close')} onClick={closeSheet}>×</button>
            <p className="eyebrow">
              {selectedState ? t(mapStatusLabelKey(selectedState)) : t('Discovered')}
              {selectedState === 'visited' && routesHere.includes(selected) ? ` · ${t('Available route')}` : null}
            </p>
            <h2 id="map-sheet-title">
              {displayLocation(selected, locale)}
            </h2>
            {questAtSelected && active && (
              <p className="map-sheet-quest" role="status">
                <span className="eyebrow">{t('CURRENT OBJECTIVE')}</span>
                {t(active.label)}
                {levelGateNotice ? (
                  <span className="map-quest-level-gate">{levelGateNotice}</span>
                ) : null}
              </p>
            )}
            {!selectedLock && (
              <p>
                {selectedRef.arrival_beat
                  ? displayArrivalBeat(selectedRef.arrival_beat, locale)
                  : t('No description yet for this place.')}
              </p>
            )}
            {fight ? (
              <p className="map-sheet-muted">{t('A fight is still open — return to Play to finish it.')}</p>
            ) : firstStop ? (
              <button type="button" className="primary" onClick={() => setSelected(firstStop)}>
                {t('Next stop')} · {displayLocation(firstStop, locale)} <span aria-hidden="true">→</span>
              </button>
            ) : selectedTravel?.canTravel ? (
              <button
                type="button"
                className="primary"
                data-testid="map-sheet-set-out"
                disabled={busy}
                onClick={handleTravel}
              >
                {busy ? t('Sending your action…') : t('Set out')}
              </button>
            ) : (
              <p className="map-sheet-muted">
                {t(selectedLock ?? selectedTravel?.reasonKey ?? 'This path is not open yet.')}
              </p>
            )}
            {onOpenQuests && questAtSelected && (
              <button type="button" className="text-button" onClick={onOpenQuests}>
                {t('Open current quest')}
              </button>
            )}
          </article>
        </div>
      )}
    </section>
  );
}
