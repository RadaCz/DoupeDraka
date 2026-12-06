import {
  ActionOutcomePanel,
  PlayErrorPanel,
  TurnDeltaStrip,
  type PlayScreenProps,
} from './sharedPlayUI';
import { CombatChronicleFold } from '../combat/CombatChronicleFold';
import { CombatActionDeck, CombatArena, CombatHeroStrip, CombatMoment } from '../combat/CombatUI';

export function CombatScreen(props: PlayScreenProps) {
  const { character, events, busy, turnPhase, turnDelta } = props;

  return (
    <section
      className="screen game-screen combat-screen combat-v2 text-first combat-fantasy-screen"
      aria-busy={busy}
      data-in-combat="true"
      data-testid="combat-fantasy-screen"
    >
      <CombatArena character={character} busy={busy} spells={props.spells} />
      <CombatHeroStrip character={character} />
      <TurnDeltaStrip message={turnDelta} />
      <ActionOutcomePanel
        feedback={props.actionFeedback}
        onDismiss={props.onDismissActionFeedback}
        onAction={props.onAction}
        busy={busy}
      />
      <CombatActionDeck
        character={character}
        spells={props.spells}
        busy={busy}
        onAction={props.onAction}
      />
      <PlayErrorPanel
        error={props.error}
        onOpenSettings={props.onOpenSettings}
        onRetry={props.onRetryError}
      />
      <div className="combat-v2-story">
        <CombatMoment
          character={character}
          events={events}
          busy={busy}
          turnPhase={turnPhase}
          spells={props.spells}
        />
        <CombatChronicleFold events={events} />
      </div>
    </section>
  );
}
