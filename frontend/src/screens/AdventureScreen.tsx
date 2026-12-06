import { useMemo } from 'react';
import {
  ActionComposer,
  ActionOutcomePanel,
  PlayCoachingStrip,
  PlayJournal,
  PlayErrorPanel,
  PlaySceneChrome,
  TurnDeltaStrip,
  type PlayScreenProps,
} from './sharedPlayUI';
import { AdventureSceneContext } from './AdventureSceneContext';
import { PlaySceneIllustration } from '../components/PlaySceneIllustration';
import { buildSceneContextView } from '../game/sceneContextModel';
import { useI18n } from '../i18n';
import { presentEngineEventLine } from '../i18n/gameDisplay';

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

export function AdventureScreen(props: PlayScreenProps) {
  const { character, events, turnDelta, questToast, onOpenQuests } = props;
  const { t, locale } = useI18n();
  const latestResult = events.length > 0 ? events[events.length - 1].result : '';
  const sceneContext = useMemo(() => buildSceneContextView(character), [character]);
  const hasPersistentScene = Boolean(sceneContext);
  const atmosphereBeat = useMemo(() => {
    if (!sceneContext?.atmosphere) return null;
    const translated = t(sceneContext.atmosphere);
    if (translated !== sceneContext.atmosphere) return translated;
    return presentEngineEventLine(sceneContext.atmosphere, locale);
  }, [sceneContext?.atmosphere, t, locale]);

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
        <PlaySceneIllustration
          location={character.location || 'The Whispering Cellar'}
          atmosphere={atmosphereBeat}
        />
      ) : null}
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
      {/* Latest DM beat only — full chronicle lives under Deník, not the primary scene. */}
      <div className="game-play-story game-play-story-peek" data-testid="play-story-peek">
        <PlayJournal {...props} preferPersistentScene={hasPersistentScene} />
      </div>
      <PlayErrorPanel error={props.error} onOpenSettings={props.onOpenSettings} onRetry={props.onRetryError} />
      <ActionComposer {...props} />
    </section>
  );
}