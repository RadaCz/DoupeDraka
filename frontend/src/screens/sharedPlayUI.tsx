import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { useOverlayDismiss } from '../hooks/useOverlayDismiss';
import type { TurnPhase } from '../pendingTurn';
import type { Character, Economy, JournalEvent, LocationReference, Spell } from '../types';
import { isLiteOnlyNarration } from '../economy/narratorAvailability';
import { useI18n } from '../i18n';
import { displayArrivalBeat, displayLocation, presentEngineEventLine } from '../i18n/gameDisplay';
import {
  bellWardenLevelGateNotice,
  isFallenError,
  actionRejectionCoach,
  playActionChips,
  primaryPlayChipKey,
  type PlayActionChip,
  resolveMarketShopChips,
  resolveNpcTopicChips,
  firstSessionPlayHint,
  scenePrompt,
} from '../game/gameActions';
import { clarifyOptionsFromMessage } from '../game/clarifyOptions';
import { locationDescription } from '../map/worldMap';
import { combatTurnStatusLine } from '../combat/combatTurnStatus';
import { SpellSlots } from '../components/characterVitals';
import { JournalChronicle } from '../journal/JournalChronicle';
import { visibleQuestTimelineForCharacter } from '../questProgress';
import { useMobilePlayLatestPrimary } from '../hooks/useMobilePlayLayout';
import {
  buildCastAction,
  CAST_BLOCK_MESSAGES,
  hasSpellSlots,
  heroSpellRows,
  spellEffectModeledForPlay,
  spellPickerBlockReasonKey,
} from '../spells/spellbook';
import { displaySpellName } from '../spells/spellDisplay';
import {
  dismissExploreDiceCoach,
} from '../game/playerOnboarding';
import {
  EXPLORE_DICE_SPIN_MS,
  exploreDiceLandDelayMs,
  firstExplorationRollAfterIndex,
  isExploreDiceChip,
  latestExplorationRollFromEvents,
} from '../game/exploreDice';
import { playExploreDiceLand, playExploreDiceRoll } from '../audio/gameAudio';
export interface ActionOutcomeFeedback {
  status: 'rejected' | 'clarification' | 'narrative_only';
  message: string;
  reasonCode?: string;
  suggestion?: string | null;
}

export interface PlayScreenProps {
  character: Character;
  economy?: Economy | null;
  events: JournalEvent[];
  spells: Spell[];
  locations: LocationReference[];
  busy: boolean;
  turnPhase?: TurnPhase;
  error: string | null;
  narrationStatus: 'narrated' | 'fallback' | null;
  turnDelta?: string | null;
  actionFeedback?: ActionOutcomeFeedback | null;
  questToast?: string | null;
  onAction: (action: string) => void;
  onResumePending?: () => void;
  onOpenSheet: () => void;
  onOpenMap?: () => void;
  onOpenSettings?: () => void;
  onCancelTurn?: () => void;
  onRetryError?: () => void;
  onOpenQuests?: () => void;
  onOpenJournal?: () => void;
  onOpenFeedback?: () => void;
  onDismissActionFeedback?: () => void;
}

export function TurnDeltaStrip({ message }: { message: string | null | undefined }) {
  if (!message) return null;
  return (
    <p className="turn-delta-strip" role="status" data-testid="turn-delta-strip">
      <span className="turn-delta-die" aria-hidden="true">⚄</span>
      <span>{message}</span>
    </p>
  );
}

/** Player-facing outcome for rejected / clarification turns (not a journal EventRecord). */
export function ActionOutcomePanel({
  feedback,
  onDismiss,
  onAction,
  busy = false,
}: {
  feedback: ActionOutcomeFeedback | null | undefined;
  onDismiss?: () => void;
  onAction?: (action: string) => void;
  busy?: boolean;
}) {
  const { t, locale } = useI18n();
  if (!feedback?.message) return null;
  const title = feedback.status === 'clarification'
    ? t('Needs clarification')
    : feedback.status === 'narrative_only'
      ? t('Story moment')
      : t('Action not performed');
  const message = presentEngineEventLine(feedback.message, locale);
  const clarifyChoices = feedback.status === 'clarification'
    ? clarifyOptionsFromMessage(feedback.message, locale)
    : [];
  return (
    <aside
      className={`action-outcome-panel action-outcome-${feedback.status}`}
      role="status"
      data-testid="action-outcome-panel"
      data-reason={feedback.reasonCode ?? ''}
    >
      <p className="eyebrow">{title}</p>
      <p className="action-outcome-message">{message}</p>
      {clarifyChoices.length > 0 && onAction ? (
        <div className="action-outcome-clarify-chips" data-testid="action-outcome-clarify-chips">
          {clarifyChoices.map(choice => (
            <button
              key={choice.action}
              type="button"
              className="action-outcome-clarify-chip"
              disabled={busy}
              onClick={() => onAction(choice.action)}
            >
              {choice.label}
            </button>
          ))}
        </div>
      ) : feedback.suggestion ? (
        <p className="action-outcome-hint">{feedback.suggestion}</p>
      ) : null}
      {onDismiss ? (
        <button type="button" className="text-button" onClick={onDismiss}>
          {t('Dismiss')}
        </button>
      ) : null}
    </aside>
  );
}

/** Quest + map affordances on the world stage (not buried in the ⋮ menu). */
export function PlayWorldShortcuts({
  onOpenQuests,
  onOpenMap,
  onOpenFeedback,
  busy = false,
}: {
  onOpenQuests?: () => void;
  onOpenMap?: () => void;
  onOpenFeedback?: () => void;
  busy?: boolean;
}) {
  const { t } = useI18n();
  if (!onOpenQuests && !onOpenMap && !onOpenFeedback) return null;
  return (
    <nav className="play-world-shortcuts" aria-label={t('Chapter navigation')} data-testid="play-world-shortcuts">
      {onOpenQuests ? (
        <button type="button" className="play-world-shortcut" disabled={busy} onClick={onOpenQuests}>
          <span aria-hidden="true">🎯</span>
          {t('Quests')}
        </button>
      ) : null}
      {onOpenMap ? (
        <button type="button" className="play-world-shortcut" disabled={busy} onClick={onOpenMap}>
          <span aria-hidden="true">⌖</span>
          {t('Map')}
        </button>
      ) : null}
      {onOpenFeedback ? (
        <button
          type="button"
          className="play-world-shortcut play-world-shortcut-feedback"
          disabled={busy}
          onClick={onOpenFeedback}
          data-testid="play-feedback-shortcut"
        >
          {t('Support')}
        </button>
      ) : null}
    </nav>
  );
}

/** Chapter One adventure: location + active quest only (no hero strip). */
export function PlayAdventureTopBar({
  placeName,
  character,
}: {
  placeName: string;
  character: Character;
}) {
  const { t } = useI18n();
  const questObjective = visibleQuestTimelineForCharacter(character).active;
  return (
    <header className="play-adventure-top-bar play-fantasy-chrome" role="banner">
      <h1
        className="play-adventure-top-location"
        id="play-scene-title"
        data-testid="play-world-location"
      >
        {placeName}
      </h1>
      {questObjective ? (
        <section
          className="play-adventure-top-quest"
          role="region"
          aria-label={t('CURRENT OBJECTIVE')}
          data-testid="play-top-quest"
        >
          <span className="eyebrow">{t('CURRENT OBJECTIVE')}</span>
          <span className="play-adventure-top-quest-label">{t(questObjective.label)}</span>
        </section>
      ) : null}
    </header>
  );
}

/** Compact vitals rail — character status beside the narrative column. */
export function PlayCharacterStatusRail({
  character,
  economy,
  busy = false,
  onOpenSheet,
  onOpenQuests,
  onOpenMap,
  onOpenJournal,
  onOpenFeedback,
}: {
  character: Character;
  economy?: Economy | null;
  busy?: boolean;
  onOpenSheet?: () => void;
  onOpenQuests?: () => void;
  onOpenMap?: () => void;
  onOpenJournal?: () => void;
  onOpenFeedback?: () => void;
}) {
  const { t, locale } = useI18n();
  const hpRatio = character.max_hp > 0
    ? Math.max(0, Math.min(100, (character.hp / character.max_hp) * 100))
    : 0;
  const liteNarratorOnly = isLiteOnlyNarration(economy);
  const showHudCredits = economy && !liteNarratorOnly;
  const manaLabel = economy ? economy.balance.toFixed(1) : '—';
  const monogram = (character.name || '?').trim().charAt(0).toLocaleUpperCase(locale);
  const questObjective = visibleQuestTimelineForCharacter(character).active;

  return (
    <aside className="play-character-rail" aria-label={t('Character')} data-testid="play-character-rail">
      <div className="play-character-rail-identity">
        <span className="play-hero-monogram" aria-hidden="true">{monogram}</span>
        <p className="play-hero-name" data-testid="play-hero-name">{character.name}</p>
        <p className="play-character-rail-level tabular-nums">
          {t('Level')} {character.level}
        </p>
      </div>
      <div
        className="play-immersive-stat play-immersive-hp play-hero-hp"
        role="group"
        aria-label={t('Hit points')}
      >
        <span className="play-immersive-hp-track" aria-hidden="true">
          <span style={{ width: `${hpRatio}%` }} className={hpRatio <= 25 ? 'critical' : ''} />
        </span>
        <span className="play-immersive-num tabular-nums" data-testid="play-hero-hp">
          {character.hp}<span className="play-immersive-num-dim"> / {character.max_hp}</span>
        </span>
      </div>
      <p className="play-character-rail-ac" title={t('ARMOR CLASS')}>
        <span className="play-immersive-stat-glyph" aria-hidden="true">🛡</span>
        <span className="play-immersive-num tabular-nums">{character.armor_class}</span>
      </p>
      {hasSpellSlots(character) && (
        <p className="play-character-rail-slots tabular-nums" title={t('Spell slots')}>
          <span aria-hidden="true">✦</span>
          <SpellSlots character={character} t={t} />
        </p>
      )}
      {showHudCredits ? (
        <p className="play-character-rail-credits tabular-nums" title={t('NARRATOR CREDITS')}>
          <span aria-hidden="true">⚡</span>
          {manaLabel}
        </p>
      ) : null}
      <nav
        className="play-character-rail-nav"
        aria-label={t('Chapter navigation')}
        data-testid="play-world-shortcuts"
      >
        {onOpenSheet ? (
          <button type="button" className="play-character-rail-link" disabled={busy} onClick={onOpenSheet}>
            {t('Inventory')}
          </button>
        ) : null}
        {onOpenQuests ? (
          <button type="button" className="play-character-rail-link" disabled={busy} onClick={onOpenQuests}>
            {t('Quests')}
          </button>
        ) : null}
        {onOpenMap ? (
          <button type="button" className="play-character-rail-link" disabled={busy} onClick={onOpenMap}>
            {t('Map')}
          </button>
        ) : null}
        {onOpenJournal ? (
          <button
            type="button"
            className="play-character-rail-link"
            disabled={busy}
            onClick={onOpenJournal}
            data-testid="play-journal-shortcut"
          >
            {t('Journal')}
          </button>
        ) : null}
        {onOpenFeedback ? (
          <button
            type="button"
            className="play-character-rail-link"
            disabled={busy}
            onClick={onOpenFeedback}
            data-testid="play-feedback-shortcut"
          >
            {t('Support')}
          </button>
        ) : null}
      </nav>
    </aside>
  );
}

export function PlaySceneChrome({
  character,
  economy,
  events,
  combat,
  coaching,
  busy = false,
  turnPhase = 'idle',
  suppressQuestStrip = false,
}: {
  character: Character;
  economy?: Economy | null;
  events?: JournalEvent[];
  onOpenSheet?: () => void;
  combat?: boolean;
  coaching?: ReactNode;
  busy?: boolean;
  turnPhase?: TurnPhase;
  /** When AdventureSceneContext shows the objective, skip the HUD quest strip. */
  suppressQuestStrip?: boolean;
}) {
  const { t, locale } = useI18n();
  const hpRatio = character.max_hp > 0
    ? Math.max(0, Math.min(100, (character.hp / character.max_hp) * 100))
    : 0;
  const liteNarratorOnly = isLiteOnlyNarration(economy);
  const combatTurnLine = combat
    ? combatTurnStatusLine(character, t, { busy, turnPhase, liteNarratorOnly })
    : null;
  const showHudCredits = economy && !liteNarratorOnly;
  const manaLabel = economy ? economy.balance.toFixed(1) : '—';
  const questObjective = !combat
    ? visibleQuestTimelineForCharacter(character).active
    : null;
  const classKey = character.character_class || '';
  const classLabel = t(classKey) !== classKey
    ? t(classKey)
    : t(classKey.charAt(0).toUpperCase() + classKey.slice(1));
  const monogram = (character.name || '?').trim().charAt(0).toLocaleUpperCase(locale);

  return (
    <header className="play-immersive-bar play-fantasy-chrome" role="banner">
      <div className="play-immersive-bar-inner">
        {!combat ? <div className="play-hero-row">
          <div className="play-hero-identity">
            <span className="play-hero-monogram" aria-hidden="true">{monogram}</span>
            <div className="play-hero-copy">
              <p className="play-hero-name" data-testid="play-hero-name">{character.name}</p>
              <p className="play-hero-meta">
                <span>{classLabel}</span>
                <span aria-hidden="true"> · </span>
                <span>{t('Level')} {character.level}</span>
              </p>
              <div
                className="play-immersive-stat play-immersive-hp play-hero-hp"
                role="group"
                aria-label={t('Hit points')}
              >
                <span className="play-immersive-hp-track" aria-hidden="true">
                  <span style={{ width: `${hpRatio}%` }} className={hpRatio <= 25 ? 'critical' : ''} />
                </span>
                <span className="play-immersive-num tabular-nums" data-testid="play-hero-hp">
                  {character.hp}<span className="play-immersive-num-dim"> / {character.max_hp}</span>
                </span>
              </div>
            </div>
          </div>
          <div className="play-immersive-vitals" role="group" aria-label={t('ARMOR CLASS')}>
            <span className="play-immersive-stat play-immersive-ac" title={t('ARMOR CLASS')}>
              <span className="play-immersive-stat-glyph" aria-hidden="true">🛡</span>
              <span className="play-immersive-num tabular-nums">{character.armor_class}</span>
            </span>
            {!combat && hasSpellSlots(character) && (
              <span className="play-immersive-stat play-immersive-slots tabular-nums" title={t('Spell slots')}>
                <span className="play-immersive-stat-glyph" aria-hidden="true">✦</span>
                <SpellSlots character={character} t={t} />
              </span>
            )}
            {showHudCredits && (
              <span className="play-immersive-stat play-immersive-mana" title={t('NARRATOR CREDITS')}>
                <span className="play-immersive-stat-glyph" aria-hidden="true">⚡</span>
                <span className="play-immersive-num tabular-nums">{manaLabel}</span>
              </span>
            )}
          </div>
        </div> : null}
        {combat && combatTurnLine ? (
          <p
            className={`combat-turn-banner${busy ? ' combat-turn-banner-busy' : ''}`}
            role="status"
            aria-live="polite"
            data-testid="combat-immersive-turn-banner"
          >
            {combatTurnLine}
          </p>
        ) : null}
        {questObjective && !coaching && !suppressQuestStrip && (events?.length ?? 0) > 0 && (
          <p className="play-quest-strip" role="status">
            <span className="eyebrow">{t('CURRENT OBJECTIVE')}</span>
            <span>{t(questObjective.label)}</span>
          </p>
        )}
        {coaching}
      </div>
    </header>
  );
}

export function PlaySceneIntroCard({
  character,
  locations,
  onOpenQuests,
}: {
  character: Character;
  locations: LocationReference[];
  onOpenQuests?: () => void;
}) {
  const { t, locale } = useI18n();
  const beat = locationDescription(character.location, locations);
  const { active } = visibleQuestTimelineForCharacter(character);
  if (character.in_combat) return null;
  return (
    <article className="play-scene-intro-card play-scene-intro-compact" aria-label={t('Adventure journal')}>
      {active ? (
        <p className="eyebrow">{t('CURRENT OBJECTIVE')}</p>
      ) : (
        <p className="eyebrow">{t('GETTING STARTED')}</p>
      )}
      {!active && beat && (
        <p className="play-scene-arrival">{displayArrivalBeat(beat, locale)}</p>
      )}
      {active && (
        <p className="play-scene-quest-hint">
          <strong>{t(active.label)}</strong>
          <span> — {t(active.hint)}</span>
        </p>
      )}
      {onOpenQuests && (
        <button type="button" className="text-button play-scene-quest-link" onClick={onOpenQuests}>
          {t('View current quest')}
        </button>
      )}
    </article>
  );
}

export function PlayMarketTradeCard({
  character,
  busy,
  onAction,
}: {
  character: Character;
  busy: boolean;
  onAction: (action: string) => void;
}) {
  const { t, locale } = useI18n();
  const chips = resolveMarketShopChips(character, t, locale);
  if (!chips.length || character.in_combat) return null;
  return (
    <article className="play-market-card play-npc-compact" aria-labelledby="play-market-title" data-testid="play-market-trade">
      <p className="eyebrow">{t('Nib\'s stall')}</p>
      <h2 id="play-market-title" className="play-npc-title">{t('Buy & sell')}</h2>
      <p className="play-npc-blurb">{t('Buy potions or sell gear you carry — Nib trades at the Goblin Market.')}</p>
      <div className="play-npc-topics" role="group" aria-label={t('Market trade')}>
        {chips.map(chip => (
          <button
            key={chip.action}
            type="button"
            className="play-npc-topic"
            disabled={busy}
            data-action={chip.action}
            data-price-gp={chip.priceGp ?? undefined}
            data-afford={chip.afford === false ? 'false' : undefined}
            data-testid={chip.priceGp != null ? 'play-market-trade-chip' : undefined}
            onClick={() => onAction(chip.action)}
          >
            <strong>{chip.label}</strong>
            {chip.priceGp != null ? (
              <span className="tabular-nums" data-testid="play-market-trade-price">
                {chip.priceGp} {t('gp')}
              </span>
            ) : null}
          </button>
        ))}
      </div>
    </article>
  );
}

export function PlayNpcTopicsCard({
  character,
  busy,
  onAction,
}: {
  character: Character;
  busy: boolean;
  onAction: (action: string) => void;
}) {
  const { t } = useI18n();
  const topics = resolveNpcTopicChips(character, t);
  if (!topics.length || character.in_combat) return null;
  const npc = character.location === 'The Goblin Market' ? 'Nib' : character.location === 'The Shrine of the Forgotten' ? 'Caldus' : null;
  return (
    <article className="play-npc-card play-npc-compact" aria-labelledby="play-npc-title">
      <p className="eyebrow">{t('Conversation')}</p>
      <h2 id="play-npc-title" className="play-npc-title">{npc ?? t('Local contacts')}</h2>
      <p className="play-npc-blurb">
        {npc === 'Caldus'
          ? t('Caldus keeps the Shrine of the Forgotten — he knows about the stolen bell.')
          : npc === 'Nib'
            ? t('Nib runs a stall at the Goblin Market.')
            : t('Choose a topic to speak in this place.')}
      </p>
      <div className="play-npc-topics" role="group" aria-label={t('Conversation topics')}>
        {topics.map(topic => (
          <button
            key={topic.key}
            type="button"
            className="play-npc-topic"
            disabled={busy}
            onClick={() => onAction(topic.action)}
          >
            <strong>{topic.label}</strong>
            <span>{topic.blurb}</span>
          </button>
        ))}
      </div>
    </article>
  );
}

export function PlayCoachingStrip({
  character,
  events,
  onOpenQuests,
  suppressScenePrompt = false,
}: {
  character: Character;
  events: JournalEvent[];
  onOpenQuests?: () => void;
  /** Persistent Scene Context already covers place / objective coaching. */
  suppressScenePrompt?: boolean;
}) {
  const { t } = useI18n();
  const levelNotice = bellWardenLevelGateNotice(character, t);
  const firstHint = events.length === 0 && !character.in_combat
    ? firstSessionPlayHint(character, t)
    : null;
  const sceneLine = events.length === 0 || suppressScenePrompt
    ? null
    : scenePrompt(character, events, t);
  const prompt = sceneLine ?? firstHint;
  if (!prompt && !levelNotice) return null;
  const showQuestLink = Boolean(
    onOpenQuests && events.length > 0 && prompt && !suppressScenePrompt,
  );
  return (
    <div
      className={`play-coaching-strip${events.length === 0 ? ' play-coaching-strip-compact' : ''}`}
      role="region"
      aria-label={t('Scene coaching')}
    >
      {prompt ? (
        <p className="play-coaching-text" data-testid={events.length === 0 ? 'play-first-turn-hint' : undefined}>
          {prompt}
        </p>
      ) : null}
      {levelNotice ? <p className="play-coaching-level-gate" role="status">{levelNotice}</p> : null}
      {showQuestLink ? (
        <button type="button" className="play-coaching-quest-link" onClick={onOpenQuests}>
          {t('View current quest')}
        </button>
      ) : null}
    </div>
  );
}

/** @deprecated Use PlaySceneChrome — kept for tests that import the symbol. */
export function CompactHud({ character, onOpenSheet }: { character: Character; onOpenSheet: () => void }) {
  return <PlaySceneChrome character={character} events={[]} onOpenSheet={onOpenSheet} />;
}

export function PlayJournal({
  character,
  economy,
  events,
  busy,
  turnPhase,
  narrationStatus,
  actionFeedback,
  locations,
  onAction,
  onOpenQuests,
  onResumePending,
  onCancelTurn,
  preferPersistentScene = false,
  suppressNpcTopics = false,
}: Pick<PlayScreenProps, 'character' | 'economy' | 'events' | 'busy' | 'turnPhase' | 'narrationStatus' | 'actionFeedback' | 'locations' | 'onAction' | 'onOpenQuests' | 'onResumePending' | 'onCancelTurn'> & {
  /** When ScenePackage drives AdventureSceneContext, skip duplicate intro cards. */
  preferPersistentScene?: boolean;
  /** Scene-dominant Play: NPC topic verbs live in composer chips only. */
  suppressNpcTopics?: boolean;
}) {
  const { t } = useI18n();
  const latestPrimaryFeed = useMobilePlayLatestPrimary();
  const [thinkingSeconds, setThinkingSeconds] = useState(0);
  const liteNarratorWait = isLiteOnlyNarration(economy);
  const latestFeedKey = events.length
    ? `${events[events.length - 1]?.id ?? 0}:${events[events.length - 1]?.result.length ?? 0}`
    : 'empty';
  useEffect(() => {
    if (!busy) { setThinkingSeconds(0); return; }
    setThinkingSeconds(0);
    const started = Date.now();
    const timer = window.setInterval(() => setThinkingSeconds(Math.floor((Date.now() - started) / 1000)), 1000);
    return () => window.clearInterval(timer);
  }, [busy]);
  return (
    <div
      className="game-play-journal"
      role={turnPhase === 'recovering' && events.length === 0 ? 'log' : undefined}
      aria-label={turnPhase === 'recovering' && events.length === 0 ? t('Adventure journal') : undefined}
    >
      {narrationStatus === 'fallback' && economy?.tier !== 'lite' && (
        <p className="storyteller-status storyteller-status-fallback" role="status">
          {t('This turn used the backup storyteller. No credits were charged.')}
        </p>
      )}
      {events.length === 0 ? (
        preferPersistentScene ? null : (
          <div className="journal-scene journal-presentation-text-first journal-scene-first-visit" role="log" aria-label={t('Adventure journal')}>
            <PlaySceneIntroCard character={character} locations={locations} onOpenQuests={onOpenQuests} />
            {!suppressNpcTopics ? (
              <PlayNpcTopicsCard character={character} busy={busy} onAction={onAction} />
            ) : null}
            <div className="journal-first-visit-spacer" aria-hidden="true" />
          </div>
        )
      ) : (
        <JournalChronicle
          events={events}
          character={character}
          mode="play"
          scrollOnChange
          scrollKey={latestFeedKey}
          latestPrimary={latestPrimaryFeed}
        />
      )}
      {turnPhase === 'recovering' && !busy && onResumePending && (
        <div className="pending-turn-recovery" role="status">
          <p className="pending-turn-recovery-message">
            {t('Your last action may not have finished. You can try again without losing progress.')}
          </p>
          <div className="pending-turn-recovery-actions">
            <button type="button" className="ghost" onClick={onResumePending}>{t('Try again')}</button>
          </div>
        </div>
      )}
      {busy && !actionFeedback?.message && (
        <div className="thinking play-feed-thinking" data-lite-wait={liteNarratorWait ? 'true' : 'false'} role="status">
          <div key={thinkingSeconds >= 12 ? 'long' : thinkingSeconds >= 5 ? 'mid' : 'short'}>
            <span className="thinking-die" aria-hidden="true">◆</span>
            <span className="thinking-elapsed">
              {turnPhase === 'sending'
                ? t('Sending your action…')
                : turnPhase === 'resolved'
                  ? (liteNarratorWait
                    ? t('Dice settled — story text is on its way…')
                    : t('The dice have spoken. The narrator continues…'))
                  : turnPhase === 'recovering'
                    ? t('Restoring the saved result…')
                    : liteNarratorWait
                      ? (thinkingSeconds >= 12
                        ? t('Lite narrator is still drafting — hang on…')
                        : thinkingSeconds >= 5
                          ? t('Lite narrator is writing the next beat…')
                          : t('Lite narrator is shaping your beat…'))
                      : (thinkingSeconds >= 12
                        ? t('The narrator is still writing this moment…')
                        : thinkingSeconds >= 5
                          ? t('Doupě Draka is weighing your fate…')
                          : t('The narrator is shaping the moment…'))}
            </span>
          </div>
          {thinkingSeconds >= 12 && onCancelTurn && !liteNarratorWait && (
            <button type="button" className="thinking-cancel" onClick={onCancelTurn}>{t('Cancel this turn')}</button>
          )}
        </div>
      )}
    </div>
  );
}

export function PlayErrorPanel({
  error,
  onOpenSettings,
  onRetry,
}: {
  error: string | null;
  onOpenSettings?: () => void;
  onRetry?: () => void;
}) {
  const { t } = useI18n();
  const [hidden, setHidden] = useState(false);
  useEffect(() => { setHidden(false); }, [error]);
  if (!error || hidden || isFallenError(error)) return null;
  const dismiss = () => setHidden(true);
  const handleRetry = () => {
    if (onRetry) {
      onRetry();
      return;
    }
    dismiss();
  };
  return (
    <div className="error-panel" role="alert" title={error} data-error={error}>
      <p className="error-panel-title">{t('The thread of the weave has slipped.')}</p>
      <p className="error-panel-body">{t('The storyteller lost its connection. Check narrator tier and connection, then try again.')}</p>
      <div className="error-panel-actions">
        {onOpenSettings && (
          <button type="button" className="primary" onClick={onOpenSettings}>{t('Open settings')}</button>
        )}
        <button type="button" className="ghost" onClick={() => window.location.reload()}>
          {t('Reload app')}
        </button>
        <button type="button" className="ghost" onClick={handleRetry}>
          {onRetry ? t('Try again') : t('Dismiss')}
        </button>
      </div>
      <details className="error-panel-technical">
        <summary>{t('Technical detail')}</summary>
        <code>{error}</code>
      </details>
    </div>
  );
}

function chipGlyph(key: string, label: string): string {
  const hay = `${key} ${label}`.toLowerCase();
  if (hay.includes('travel') || hay.includes('map') || hay.includes('cest')) return '⌖';
  if (hay.includes('listen') || hay.includes('ear') || hay.includes('ucho') || hay.includes('naslouch')) return '◔';
  if (hay.includes('inspect') || hay.includes('look') || hay.includes('prohl') || hay.includes('survey')) return '⌕';
  if (hay.includes('talk') || hay.includes('ask') || hay.includes('mluv') || hay.includes('zeptej')) return '✎';
  if (hay.includes('force') || hay.includes('lift') || hay.includes('open') || hay.includes('vynut') || hay.includes('nadzved')) return '⇑';
  if (hay.includes('sneak') || hay.includes('stealth') || hay.includes('plíž')) return '☾';
  if (hay.includes('attack') || hay.includes('útok') || hay.includes('fight')) return '⚔';
  if (hay.includes('rest') || hay.includes('odpoč')) return '◎';
  if (hay.includes('potion') || hay.includes('lektvar')) return '⚗';
  return '✦';
}

function isTravelChip(chip: { key: string; action?: string; run?: string; label: string }): boolean {
  const hay = `${chip.key} ${chip.label} ${chip.action ?? ''} ${chip.run ?? ''}`.toLowerCase();
  return hay.includes('travel') || chip.run === 'map' || hay.startsWith('cest');
}

function ExploreDiceChipButton({
  chip,
  busy,
  highlighted,
  events,
  onAction,
  characterId,
  t,
}: {
  chip: { key: string; label: string; action?: string };
  busy: boolean;
  highlighted: boolean;
  events: JournalEvent[];
  onAction: (action: string) => void;
  characterId: string;
  t: (value: string) => string;
}) {
  const eventsAtClickRef = useRef(0);
  const spinStartedAtRef = useRef(0);
  const [pendingExplore, setPendingExplore] = useState(false);
  const [spinFace, setSpinFace] = useState(1);
  const [landedRoll, setLandedRoll] = useState<number | null>(null);
  const journalRoll = latestExplorationRollFromEvents(events);
  const rollFromThisAction = pendingExplore
    ? firstExplorationRollAfterIndex(events, eventsAtClickRef.current)
    : null;

  useEffect(() => {
    if (rollFromThisAction === null) return;
    const delay = exploreDiceLandDelayMs(spinStartedAtRef.current);
    const id = window.setTimeout(() => {
      setLandedRoll(rollFromThisAction);
      playExploreDiceLand();
    }, delay);
    return () => window.clearTimeout(id);
  }, [rollFromThisAction]);

  useEffect(() => {
    if (busy) return;
    setPendingExplore(wasPending => {
      if (wasPending) {
        const roll = firstExplorationRollAfterIndex(events, eventsAtClickRef.current);
        if (roll === null) setLandedRoll(null);
      }
      return false;
    });
  }, [busy, events]);

  const spinning = pendingExplore && landedRoll === null;
  useEffect(() => {
    if (!spinning) return;
    const id = window.setInterval(() => {
      setSpinFace(face => (face % 6) + 1);
    }, EXPLORE_DICE_SPIN_MS);
    return () => window.clearInterval(id);
  }, [spinning]);

  const handleClick = () => {
    if (busy || pendingExplore || !chip.action) return;
    dismissExploreDiceCoach(characterId);
    eventsAtClickRef.current = events.length;
    spinStartedAtRef.current = Date.now();
    setLandedRoll(null);
    setSpinFace((Math.floor(Math.random() * 6) + 1));
    setPendingExplore(true);
    playExploreDiceRoll();
    // Submit immediately: animation must never queue an action across a scene change.
    onAction(chip.action);
  };

  const settled = landedRoll !== null;
  const idleRoll = !pendingExplore && journalRoll !== null ? journalRoll : null;
  const faceValue = spinning
    ? spinFace
    : settled
      ? landedRoll
      : idleRoll;
  const faceDisplay = faceValue === null ? 'd6' : String(faceValue);
  const explorePhase = spinning ? 'spinning' : settled ? 'landed' : 'idle';
  const shortLabel = spinning
    ? t('Rolling explore…')
    : settled && landedRoll !== null
      ? t('Explore roll: {n}').replace('{n}', String(landedRoll))
      : t('Roll explore d6');

  return (
    <button
      type="button"
      data-testid="explore-dice-chip"
      data-explore-phase={explorePhase}
      data-interaction-id={chip.key}
      data-action={chip.action ?? ''}
      title={`${t(chip.label)} — ${t('Roll a six-sided die to explore')}${chip.action ? ` (${t(chip.action)})` : ''}`}
      className={`suggested-chip explore-dice-chip${highlighted ? ' suggested-chip-primary' : ''}${spinning ? ' explore-dice-chip--active' : ''}${settled ? ' explore-dice-chip--landed' : ''}`}
      disabled={busy || !chip.action}
      aria-label={`${shortLabel}${faceValue !== null ? ` — ${faceValue}` : ''}${idleRoll !== null && !pendingExplore ? ` — ${t('Last exploration roll')}: ${idleRoll}` : ''}`}
      onClick={handleClick}
    >
      <span className="explore-dice-face" aria-hidden="true" data-face={faceDisplay}>
        {faceDisplay}
      </span>
      <span className="explore-dice-label">{shortLabel}</span>
    </button>
  );
}

/** Pinned row only when the visual viewport can afford input + chips + nav (see play-layout E2E keyboard sim). */
const PIN_EXPLORE_DICE_MIN_HEIGHT = 400;

function usePinExploreDiceChipRow(): boolean {
  const [pinned, setPinned] = useState(
    () => typeof window !== 'undefined' && window.innerHeight >= PIN_EXPLORE_DICE_MIN_HEIGHT,
  );
  useEffect(() => {
    const sync = () => setPinned(window.innerHeight >= PIN_EXPLORE_DICE_MIN_HEIGHT);
    sync();
    window.addEventListener('resize', sync);
    return () => window.removeEventListener('resize', sync);
  }, []);
  return pinned;
}

export function ActionComposer(props: PlayScreenProps) {
  const {
    character, events, spells, locations, busy, error, onAction, onOpenMap, onOpenSheet,
  } = props;
  const { t, locale } = useI18n();
  const pinExploreDiceRow = usePinExploreDiceChipRow();
  const actionInputRef = useRef<HTMLInputElement>(null);
  const menuToggleRef = useRef<HTMLButtonElement>(null);
  const actionSheetRef = useRef<HTMLDivElement>(null);
  const [action, setAction] = useState('');
  const [selectedSpell, setSelectedSpell] = useState('');
  const [actionMenuOpen, setActionMenuOpen] = useState(false);
  const [spellSheetOpen, setSpellSheetOpen] = useState(false);
  const [helpOpen, setHelpOpen] = useState(false);
  const [pendingChipKey, setPendingChipKey] = useState('');
  const enemy = character.in_combat ? character.combatant : null;

  useEffect(() => {
    if (!busy) setPendingChipKey('');
  }, [busy]);
  const characterSpells = heroSpellRows(character, spells).map(row => row.spell);
  const modeledPickerSpells = characterSpells.filter(spell => spellEffectModeledForPlay(character, spell));
  const castablePickerSpells = modeledPickerSpells.filter(
    spell => !spellPickerBlockReasonKey(character, spell, busy),
  );
  const hasPotion = character.inventory.some(item => item.toLowerCase().includes('potion'));
  const chipsRaw = playActionChips(character, events, locations, t, characterSpells.length > 0, hasPotion, locale);
  // Presentation order only — availability already curated by playActionChips / ScenePackage scores.
  // Context verbs (inspect/listen/NPC/quest) before travel; survey last. Free-text always separate.
  const chipsSorted = [...chipsRaw].sort((left, right) => {
    const leftExplore = isExploreDiceChip(left) ? 1 : 0;
    const rightExplore = isExploreDiceChip(right) ? 1 : 0;
    if (leftExplore !== rightExplore) return leftExplore - rightExplore;
    const leftTravel = isTravelChip(left) ? 1 : 0;
    const rightTravel = isTravelChip(right) ? 1 : 0;
    if (leftTravel !== rightTravel) return leftTravel - rightTravel;
    // Bare map "Travel" opener after concrete scene/quest chips.
    const leftMap = left.run === 'map' || left.key === 'travel' ? 1 : 0;
    const rightMap = right.run === 'map' || right.key === 'travel' ? 1 : 0;
    if (leftMap !== rightMap) return leftMap - rightMap;
    return 0;
  });
  // Scene/quest verbs in the scroller; d6 explore pins below when the viewport is tall enough.
  const exploreChip = pinExploreDiceRow ? chipsSorted.find(isExploreDiceChip) ?? null : null;
  const sceneChips = pinExploreDiceRow
    ? chipsSorted.filter(chip => !isExploreDiceChip(chip))
    : chipsSorted;
  const primaryChip = primaryPlayChipKey(
    character,
    events,
    locations,
    t,
    characterSpells.length > 0,
    hasPotion,
  );

  const actionSpellName = action.match(/^(?:cast|kouzli(?:t)?)\s+(.+?)(?:\s+at\s+.+)?$/i)?.[1]?.trim().replace(/\s+/g, ' ').toLowerCase();
  const actionSpell = characterSpells.find(spell => spell.name.toLowerCase() === actionSpellName);
  const spellWarning = actionSpell && !spellEffectModeledForPlay(character, actionSpell)
    ? t('This spell has no modeled effect yet. It will not be sent and no spell slot will be spent.')
    : null;
  const spellNotice = actionSpell?.name === 'Healing Word'
    ? t('Healing Word uses your bonus action in combat.')
    : null;

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    const text = action.trim();
    if (text && !busy && !spellWarning) {
      onAction(text);
      setAction('');
      setSelectedSpell('');
    }
  };

  const openSpellPicker = () => {
    if (castablePickerSpells.length > 0) setSpellSheetOpen(true);
  };

  const closeActionMenu = useCallback(() => setActionMenuOpen(false), []);
  const closeHelp = useCallback(() => setHelpOpen(false), []);
  const closeSpellSheet = useCallback(() => setSpellSheetOpen(false), []);

  useOverlayDismiss(actionMenuOpen, closeActionMenu, menuToggleRef);
  useOverlayDismiss(helpOpen, closeHelp, menuToggleRef);
  useOverlayDismiss(spellSheetOpen, closeSpellSheet, menuToggleRef);

  useEffect(() => {
    if (spellSheetOpen && castablePickerSpells.length === 0) closeSpellSheet();
  }, [spellSheetOpen, castablePickerSpells.length, closeSpellSheet]);

  useEffect(() => {
    if (!actionMenuOpen) return;
    const first = actionSheetRef.current?.querySelector<HTMLButtonElement>('button');
    first?.focus();
  }, [actionMenuOpen]);

  const handleChip = (chip: PlayActionChip) => {
    if (chip.run === 'map') {
      onOpenMap?.();
      return;
    }
    if (chip.run === 'focus') {
      actionInputRef.current?.focus();
      return;
    }
    if (chip.action) {
      setPendingChipKey(chip.key);
      onAction(chip.action);
    }
  };

  const runMenuAction = (runner: () => void) => {
    closeActionMenu();
    runner();
  };

  const rejection = error
    ? actionRejectionCoach(
      error,
      character,
      events,
      locations,
      t,
      characterSpells.length > 0,
      hasPotion,
    )
    : null;

  useEffect(() => {
    if (latestExplorationRollFromEvents(events) !== null) {
      dismissExploreDiceCoach(character.id);
    }
  }, [events, character.id]);

  return (
    <div className="action-composer-wrap action-composer-text-first action-composer-immersive">
      {rejection && (
        <div className="action-rejection-coach" role="status">
          <p>{t(rejection.reasonKey)}</p>
          {rejection.alternative?.action && (
            <button
              type="button"
              className="text-button"
              disabled={busy}
              onClick={() => onAction(rejection.alternative!.action!)}
            >
              {t('Try instead')}: {t(rejection.alternative.label)}
            </button>
          )}
        </div>
      )}
      <form className="composer-input-shell composer-input-immersive" onSubmit={handleSubmit}>
        <div className="composer-field composer-field-immersive">
          <button
            type="button"
            ref={menuToggleRef}
            className="composer-menu-toggle"
            disabled={busy}
            aria-label={t('Play actions')}
            aria-expanded={actionMenuOpen}
            aria-haspopup="dialog"
            onClick={() => setActionMenuOpen(open => !open)}
          >
            <svg className="composer-menu-glyph" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
              <path
                d="M6 19c4-1 6-5 7-9l2-1 1 2c-1 4-4 8-9 10l-1-2Zm8.5-12.5 1.2-2.4 2.3.2-1.5 2.1 1.6 2.1-2.4-.4-1.6 1.8.4-3.4Z"
                fill="currentColor"
              />
            </svg>
          </button>
          <input
            ref={actionInputRef}
            value={action}
            onChange={event => {
              setAction(event.target.value);
              if (selectedSpell && !event.target.value.toLowerCase().includes(selectedSpell.toLowerCase())) {
                setSelectedSpell('');
              }
            }}
            placeholder={busy ? t('The narrator is writing…') : t('What will you do?')}
            disabled={busy}
            aria-label={t('Your action')}
            id="adventure-action-input"
          />
          <button
            type="submit"
            className="composer-send composer-send-immersive"
            disabled={busy || !action.trim() || Boolean(spellWarning)}
            aria-label={t('Send action')}
            aria-busy={busy}
          >
            {busy ? <span className="composer-send-spinner" aria-hidden="true" /> : <span aria-hidden="true">→</span>}
          </button>
        </div>
      </form>
      {sceneChips.length > 0 && (
        <div className="suggested-actions-scroll">
          <div className="suggested-actions suggested-actions-row" aria-label={t('Suggested actions')}>
            {sceneChips.map((chip, index) => {
              const chipPending = busy && pendingChipKey === chip.key;
              return (
              <button
                type="button"
                key={chip.key}
                data-interaction-id={chip.key}
                data-action={chip.action ?? ''}
                title={chip.action ? t(chip.action) : undefined}
                className={[
                  'suggested-chip',
                  index >= 3 || isTravelChip(chip) || isExploreDiceChip(chip) ? 'suggested-chip-secondary' : '',
                  chip.key === primaryChip ? 'suggested-chip-primary' : '',
                  chipPending ? 'suggested-chip-pending' : '',
                ].filter(Boolean).join(' ')}
                disabled={busy}
                aria-busy={chipPending || undefined}
                onClick={() => handleChip(chip)}
              >
                <span className="suggested-chip-glyph" aria-hidden="true">
                  {chipGlyph(chip.key, chip.label)}
                </span>
                <span className="suggested-chip-label">{t(chip.label)}</span>
              </button>
            );
            })}
          </div>
        </div>
      )}
      {exploreChip && pinExploreDiceRow && !character.in_combat && (
        <div className="explore-dice-chip-row">
          <ExploreDiceChipButton
            chip={exploreChip}
            busy={busy}
            highlighted={exploreChip.key === primaryChip}
            events={events}
            onAction={onAction}
            characterId={character.id}
            t={t}
          />
        </div>
      )}
      {actionMenuOpen && (
        <>
          <button type="button" className="composer-sheet-backdrop" aria-label={t('Close')} onClick={closeActionMenu} />
          <div
            ref={actionSheetRef}
            className="composer-action-sheet"
            role="dialog"
            aria-modal="true"
            aria-label={t('Play actions')}
          >
            <p className="composer-action-sheet-title">{t('Play actions')}</p>
            <ul className="composer-action-sheet-list">
              {character.in_combat ? (
                <li>
                  <button type="button" disabled={busy} onClick={() => runMenuAction(() => onAction(`attack ${enemy?.name ?? 'the enemy'}`))}>
                    ⚔ {t('Attack')}
                  </button>
                </li>
              ) : (
                <li>
                  <button type="button" disabled={busy} onClick={() => runMenuAction(() => onOpenMap?.())}>
                    ⌖ {t('Travel')}
                  </button>
                </li>
              )}
              <li>
                <button type="button" disabled={busy} onClick={() => runMenuAction(onOpenSheet)}>🎒 {t('Inventory')}</button>
              </li>
              {modeledPickerSpells.length > 0 && (
                <li>
                  <button
                    type="button"
                    disabled={busy || castablePickerSpells.length === 0}
                    onClick={() => runMenuAction(openSpellPicker)}
                  >
                    ✦ {t('Cast spell')}
                  </button>
                </li>
              )}
              {character.in_combat && hasPotion && (
                <li>
                  <button type="button" disabled={busy} onClick={() => runMenuAction(() => onAction('use potion'))}>⚗ {t('Use potion')}</button>
                </li>
              )}
              {!character.in_combat && character.hp < character.max_hp && (
                <li>
                  <button type="button" disabled={busy} onClick={() => runMenuAction(() => onAction('rest'))}>◎ {t('Rest')}</button>
                </li>
              )}
              <li>
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => {
                    closeActionMenu();
                    setHelpOpen(true);
                  }}
                >
                  ? {t('How to play')}
                </button>
              </li>
            </ul>
          </div>
        </>
      )}
      {spellSheetOpen && modeledPickerSpells.length > 0 && (
        <>
          <button type="button" className="composer-sheet-backdrop" aria-label={t('Close')} onClick={closeSpellSheet} />
          <div className="composer-spell-sheet" role="dialog" aria-modal="true" aria-label={t('Pick a spell')}>
            <div className="composer-spell-sheet-head">
              <p className="composer-action-sheet-title">{t('Pick a spell')}</p>
              <button type="button" className="composer-help-close" aria-label={t('Close')} onClick={closeSpellSheet}>
                ×
              </button>
            </div>
            <ul className="composer-spell-sheet-list">
              {modeledPickerSpells.map(spell => {
                const blocked = spellPickerBlockReasonKey(character, spell, busy);
                return (
                <li key={spell.name}>
                  <button
                    type="button"
                    disabled={Boolean(blocked)}
                    className={selectedSpell === spell.name ? 'selected' : undefined}
                    onClick={() => {
                      setSelectedSpell(spell.name);
                      setAction(buildCastAction(character, spell.name));
                      closeSpellSheet();
                      actionInputRef.current?.focus();
                    }}
                  >
                    <strong>{displaySpellName(spell.name, locale, t)}</strong>
                    <small>{spell.level === 0 ? t('Cantrip') : t(`Level ${spell.level}`)}</small>
                    {blocked ? <small>{t(CAST_BLOCK_MESSAGES[blocked])}</small> : null}
                  </button>
                </li>
                );
              })}
            </ul>
          </div>
        </>
      )}
      {spellWarning && <p className="spell-warning" role="status">{spellWarning}</p>}
      {!spellWarning && spellNotice && <p className="spell-warning" role="status">{spellNotice}</p>}
      {helpOpen && (
        <>
          <button type="button" className="composer-sheet-backdrop" aria-label={t('Close help')} onClick={closeHelp} />
          <div className="composer-help-popover" role="dialog" aria-modal="true" aria-label={t('How to play')}>
            <div className="composer-help-head">
              <p className="composer-action-sheet-title">{t('How to play')}</p>
              <button type="button" className="composer-help-close" aria-label={t('Close help')} onClick={closeHelp}>
                ×
              </button>
            </div>
            <p>{t('Tap a suggested action, or describe what you try in your own words — Czech or English. The game rules resolve the outcome; unclear intent asks a short clarifying question.')}</p>
            <p>{t('The d6 chip surveys the area — each roll can show tracks, loot, or a fight. Scene chips handle travel, NPCs, and quests.')}</p>
            <p>{t('Rejected or clarifying turns do not spend narrator credits, items, or luck. Action words still help ability checks: force (strength), stealth (dexterity), endure (constitution), inspect (intelligence), notice (wisdom), persuade (charisma).')}</p>
            <p>{t('In combat, tap Attack or a spell, then End turn when your main action is spent. Lite narration is always free; narrator credits apply only when you use extended AI narration.')}</p>
          </div>
        </>
      )}
    </div>
  );
}
