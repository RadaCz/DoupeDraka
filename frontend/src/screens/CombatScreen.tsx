import { useEffect, useMemo, useRef, useState } from 'react';
import {
  combatBasicsCoachDismissed,
  dismissCombatBasicsCoach,
  shouldShowCombatBasicsCoach,
} from '../game/playerOnboarding';
import {
  ActionOutcomePanel,
  PlayErrorPanel,
  PlaySceneChrome,
  TurnDeltaStrip,
  type PlayScreenProps,
} from './sharedPlayUI';
import { CombatChronicleFold } from '../combat/CombatChronicleFold';
import { CombatActionDeck, CombatArena, CombatHeroStrip, CombatMoment } from '../combat/CombatUI';
import { lastCombatBeat } from '../combat/combatActions';
import { AdventureSceneContext } from './AdventureSceneContext';
import { PlaySceneIllustration } from '../components/PlaySceneIllustration';
import { buildSceneContextView } from '../game/sceneContextModel';
import { useI18n } from '../i18n';
import { displayLocation, presentEngineEventLine } from '../i18n/gameDisplay';

export function CombatScreen(props: PlayScreenProps) {
  const { character, events, busy, turnPhase, turnDelta } = props;
  const { t, locale } = useI18n();
  const storyRef = useRef<HTMLDivElement>(null);
  const [dismissedCoachHero, setDismissedCoachHero] = useState<string | null>(null);
  const showCombatBasicsCoach = dismissedCoachHero !== character.id
    && shouldShowCombatBasicsCoach(character, events);
  const latestCombatBeat = useMemo(() => lastCombatBeat(events), [events]);
  const sceneContext = useMemo(
    () => buildSceneContextView(character, { includeDuringCombat: true }),
    [character],
  );
  const hasPersistentScene = Boolean(sceneContext);
  const placeName = displayLocation(character.location || 'The Whispering Cellar', locale);
  const atmosphereBeat = useMemo(() => {
    if (!sceneContext?.atmosphere) return null;
    const translated = t(sceneContext.atmosphere);
    if (translated !== sceneContext.atmosphere) return translated;
    return presentEngineEventLine(sceneContext.atmosphere, locale);
  }, [sceneContext?.atmosphere, t, locale]);

  useEffect(() => {
    if (!latestCombatBeat || !storyRef.current) return;
    const screen = storyRef.current.closest<HTMLElement>('.combat-screen');
    const outcome = storyRef.current.querySelector<HTMLElement>('[data-testid="combat-latest-outcome"]')
      ?? storyRef.current.querySelector<HTMLElement>('[data-testid="combat-survey-trigger"]')
      ?? storyRef.current.querySelector<HTMLElement>('[data-testid="combat-first-fight-guide"]')
      ?? storyRef.current.querySelector<HTMLElement>('.combat-intro-prose');
    const header = screen?.querySelector<HTMLElement>('.play-immersive-bar');
    const deck = screen?.querySelector<HTMLElement>('.combat-action-deck');
    if (!screen || !outcome || !header || !deck) return;

    const screenRect = screen.getBoundingClientRect();
    const outcomeRect = outcome.getBoundingClientRect();
    const visibleTop = Math.max(screenRect.top, header.getBoundingClientRect().bottom);
    const visibleBottom = Math.min(screenRect.bottom, deck.getBoundingClientRect().top - 8);
    const delta = outcomeRect.top < visibleTop
      ? outcomeRect.top - visibleTop
      : outcomeRect.bottom > visibleBottom
        ? outcomeRect.bottom - visibleBottom
        : 0;
    if (delta) screen.scrollTop = Math.max(0, screen.scrollTop + delta);
  }, [latestCombatBeat?.id, latestCombatBeat?.result]);

  return (
    <section
      className="screen game-screen combat-screen combat-v2 text-first combat-fantasy-screen play-scene-dominant"
      aria-busy={busy}
      data-in-combat="true"
      data-testid="combat-fantasy-screen"
      data-play-composition="scene-dominant"
    >
      <PlaySceneChrome
        character={character}
        economy={props.economy}
        events={events}
        combat
        busy={busy}
        turnPhase={turnPhase}
        suppressQuestStrip={hasPersistentScene}
      />

      <div className="play-world-stage play-world-stage-combat" data-testid="play-world-stage">
        <div className="play-world-stage-head">
          <h1 className="play-world-location" id="play-combat-title" data-testid="play-world-location">
            {placeName}
          </h1>
        </div>
        <PlaySceneIllustration
          location={character.location || 'The Whispering Cellar'}
          atmosphere={atmosphereBeat}
        />
        {hasPersistentScene ? (
          <AdventureSceneContext
            character={character}
            busy={busy}
            expandedByDefault={false}
            atmosphereOnIllustration={Boolean(atmosphereBeat)}
            readOnly
            onOpenQuests={props.onOpenQuests}
          />
        ) : null}
      </div>

      <CombatArena
        character={character}
        narrationEconomy={props.economy}
        busy={busy}
        turnPhase={turnPhase}
        spells={props.spells}
      />
      <CombatHeroStrip character={character} />
      <TurnDeltaStrip message={turnDelta} />
      <ActionOutcomePanel
        feedback={props.actionFeedback}
        onDismiss={props.onDismissActionFeedback}
        onAction={props.onAction}
        busy={busy}
      />
      <div
        ref={storyRef}
        className="combat-v2-story"
        data-testid="combat-latest-story"
        data-latest-beat-id={latestCombatBeat?.id ?? ''}
      >
        <CombatMoment
          character={character}
          events={events}
          busy={busy}
          turnPhase={turnPhase}
          spells={props.spells}
        />
        <CombatChronicleFold events={events} />
      </div>
      <PlayErrorPanel
        error={props.error}
        onOpenSettings={props.onOpenSettings}
        onRetry={props.onRetryError}
      />
      {showCombatBasicsCoach && (
        <div
          className="combat-basics-onboarding explore-dice-onboarding"
          data-testid="combat-basics-onboarding"
          role="complementary"
          aria-label={t('Combat tip')}
        >
          <p>
            {t('Tap Attack or a spell to act. When your main action is spent, tap End turn — the foe strikes back. Bonus actions like Second Wind use their own button.')}
          </p>
          <button
            type="button"
            className="text-button explore-dice-onboarding-dismiss"
            onClick={() => {
              dismissCombatBasicsCoach(character.id);
              setDismissedCoachHero(character.id);
            }}
          >
            {t('Got it')}
          </button>
        </div>
      )}
      <CombatActionDeck
        character={character}
        narrationEconomy={props.economy}
        spells={props.spells}
        busy={busy}
        turnPhase={turnPhase}
        onAction={props.onAction}
      />
    </section>
  );
}
