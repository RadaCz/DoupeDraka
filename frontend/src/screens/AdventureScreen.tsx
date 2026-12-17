import { useLayoutEffect, useMemo, useRef, useState } from 'react';
import { dismissExploreDiceCoach, exploreDiceCoachDismissed, shouldShowExploreDiceCoach } from '../game/playerOnboarding';
import { isExploreDiceChip } from '../game/exploreDice';
import {
  ActionComposer,
  ActionOutcomePanel,
  PlayAdventureTopBar,
  PlayCharacterStatusRail,
  PlayCoachingStrip,
  PlayJournal,
  PlayErrorPanel,
  TurnDeltaStrip,
  type PlayScreenProps,
} from './sharedPlayUI';
import { AdventureSceneContext } from './AdventureSceneContext';
import { PlaySceneIllustration } from '../components/PlaySceneIllustration';
import { buildSceneContextView } from '../game/sceneContextModel';
import { useI18n } from '../i18n';
import { displayArrivalBeat, displayLocation, presentEngineEventLine } from '../i18n/gameDisplay';
import { playActionChips } from '../game/gameActions';
import { locationDescription } from '../map/worldMap';
import { advanceReplyReveal, replyScrollDelta, type ReplyRevealState } from './adventureReplyReveal';

function extractMoralChoiceOptions(eventResult: string): string[] | null {
  const matches = [...eventResult.matchAll(/'([^']+)'/g)].map(m => m[1]);
  if (matches.length >= 2 && eventResult.includes(' / ')) {
    return matches.slice(0, 4);
  }
  return null;
}

function normalizeChoiceToken(value: string): string {
  return value.toLowerCase().replace(/\s+/g, ' ').trim();
}

function resolveMoralChoiceButtons(
  options: string[],
  composerChips: ReturnType<typeof playActionChips>,
  t: (key: string) => string,
): Array<{ key: string; label: string; action: string }> | null {
  const actionable = composerChips.filter(chip => Boolean(chip.action));
  if (!actionable.length) {
    return options.map(option => ({ key: option, label: option, action: option }));
  }
  const resolved = options.map((option) => {
    const needle = normalizeChoiceToken(option);
    const chip = actionable.find((row) => {
      const action = normalizeChoiceToken(row.action ?? '');
      const label = normalizeChoiceToken(t(row.label));
      return action === needle || label === needle || needle.includes(action) || action.includes(needle);
    });
    return {
      key: option,
      label: option,
      action: chip?.action ?? option,
    };
  });
  const composerAlreadySurfaces = resolved.every(row =>
    actionable.some(chip => normalizeChoiceToken(chip.action ?? '') === normalizeChoiceToken(row.action)),
  );
  if (composerAlreadySurfaces) return null;
  return resolved;
}

function MoralChoiceCard({
  character,
  events,
  locations,
  spells,
  latestResult,
  onAction,
  busy,
}: {
  character: PlayScreenProps['character'];
  events: PlayScreenProps['events'];
  locations: PlayScreenProps['locations'];
  spells: PlayScreenProps['spells'];
  latestResult: string;
  onAction: (action: string) => void;
  busy: boolean;
}) {
  const { t, locale } = useI18n();
  const options = useMemo(() => extractMoralChoiceOptions(latestResult), [latestResult]);
  const choices = useMemo(() => {
    if (!options || options.length < 2) return null;
    const hasPotion = character.inventory.some(item => item.toLowerCase().includes('potion'));
    const chips = playActionChips(
      character,
      events,
      locations,
      t,
      spells.length > 0,
      hasPotion,
      locale,
    );
    return resolveMoralChoiceButtons(options, chips, t);
  }, [character, events, locations, locale, options, spells.length, t]);

  if (!choices || choices.length < 2) return null;

  return (
    <div
      className="quest-next-card moral-choice-card"
      role="complementary"
      aria-label={t('Choice')}
      data-testid="play-moral-choice-card"
    >
      <p className="eyebrow">{t('MAKE YOUR CHOICE')}</p>
      <div className="moral-choice-actions">
        {choices.map((choice) => (
          <button
            key={choice.key}
            type="button"
            className="moral-choice-chip"
            disabled={busy}
            data-action={choice.action}
            onClick={() => onAction(choice.action)}
          >
            {choice.label}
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
  const {
    character,
    events,
    turnDelta,
    questToast,
    onOpenQuests,
    onOpenJournal,
    onOpenMap,
    onOpenFeedback,
    onOpenSheet,
    locations,
    economy,
  } = props;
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

  const [dismissedCoachHero, setDismissedCoachHero] = useState<string | null>(null);
  const showExploreDiceCoach = dismissedCoachHero !== character.id
    && shouldShowExploreDiceCoach(character, events)
    && playActionChips(character, events, locations, t, props.spells.length > 0,
      character.inventory.some(item => item.toLowerCase().includes('potion')), locale).some(isExploreDiceChip);

  const replyRef = useRef<HTMLDivElement>(null);
  const sceneScrollRef = useRef<HTMLDivElement>(null);
  const latestEvent = events[events.length - 1];
  const initialCellarTip = events.length === 0 && character.location === 'The Whispering Cellar'
    && !character.quest_flags?.bell_quest_accepted;
  const coaching = (
    <PlayCoachingStrip
      character={character}
      events={events}
      onOpenQuests={onOpenQuests}
      suppressScenePrompt={hasPersistentScene}
    />
  );
  const revealState = useRef<ReplyRevealState>({
    heroId: character.id,
    settledEventId: latestEvent?.id,
    submitted: false,
  });
  useLayoutEffect(() => {
    const next = advanceReplyReveal(revealState.current, character.id, latestEvent?.id, props.busy);
    revealState.current = next.state;
    if (!next.reveal) return;
    const scene = sceneScrollRef.current;
    if (!scene || !scene.clientHeight || getComputedStyle(scene).overflowY !== 'auto') return;
    // Scroll the latest narration beat — not the whole peek box — so mobile full-chronicle
    // feeds still bring the new reply into the play-chapter-main scrollport.
    const replyRoot = replyRef.current;
    const revealTarget = replyRoot?.querySelector('.journal-beat:last-child .journal-narration')
      ?? replyRoot;
    if (!revealTarget || !(revealTarget instanceof HTMLElement) || !revealTarget.clientHeight) return;
    const bounds = scene.getBoundingClientRect();
    const top = bounds.top + scene.clientTop;
    const delta = replyScrollDelta(
      { top, bottom: top + scene.clientHeight },
      revealTarget.getBoundingClientRect(),
    );
    if (delta !== 0) scene.scrollTop += delta;
  }, [character.id, props.busy, latestEvent?.id, latestEvent?.result.length]);

  return (
    <section
      className="screen game-screen adventure-screen text-first play-fantasy-screen play-scene-dominant play-chapter-one-layout"
      data-play-composition="scene-dominant"
    >
      <PlayAdventureTopBar placeName={placeName} character={character} />

      <div className="play-chapter-body">
        <div ref={sceneScrollRef} className="play-chapter-main">
          {!character.in_combat ? (
            <div className="play-world-stage" data-testid="play-world-stage">
              <PlaySceneIllustration
                location={character.location || 'The Whispering Cellar'}
                atmosphere={atmosphereBeat}
              />
              {hasPersistentScene ? (
                <AdventureSceneContext
                  character={character}
                  busy={props.busy}
                  expandedByDefault={false}
                  autoExpandOnArrive={false}
                  playerFacingCompact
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
            </div>
          ) : null}

          <div ref={replyRef} className="game-play-story game-play-story-peek" data-testid="play-story-peek">
            <PlayJournal {...props} preferPersistentScene={hasPersistentScene} suppressNpcTopics />
          </div>
          {showExploreDiceCoach && (
            <div
              className="explore-dice-onboarding"
              data-testid="explore-dice-onboarding"
              role="complementary"
              aria-label={t('Explore tip')}
            >
              {initialCellarTip ? coaching : (
                <p>{t('Roll the d6 to survey. Each roll can reveal tracks, gold, or danger — try it now.')}</p>
              )}
              <button
                type="button"
                className="text-button explore-dice-onboarding-dismiss"
                onClick={() => {
                  dismissExploreDiceCoach(character.id);
                  setDismissedCoachHero(character.id);
                }}
              >
                {t('Got it')}
              </button>
            </div>
          )}
          {(!initialCellarTip || (!showExploreDiceCoach && !exploreDiceCoachDismissed(character.id))) && coaching}
        </div>

        <PlayCharacterStatusRail
          character={character}
          economy={economy}
          busy={props.busy}
          onOpenSheet={onOpenSheet}
          onOpenQuests={onOpenQuests}
          onOpenMap={onOpenMap}
          onOpenJournal={onOpenJournal}
          onOpenFeedback={onOpenFeedback}
        />
      </div>

      <div className="play-chapter-foot">
        <TurnDeltaStrip message={turnDelta} />
        <ActionOutcomePanel
          feedback={props.actionFeedback}
          onDismiss={props.onDismissActionFeedback}
          onAction={props.onAction}
          busy={props.busy}
        />
        {questToast ? <p className="quest-step-toast" role="status">{questToast}</p> : null}
        <MoralChoiceCard
          character={character}
          events={events}
          locations={locations}
          spells={props.spells}
          latestResult={latestResult}
          onAction={props.onAction}
          busy={props.busy}
        />
        <PlayErrorPanel error={props.error} onOpenSettings={props.onOpenSettings} onRetry={props.onRetryError} />
        <ActionComposer {...props} />
      </div>
    </section>
  );
}
