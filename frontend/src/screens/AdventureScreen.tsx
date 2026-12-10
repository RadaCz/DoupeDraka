import { useMemo } from 'react';
import {
  ActionComposer,
  ActionOutcomePanel,
  PlayCoachingStrip,
  PlayJournal,
  PlayErrorPanel,
  PlaySceneChrome,
  PlayWorldShortcuts,
  PlayMarketTradeCard,
  TurnDeltaStrip,
  type PlayScreenProps,
} from './sharedPlayUI';
import { AdventureSceneContext } from './AdventureSceneContext';
import { PlaySceneIllustration } from '../components/PlaySceneIllustration';
import { buildSceneContextView } from '../game/sceneContextModel';
import { useI18n } from '../i18n';
import { displayArrivalBeat, displayLocation, presentEngineEventLine } from '../i18n/gameDisplay';
import { firstSessionPlayHint } from '../game/gameActions';
import { locationDescription } from '../map/worldMap';

function extractMoralChoiceOptions(eventResult: string): string[] | null {
  const matches = [...eventResult.matchAll(/'([^']+)'/g)].map(m => m[1]);
  if (matches.length >= 2 && eventResult.includes(' / ')) {
    return matches.slice(0, 4);
  }
  return null;
}

function MoralChoiceCard({
  latestResult,
  onAction,
  busy,
}: {
  latestResult: string;
  onAction: (action: string) => void;
  busy: boolean;
}) {
  const { t } = useI18n();
  const options = useMemo(() => extractMoralChoiceOptions(latestResult), [latestResult]);

  if (!options || options.length < 2) return null;

  return (
    <div
      className="quest-next-card"
      style={{ marginBottom: '8px', borderColor: 'var(--gold)' }}
      role="complementary"
      aria-label={t('Choice')}
    >
      <p className="eyebrow">{t('MAKE YOUR CHOICE')}</p>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '6px' }}>
        {options.map((option) => (
          <button
            key={option}
            type="button"
            className="play-coaching-quest-link"
            disabled={busy}
            onClick={() => onAction(option)}
            style={{ fontSize: '0.82rem', padding: '7px 12px' }}
          >
            {option}
          </button>
        ))}
      </div>
    </div>
  );
}

/** Genuine authored arrival beat — never invent; skip if it duplicates plate atmosphere. */
function OpeningNarration({
  location,
  locations,
  atmosphere,
}: {
  location: string;
  locations: PlayScreenProps['locations'];
  atmosphere: string | null;
}) {
  const { locale } = useI18n();
  const raw = locationDescription(location, locations);
  if (!raw) return null;
  const beat = displayArrivalBeat(raw, locale);
  if (!beat.trim()) return null;
  if (atmosphere && roughlySameLine(beat, atmosphere)) return null;
  return (
    <article className="play-opening-narration" data-testid="play-opening-narration">
      <p className="play-opening-narration-prose">{beat}</p>
    </article>
  );
}

function FirstTurnHint({ character }: { character: PlayScreenProps['character'] }) {
  const { t } = useI18n();
  const hint = firstSessionPlayHint(character, t);
  if (!hint) return null;
  return (
    <p className="play-first-turn-hint" role="status" data-testid="play-first-turn-hint">
      {hint}
    </p>
  );
}

function roughlySameLine(a: string, b: string): boolean {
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

export function AdventureScreen(props: PlayScreenProps) {
  const { character, events, turnDelta, questToast, onOpenQuests, onOpenMap, onOpenFeedback, locations } = props;
  const { t, locale } = useI18n();
  const latestResult = events.length > 0 ? events[events.length - 1].result : '';
  const sceneContext = useMemo(() => buildSceneContextView(character), [character]);
  const hasPersistentScene = Boolean(sceneContext);
  const placeName = displayLocation(character.location || 'The Whispering Cellar', locale);
  const atmosphereBeat = useMemo(() => {
    if (!sceneContext?.atmosphere) return null;
    const translated = t(sceneContext.atmosphere);
    if (translated !== sceneContext.atmosphere) return translated;
    return presentEngineEventLine(sceneContext.atmosphere, locale);
  }, [sceneContext?.atmosphere, t, locale]);

  const showDmPeek = hasPersistentScene
    || events.length > 0
    || Boolean(props.busy)
    || props.turnPhase === 'recovering'
    || events.length === 0;

  return (
    <section
      className="screen game-screen adventure-screen text-first play-fantasy-screen play-scene-dominant"
      data-play-composition="scene-dominant"
    >
      <PlaySceneChrome
        character={character}
        economy={props.economy}
        events={events}
        suppressQuestStrip={hasPersistentScene}
        coaching={(
          <PlayCoachingStrip
            character={character}
            events={events}
            onOpenQuests={onOpenQuests}
            suppressScenePrompt={hasPersistentScene}
          />
        )}
      />

      {!character.in_combat ? (
        <div className="play-world-stage" data-testid="play-world-stage">
          <div className="play-world-stage-head">
            <h1 className="play-world-location" id="play-scene-title" data-testid="play-world-location">
              {placeName}
            </h1>
            <PlayWorldShortcuts
              onOpenQuests={onOpenQuests}
              onOpenMap={onOpenMap}
              onOpenFeedback={onOpenFeedback}
              busy={props.busy}
            />
          </div>
          <PlaySceneIllustration
            location={character.location || 'The Whispering Cellar'}
            atmosphere={atmosphereBeat}
          />
          {hasPersistentScene ? (
            <AdventureSceneContext
              character={character}
              busy={props.busy}
              expandedByDefault={false}
              atmosphereOnIllustration={Boolean(atmosphereBeat)}
              onAction={props.onAction}
              onOpenQuests={onOpenQuests}
            />
          ) : null}
          {events.length === 0 && hasPersistentScene ? (
            <OpeningNarration
              location={character.location || 'The Whispering Cellar'}
              locations={locations}
              atmosphere={atmosphereBeat}
            />
          ) : null}
          {!character.in_combat && events.length === 0 && hasPersistentScene ? (
            <FirstTurnHint character={character} />
          ) : null}
        </div>
      ) : null}

      <TurnDeltaStrip message={turnDelta} />
      <ActionOutcomePanel
        feedback={props.actionFeedback}
        onDismiss={props.onDismissActionFeedback}
        onAction={props.onAction}
        busy={props.busy}
      />
      {questToast ? <p className="quest-step-toast" role="status">{questToast}</p> : null}
      <MoralChoiceCard
        latestResult={latestResult}
        onAction={props.onAction}
        busy={props.busy}
      />
      {showDmPeek ? (
        <div className="game-play-story game-play-story-peek" data-testid="play-story-peek">
          <PlayJournal {...props} preferPersistentScene={hasPersistentScene} />
          {hasPersistentScene && events.length === 0 ? (
            <div
              className="journal-scene journal-presentation-text-first"
              role="log"
              aria-label={t('Adventure journal')}
            >
              <p className="journal-chronicle-empty">{t('Your story has not begun yet.')}</p>
            </div>
          ) : null}
        </div>
      ) : null}
      <PlayErrorPanel error={props.error} onOpenSettings={props.onOpenSettings} onRetry={props.onRetryError} />
      {props.onAction ? (
        <PlayMarketTradeCard character={character} busy={props.busy} onAction={props.onAction} />
      ) : null}
      <ActionComposer {...props} />
    </section>
  );
}
