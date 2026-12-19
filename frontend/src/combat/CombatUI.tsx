import { useEffect, useMemo, useRef, useState } from 'react';
import type { TurnPhase } from '../pendingTurn';
import type { Character, Economy, JournalEvent, Spell } from '../types';
import { isLiteOnlyNarration } from '../economy/narratorAvailability';
import { useI18n } from '../i18n';
import { SpellSlots } from '../components/characterVitals';
import { splitJournalResult, splitNarrationAndFacts } from '../components/journalBlocks';
import {
  buildCombatActionDeck,
  buildReactionCombatActions,
  isPlayerCombatTurn,
  isReactionWindow,
  lastCombatBeat,
  playerParalyzed,
} from './combatActions';
import { displayCreature, displayInventoryLabel, presentEngineEventLine } from '../i18n/gameDisplay';
import { buildTacticalCombatHint } from './combatTacticalHint';
import {
  combatAtmosphereLine,
  combatIntroProse,
  latestCombatWasTriggeredBySurveyRoll,
  isFirstCombatEncounter,
  isPreStrikeCombatBeat,
} from './combatDisplay';
import { CombatIcon, EnemyPortraitPlate } from './combatIcons';
import { isBellWardenCombatant } from './bellWardenCombatant';
import {
  chipsFromResolution,
  suggestNextCombatAction,
} from './combatResolution';
import { economyDenialReason, readCombatEconomy, spellEconomySlot } from './combatEconomy';
import { CombatBattlefieldTrack } from './CombatBattlefieldTrack';
import { playCombatAttackSwing } from '../audio/gameAudio';
import { formatWeaponRangeFromFt, formatWizardSpeedFt } from '../character/wizardDisplay';
import { formatWeaponRangeDenialDetail } from './combatWeaponRange';
import { rangeDisadvantageLabel, readCombatTactics } from './combatRange';
import type { CombatActionItem } from './combatActions';
import { sneakAttackCombatStatus } from './combatSneakAttack';
import { combatTurnStatusLine } from './combatTurnStatus';

function economyChipLabel(
  available: boolean,
  label: string,
  t: (key: string) => string,
): string {
  return available ? label : `${label} — ${t('spent')}`;
}

function legacyCombatFactTone(label: string): 'hit' | 'miss' | 'neutral' {
  if (/\b(miss|failure|failed|neúspěch|minut[íi])\b/i.test(label)) return 'miss';
  if (/\b(hit|success|defeated|zásah|úspěch|poražen|padl)\b/i.test(label)) return 'hit';
  return 'neutral';
}

export function CombatTacticalHintStrip({
  character,
  spells,
}: {
  character: Character;
  spells: Spell[];
}) {
  const { t, locale } = useI18n();
  const hint = useMemo(
    () => buildTacticalCombatHint(character, locale, t, spells),
    [character, locale, t, spells],
  );
  if (!hint) return null;
  return (
    <div className="combat-tactical-hint-wrap combat-tactical-hint-deck">
      <p className="combat-tactical-hint" role="status">
        {hint.summary}
      </p>
      {hint.detail && hint.detail !== hint.summary ? (
        <details className="combat-tactical-detail">
          <summary>{t('Why?')}</summary>
          <p>{hint.detail}</p>
        </details>
      ) : null}
    </div>
  );
}

export function CombatTacticsStrip({ character }: { character: Character }) {
  const { t, locale } = useI18n();
  const tactics = readCombatTactics(character);
  if (!character.in_combat || !tactics) return null;
  const wr = tactics.weapon_range;
  const dis = rangeDisadvantageLabel(wr?.disadvantage_reason, t);
  const fmtDist = (ft: number) => (locale === 'cs' ? formatWizardSpeedFt(ft, locale) : `${ft} ${t('ft.')}`);
  const showMovementLeft =
    tactics.movement_remaining_ft != null
    && isPlayerCombatTurn(character)
    && !playerParalyzed(character)
    && !isReactionWindow(character);
  return (
    <div className="combat-tactics-strip" role="status" aria-label={t('Movement and defense')}>
      {showMovementLeft && (
        <p className="combat-tactics-line">
          {t('Movement left')}: <strong>{fmtDist(tactics.movement_remaining_ft!)}</strong>
        </p>
      )}
      {wr && (
        <p className="combat-tactics-line">
          {t('Weapon')}: <strong>{wr.weapon_key ? (locale === 'cs' ? displayInventoryLabel(wr.weapon_key, locale) : wr.weapon_key) : '—'}</strong>
          {' · '}
          {t('Range')}: <strong>{formatWeaponRangeFromFt(wr.normal_ft ?? 5, wr.long_ft, locale)}</strong>
          {dis && <span className="combat-tactics-warn"> — {dis}</span>}
        </p>
      )}
    </div>
  );
}

export function CombatActionEconomyStrip({ character }: { character: Character }) {
  const { t } = useI18n();
  const economy = readCombatEconomy(character);
  if (!economy.inPlayerTurn && character.combat_turn === 'enemy' && !character.combat_reaction_pending?.kind) {
    return null;
  }
  return (
    <ul
      className="combat-economy-strip combat-economy-status"
      role="list"
      aria-label={t('Action economy')}
      data-testid="combat-action-economy"
    >
      <li className={economy.actionAvailable ? 'available' : 'spent'}>
        <span>{economyChipLabel(economy.actionAvailable, t('Main action'), t)}</span>
      </li>
      <li className={economy.bonusAvailable ? 'available' : 'spent'}>
        <span>{economyChipLabel(economy.bonusAvailable, t('Bonus action'), t)}</span>
      </li>
      <li className={economy.reactionAvailable ? 'available' : 'spent'}>
        <span>{economyChipLabel(economy.reactionAvailable, t('Reaction'), t)}</span>
      </li>
    </ul>
  );
}

export function CombatArena({
  character,
  narrationEconomy,
  busy,
  spells,
  turnPhase = 'idle',
}: {
  character: Character;
  narrationEconomy?: Economy | null;
  busy: boolean;
  spells: Spell[];
  turnPhase?: TurnPhase;
}) {
  const { t, locale } = useI18n();
  const enemy = character.combatant;
  const bellWarden = isBellWardenCombatant(enemy);
  const wardenPhase = enemy?.boss_phase ?? 1;
  const playerTurn = isPlayerCombatTurn(character);
  const liteNarratorOnly = isLiteOnlyNarration(narrationEconomy);
  const turnLine = combatTurnStatusLine(character, t, { busy, turnPhase, liteNarratorOnly });
  const [turnEdge, setTurnEdge] = useState(false);
  useEffect(() => {
    setTurnEdge(true);
    const timer = globalThis.setTimeout(() => setTurnEdge(false), 520);
    return () => globalThis.clearTimeout(timer);
  }, [character.combat_turn, character.combat_reaction_pending?.kind]);
  const atmosphere = combatAtmosphereLine(character, locale);
  const enemyHpPct = enemy && enemy.max_hp > 0
    ? Math.max(0, Math.min(100, (enemy.hp / enemy.max_hp) * 100))
    : 0;
  const sneakStatus = sneakAttackCombatStatus(character, t);

  return (
    <header className="combat-arena combat-fantasy-arena" role="banner" data-busy={busy || undefined}>
      <p className="combat-arena-eyebrow">{t('COMBAT')}</p>
      <div className="combat-arena-focus">
        <p
          className={[
            'combat-turn-pill',
            playerTurn ? 'player' : 'enemy',
            busy ? 'resolving' : '',
            turnEdge ? 'turn-edge' : '',
          ].filter(Boolean).join(' ')}
          role="status"
          aria-live="polite"
          data-testid="combat-turn-status"
        >
          {turnLine}
        </p>
        {character.in_combat && (
          <CombatBattlefieldTrack character={character} />
        )}
        <div
          className="combat-enemy-card combat-enemy-portrait-card combat-target-selected"
          aria-labelledby="combat-enemy-name"
          data-testid="combat-target-card"
        >
          <p className="combat-target-eyebrow">{t('Target')}</p>
          {enemy ? (
            <EnemyPortraitPlate foeType={enemy.name} templateKey={enemy.template_key} />
          ) : (
            <div className="combat-enemy-portrait-plate combat-enemy-portrait-humanoid" data-testid="combat-enemy-portrait" aria-hidden="true">
              <span className="combat-enemy-portrait-glow" />
              <span className="combat-enemy-glyph combat-enemy-glyph-fallback">
                <CombatIcon name="attack" />
              </span>
            </div>
          )}
          <div className="combat-enemy-copy">
            <h1 id="combat-enemy-name" data-testid="combat-enemy-name">
              {enemy ? displayCreature(enemy.name, locale) : t('Unknown foe')}
            </h1>
            {enemy && (
              <p className="combat-enemy-stats">
                <span data-testid="combat-enemy-hp">{t('HP')} {enemy.hp}/{enemy.max_hp}</span>
                <span>{t('AC')} {enemy.armor_class}</span>
                {bellWarden && wardenPhase >= 2 && (
                  <span className="combat-boss-phase">{t('The Bell Chorus')}</span>
                )}
                {bellWarden && wardenPhase < 2 && (
                  <span className="combat-boss-phase">{t('The Silent Guardian')}</span>
                )}
              </p>
            )}
            {enemy && (
              <div className="combat-enemy-hp-track" aria-hidden="true">
                <span style={{ width: `${enemyHpPct}%` }} className={enemyHpPct <= 25 ? 'critical' : ''} />
              </div>
            )}
          </div>
        </div>
        {sneakStatus ? (
          <p
            className={`combat-sneak-attack-banner${sneakStatus.ready ? ' ready' : ''}`}
            role="status"
            data-testid="combat-sneak-attack-status"
            title={sneakStatus.detail}
          >
            {sneakStatus.label}
          </p>
        ) : null}
      </div>
      <p className="combat-atmosphere combat-atmosphere-compact">{atmosphere}</p>
    </header>
  );
}

export function CombatHeroStrip({ character }: { character: Character }) {
  const { t, locale } = useI18n();
  const prevHpRef = useRef(character.hp);
  const [hpPulse, setHpPulse] = useState<'damage' | 'heal' | null>(null);
  useEffect(() => {
    const prev = prevHpRef.current;
    if (character.hp < prev) setHpPulse('damage');
    else if (character.hp > prev) setHpPulse('heal');
    prevHpRef.current = character.hp;
    if (character.hp === prev) return;
    const timer = globalThis.setTimeout(() => setHpPulse(null), 720);
    return () => globalThis.clearTimeout(timer);
  }, [character.hp]);
  const hpRatio = character.max_hp > 0
    ? Math.max(0, Math.min(100, (character.hp / character.max_hp) * 100))
    : 0;
  const monogram = (character.name || '?').trim().charAt(0).toLocaleUpperCase(locale);
  const classKey = character.character_class || '';
  const classLabel = t(classKey) !== classKey
    ? t(classKey)
    : t(classKey.charAt(0).toUpperCase() + classKey.slice(1));

  return (
    <div className="combat-hero-strip combat-fantasy-hero" role="group" aria-label={t('Your hero')}>
      <div className="combat-hero-identity">
        <span className="combat-hero-portrait" aria-hidden="true">{monogram}</span>
        <div className="combat-hero-name-row">
          <strong
            className="combat-hero-name"
            data-testid="combat-hero-name"
            title={character.name}
          >
            {character.name}
          </strong>
          <span className="combat-hero-meta">
            {classLabel} · {t('Level')} {character.level}
          </span>
        </div>
      </div>
      <div className="combat-hero-primary-stats">
        <span
          className={[
            'combat-stat',
            'combat-stat-hp',
            hpPulse ? `combat-stat-hp-${hpPulse}` : '',
          ].filter(Boolean).join(' ')}
        >
          <small>{t('HP')}</small>
          <strong className="tabular-nums" data-testid="combat-hero-hp">
            {character.hp}/{character.max_hp}
          </strong>
          <span className="combat-hero-hp-track" aria-hidden="true">
            <span style={{ width: `${hpRatio}%` }} className={hpRatio <= 25 ? 'critical' : ''} />
          </span>
        </span>
        <span className="combat-stat combat-stat-ac">
          <small>{t('Defense (AC)')}</small>
          <strong><span aria-hidden="true">🛡</span> {character.armor_class}</strong>
        </span>
      </div>
      {(character.known_spells?.length ?? 0) > 0
        || character.invisible
        || (character.conditions?.length ?? 0) > 0 ? (
        <div className="combat-hero-resources">
          {(character.known_spells?.length ?? 0) > 0 && (
            <span className="combat-stat combat-stat-slots">
              <small>{t('Spell slots')}</small>
              <SpellSlots character={character} t={t} />
            </span>
          )}
          {character.invisible && (
            <span className="combat-condition-chip">{t('Invisible')}</span>
          )}
          {(character.conditions ?? []).map(cond => (
            <span key={String(cond.condition_id)} className="combat-condition-chip">
              {t(String(cond.condition_id))}
            </span>
          ))}
        </div>
      ) : null}
    </div>
  );
}

export function CombatMoment({
  character,
  events,
  busy,
  turnPhase,
  spells = [],
}: {
  character: Character;
  events: JournalEvent[];
  busy: boolean;
  turnPhase?: TurnPhase;
  spells?: Spell[];
}) {
  const { t, locale } = useI18n();
  const beat = useMemo(() => lastCombatBeat(events), [events]);
  const preStrike = useMemo(() => isPreStrikeCombatBeat(events), [events]);
  const firstEncounter = useMemo(() => isFirstCombatEncounter(events), [events]);
  const encounterFromSurvey = useMemo(() => latestCombatWasTriggeredBySurveyRoll(events), [events]);
  const { narration, facts } = beat ? splitNarrationAndFacts(beat.result) : { narration: '', facts: '' };
  const showIntro = preStrike && !busy;
  const chips = useMemo(
    () => chipsFromResolution(beat?.resolution, locale),
    [beat?.resolution, locale],
  );
  const nextHint = useMemo(
    () => suggestNextCombatAction(character, locale, t, spells),
    [character, locale, t, spells],
  );
  const hasStructured = chips.length > 0;
  const legacyFacts = useMemo(
    () => splitJournalResult(facts, locale)
      .filter(block => block.kind === 'mechanic' || block.kind === 'state')
      .slice(0, 4)
      .map((block, index) => ({
        id: `legacy-${index}`,
        label: block.text,
        tone: legacyCombatFactTone(block.text),
      })),
    [facts, locale],
  );
  const descentCraft = useMemo(() => {
    const line = (beat?.result ?? '')
      .split('\n')
      .map(row => row.trim())
      .find(row => /catches the bell-light\.$|on this survey,/i.test(row));
    return line ? presentEngineEventLine(line, locale) : '';
  }, [beat?.result, locale]);
  const foe = character.combatant;

  return (
    <section
      className="combat-result-card combat-moment"
      role="region"
      aria-live="polite"
      aria-label={t('Latest combat beat')}
    >
      {showIntro && (
        <article className="combat-result-layer combat-result-story">
          <h2 className="combat-result-heading">{t('Story')}</h2>
          <p className="combat-story-prose combat-intro-prose">{combatIntroProse(character, locale)}</p>
          {firstEncounter && (
            <p
              className="combat-first-fight-guide"
              role="note"
              aria-label={t('First fight guide')}
              data-testid="combat-first-fight-guide"
            >
              {encounterFromSurvey && (
                <>
                  {t('The d6 landed on 1 during your survey, bringing a foe into this scene.')}{' '}
                </>
              )}
              {t('Choose an action below, like calling your move at the table. The game resolves the roll and outcome; then the foe takes a turn. When the fight ends, your adventure continues in this same scene.')}
            </p>
          )}
          {!firstEncounter && encounterFromSurvey && (
            <p
              className="combat-survey-trigger"
              role="note"
              data-testid="combat-survey-trigger"
            >
              {t('The d6 landed on 1 during your survey, bringing a foe into this scene.')}
            </p>
          )}
          {descentCraft && <p className="combat-story-prose">{descentCraft}</p>}
        </article>
      )}
      {beat && !showIntro && (
        <>
          <article
            className="combat-result-layer combat-result-facts combat-result-facts-primary"
            data-testid="combat-latest-outcome"
          >
            <h2 className="combat-result-heading">{t('Turn outcome')}</h2>
            {foe && (
              <p className="combat-outcome-vitals" data-testid="combat-outcome-enemy-hp">
                <strong>{displayCreature(foe.name, locale)}</strong>
                {' · '}
                {t('HP')}: {foe.hp}/{foe.max_hp}
              </p>
            )}
            {hasStructured ? (
              <ul className="combat-result-chips" role="list">
                {chips.map(chip => (
                  <li key={chip.id} className={`combat-result-chip tone-${chip.tone}`}>{chip.label}</li>
                ))}
              </ul>
            ) : legacyFacts.length > 0 ? (
              <ul className="combat-result-chips" role="list">
                {legacyFacts.map(fact => (
                  <li key={fact.id} className={`combat-result-chip tone-${fact.tone}`}>{fact.label}</li>
                ))}
              </ul>
            ) : (
              <p className="combat-result-fallback">{t('Structured turn facts are unavailable for this entry.')}</p>
            )}
          </article>
          <article className="combat-result-layer combat-result-story">
            <h2 className="combat-result-heading">{t('Story')}</h2>
            {!busy && narration && <p className="combat-story-prose">{narration}</p>}
            {!busy && !narration && facts && (
              <p className="combat-story-prose combat-story-muted">{facts.split('\n')[0]}</p>
            )}
          </article>
          {nextHint && !busy && (
            <article className="combat-result-layer combat-result-next">
              <h2 className="combat-result-heading">{t('What next')}</h2>
              <p className="combat-story-prose">{nextHint}</p>
            </article>
          )}
        </>
      )}
      {busy && (
        <p className="combat-resolving" role="status">
          {turnPhase === 'sending'
            ? t('Sending your action…')
            : turnPhase === 'resolved'
              ? t('The dice have spoken. The narrator continues…')
              : t('The narrator is shaping the moment…')}
        </p>
      )}
    </section>
  );
}

function CombatActionButton({
  item,
  busy,
  pendingId,
  primary,
  expanded,
  embedDenial,
  externalDenialId,
  onPress,
}: {
  item: CombatActionItem;
  busy: boolean;
  pendingId: string;
  primary?: boolean;
  expanded?: boolean;
  /** When false, denial copy is shown in the deck strip below the main row (equal tile heights). */
  embedDenial?: boolean;
  externalDenialId?: string;
  onPress: () => void;
}) {
  const cardClass = [
    'combat-action-card',
    primary ? 'combat-action-primary' : '',
    pendingId === item.id && busy ? 'combat-action-pending' : '',
    expanded ? 'combat-action-expanded' : '',
    item.disabled ? 'combat-action-disabled' : '',
  ].filter(Boolean).join(' ');

  const labelId = `combat-action-label-${item.id}`;
  const reasonId = `combat-action-reason-${item.id}`;

  return (
    <button
      type="button"
      className={cardClass}
      disabled={busy || item.disabled || (item.kind !== 'panel' && !item.action)}
      title={item.disabled && item.disabledReason ? item.description : (item.description ?? item.disabledReason)}
      aria-labelledby={labelId}
      aria-describedby={
        item.disabled && item.disabledReason
          ? (embedDenial === false && externalDenialId ? externalDenialId : reasonId)
          : undefined
      }
      aria-busy={pendingId === item.id && busy ? true : undefined}
      aria-expanded={item.kind === 'panel' ? Boolean(expanded) : undefined}
      data-combat-action-id={item.id}
      onClick={onPress}
    >
      <span className="combat-action-icon" aria-hidden="true">
        <CombatIcon name={item.icon} />
      </span>
      <span id={labelId} className="combat-action-label">{item.label}</span>
      {embedDenial !== false && item.disabled && item.disabledReason && (
        <span id={reasonId} className="combat-action-reason">{item.disabledReason}</span>
      )}
    </button>
  );
}

export function CombatActionDeck({
  character,
  narrationEconomy,
  spells,
  busy,
  turnPhase = 'idle',
  onAction,
}: {
  character: Character;
  narrationEconomy?: Economy | null;
  spells: Spell[];
  busy: boolean;
  turnPhase?: TurnPhase;
  onAction: (action: string) => void;
}) {
  const { t, locale } = useI18n();
  const liteNarratorOnly = isLiteOnlyNarration(narrationEconomy);
  const [pendingId, setPendingId] = useState('');
  const submitLockRef = useRef(false);
  const [openPanel, setOpenPanel] = useState<'abilities' | 'items' | null>(null);
  const defaultTarget = character.combatant?.name ?? '';
  const [targetName, setTargetName] = useState(defaultTarget);
  useEffect(() => {
    if (character.combatant?.name) setTargetName(character.combatant.name);
  }, [character.combatant?.name]);
  const reactionActions = buildReactionCombatActions(character, t);
  const deck = buildCombatActionDeck(character, spells, t, locale, targetName);
  const economy = readCombatEconomy(character);

  useEffect(() => {
    if (!busy) {
      setPendingId('');
      submitLockRef.current = false;
    }
  }, [busy]);

  useEffect(() => {
    if (!isPlayerCombatTurn(character)) setOpenPanel(null);
  }, [character.combat_turn]);

  const panelHasUsableActions = (target: 'abilities' | 'items') => {
    const actions = target === 'abilities' ? deck.abilityActions : deck.itemActions;
    return actions.some(item => !item.disabled && item.action);
  };

  useEffect(() => {
    if (!openPanel) return;
    if (!panelHasUsableActions(openPanel)) setOpenPanel(null);
  }, [
    openPanel,
    economy.actionAvailable,
    economy.bonusAvailable,
    character.combat_flags,
    character.in_combat,
    spells,
    targetName,
    locale,
  ]);

  const fire = (action: string, actionId: string) => {
    if (busy || submitLockRef.current || !action.trim()) return;
    submitLockRef.current = true;
    setPendingId(actionId);
    setOpenPanel(null);
    if (actionId === 'attack') playCombatAttackSwing();
    onAction(action);
  };

  const panelActions = openPanel === 'abilities'
    ? deck.abilityActions
    : openPanel === 'items'
      ? deck.itemActions
      : [];

  const positioning = readCombatTactics(character);
  const mainDenialLine = useMemo(() => {
    const unique = new Set<string>();
    for (const item of deck.main) {
      if (item.disabled && item.disabledReason) unique.add(item.disabledReason);
    }
    if (!unique.size) return '';
    return [...unique].join(' · ');
  }, [deck.main]);

  const mainDenialDetail = useMemo(() => {
    const wr = positioning?.weapon_range;
    if (!wr || wr.can_attack !== false) return '';
    return formatWeaponRangeDenialDetail(wr, locale, positioning?.distance_ft);
  }, [positioning, locale]);

  const mainDenialId = 'combat-deck-denial-line';

  const tacticalHint = useMemo(
    () => buildTacticalCombatHint(character, locale, t, spells),
    [character, locale, t, spells],
  );
  const activeTarget = character.in_combat ? character.combatant : undefined;
  const activeTargetDistance = positioning?.distance_ft;
  const activeTargetDistanceLabel = activeTargetDistance == null
    ? null
    : formatWizardSpeedFt(activeTargetDistance, locale);
  const suppressRangeDenial =
    Boolean(tacticalHint)
    && positioning?.weapon_range?.can_attack === false
    && isPlayerCombatTurn(character);

  const renderDeck = reactionActions.length > 0;
  const enemyActing = character.in_combat && !renderDeck && !isPlayerCombatTurn(character);

  if (deck.paralyzedTurn) {
    const cont = deck.paralyzedTurn.continue;
    return (
      <div
        className="combat-action-deck combat-action-deck-paralyzed"
        role="group"
        aria-label={t('Combat actions')}
      >
        {character.in_combat && activeTarget && (
          <div className="combat-decision-context" data-testid="combat-decision-context">
            <p
              className="combat-action-target-context"
              role="status"
              aria-label={t('Target')}
              data-testid="combat-action-target-context"
            >
              <strong className="combat-action-target-name">
                {t('Target')}: {displayCreature(activeTarget.name, locale)}
              </strong>
              {activeTargetDistanceLabel && (
                <span>{t('Distance')}: {activeTargetDistanceLabel}</span>
              )}
            </p>
          </div>
        )}
        <p className="combat-paralyzed-message" role="status">
          {deck.paralyzedTurn.message}
        </p>
        <button
          type="button"
          className={[
            'combat-end-turn',
            'combat-paralyzed-continue',
            'primary',
            pendingId === cont.id && busy ? 'combat-end-turn-pending' : '',
          ].filter(Boolean).join(' ')}
          disabled={busy}
          data-combat-action-id={cont.id}
          aria-busy={pendingId === cont.id && busy ? true : undefined}
          onClick={() => cont.action && fire(cont.action, cont.id)}
        >
          {cont.label}
        </button>
      </div>
    );
  }

  if (enemyActing) {
    const turnLine = combatTurnStatusLine(character, t, { busy, turnPhase, liteNarratorOnly });
    return (
      <div
        className="combat-action-deck combat-action-deck-enemy-wait"
        role="group"
        aria-label={t('Combat actions')}
        data-busy={busy || undefined}
        data-testid="combat-action-deck"
      >
        {activeTarget && (
          <div className="combat-decision-context" data-testid="combat-decision-context">
            <p
              className="combat-action-target-context"
              role="status"
              aria-label={t('Target')}
              data-testid="combat-action-target-context"
            >
              <strong className="combat-action-target-name">
                {t('Target')}: {displayCreature(activeTarget.name, locale)}
              </strong>
              {activeTargetDistanceLabel != null && (
                <span>{t('Distance')}: {activeTargetDistanceLabel}</span>
              )}
            </p>
          </div>
        )}
        <p
          className="combat-enemy-wait-status"
          role="status"
          aria-live="polite"
          data-testid="combat-enemy-wait"
        >
          {turnLine}
        </p>
      </div>
    );
  }

  return (
    <div
      className="combat-action-deck"
      role="group"
      aria-label={t('Combat actions')}
      data-busy={busy || undefined}
      data-pending-action-id={pendingId || undefined}
      data-testid="combat-action-deck"
    >
      {character.in_combat && (
        <div className="combat-decision-context" data-testid="combat-decision-context">
          {activeTarget && (
            <p
              className="combat-action-target-context"
              role="status"
              aria-label={t('Target')}
              data-testid="combat-action-target-context"
            >
              <strong className="combat-action-target-name">
                {t('Target')}: {displayCreature(activeTarget.name, locale)}
              </strong>
              {activeTargetDistanceLabel && (
                <span>{t('Distance')}: {activeTargetDistanceLabel}</span>
              )}
            </p>
          )}
          <CombatTacticsStrip character={character} />
          <CombatActionEconomyStrip character={character} />
        </div>
      )}
      {!renderDeck && !deck.paralyzedTurn && tacticalHint ? (
        <div className="combat-tactical-hint-wrap combat-tactical-hint-deck">
          <p className="combat-tactical-hint" role="status">
            {tacticalHint.summary}
          </p>
          {tacticalHint.detail && tacticalHint.detail !== tacticalHint.summary ? (
            <details className="combat-tactical-detail">
              <summary>{t('Why?')}</summary>
              <p>{tacticalHint.detail}</p>
            </details>
          ) : null}
        </div>
      ) : null}
      {renderDeck ? (
        <div className="combat-action-grid combat-action-grid-main">
          {reactionActions.map(item => (
            <CombatActionButton
              key={item.id}
              item={item}
              busy={busy}
              pendingId={pendingId}
              primary={item.id === 'cast_shield'}
              onPress={() => item.action && fire(item.action, item.id)}
            />
          ))}
        </div>
      ) : (
        <>
          <div className="combat-action-grid combat-action-grid-main">
            {deck.main.map(item => (
              <CombatActionButton
                key={item.id}
                item={item}
                busy={busy}
                pendingId={pendingId}
                primary={item.kind === 'attack'}
                expanded={item.panelTarget != null && openPanel === item.panelTarget}
                embedDenial={false}
                externalDenialId={mainDenialLine ? mainDenialId : undefined}
                onPress={() => {
                  if (item.kind === 'panel' && item.panelTarget) {
                    if (item.disabled || !panelHasUsableActions(item.panelTarget)) return;
                    setOpenPanel(cur => (cur === item.panelTarget ? null : item.panelTarget ?? null));
                    return;
                  }
                  if (item.action) fire(item.action, item.id);
                }}
              />
            ))}
          </div>
          {deck.classPowerActions.length > 0 && (
            <>
              <p className="combat-tactics-heading">{t('Class abilities')}</p>
              <div
                className="combat-action-grid combat-action-grid-class-powers"
                data-testid="combat-class-powers"
              >
                {deck.classPowerActions.map(item => (
                  <CombatActionButton
                    key={item.id}
                    item={item}
                    busy={busy}
                    pendingId={pendingId}
                    primary={item.id === 'second_wind' || item.id === 'turn_undead'}
                    onPress={() => item.action && fire(item.action, item.id)}
                  />
                ))}
              </div>
            </>
          )}
          {mainDenialLine && !suppressRangeDenial ? (
            <div className="combat-deck-denial-wrap">
              <p
                id={mainDenialId}
                className="combat-deck-denial"
                role="status"
                aria-live="polite"
              >
                {mainDenialLine}
              </p>
              {mainDenialDetail && mainDenialDetail !== mainDenialLine ? (
                <details className="combat-denial-detail">
                  <summary>{t('Why?')}</summary>
                  <p>{mainDenialDetail}</p>
                </details>
              ) : null}
            </div>
          ) : null}
          {openPanel && (
            <div
              className="combat-subpanel"
              role="region"
              aria-label={openPanel === 'abilities' ? t('Cast spell') : t('Items')}
            >
              {openPanel === 'abilities' && targetName ? (
                <p className="combat-cast-target-line" role="status">
                  {t('Target')}: <strong>{displayCreature(targetName, locale)}</strong>
                </p>
              ) : null}
              {panelActions.length === 0 ? (
                <p className="combat-spell-panel-empty" role="status">
                  {openPanel === 'abilities'
                    ? t('No modeled combat spells right now — try Attack or a class feature when available.')
                    : t('No usable items in combat right now.')}
                </p>
              ) : (
              <div className="combat-action-grid combat-action-grid-sub">
                {panelActions.map(item => {
                  const spellBlocked = item.kind === 'spell' && item.action
                    ? economyDenialReason(economy, spellEconomySlot(item.label), t, character)
                    : undefined;
                  const merged: CombatActionItem = spellBlocked
                    ? { ...item, disabled: true, disabledReason: spellBlocked }
                    : item;
                  return (
                    <CombatActionButton
                      key={item.id}
                      item={merged}
                      busy={busy}
                      pendingId={pendingId}
                      onPress={() => merged.action && fire(merged.action, merged.id)}
                    />
                  );
                })}
              </div>
              )}
            </div>
          )}
          {deck.tactics.length > 0 && (
            <>
              <p className="combat-tactics-heading">{t('Movement and defense')}</p>
              <p className="combat-tactics-explainer" data-testid="combat-tactics-explainer">
                {t('You can move after an attack; Sprint spends your main action.')}
              </p>
              <div className="combat-action-grid combat-action-grid-tactics">
                {deck.tactics.map(item => (
                  <CombatActionButton
                    key={item.id}
                    item={item}
                    busy={busy}
                    pendingId={pendingId}
                    onPress={() => item.action && fire(item.action, item.id)}
                  />
                ))}
              </div>
            </>
          )}
          {deck.endTurn && (
            <button
              type="button"
              className={[
                'combat-end-turn',
                pendingId === deck.endTurn.id && busy ? 'combat-end-turn-pending' : '',
              ].filter(Boolean).join(' ')}
              disabled={busy}
              data-combat-action-id={deck.endTurn.id}
              aria-busy={pendingId === deck.endTurn.id && busy ? true : undefined}
              onClick={() => fire(deck.endTurn!.action!, deck.endTurn!.id)}
            >
              {deck.endTurn.label}
            </button>
          )}
        </>
      )}
    </div>
  );
}
