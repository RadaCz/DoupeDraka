import { useEffect, useMemo, useRef, useState, type ComponentProps } from 'react';
import type { TurnPhase } from './pendingTurn';
import type {
  AppScreen,
  Character,
  Economy,
  HeroPreset,
  JournalEvent,
  ReferenceCatalog,
  LocationReference,
  QuestCatalog,
  Spell,
} from './types';
import { MORE_HUB_SCREENS } from './types';
import { useI18n } from './i18n';
import { displayLocation } from './i18n/gameDisplay';
import { firstCampaignRecallSummary } from './i18n/campaignRecallDisplay';
import { questStepsFromCatalog, visibleQuestTimelineForCharacter } from './questProgress';
import { questStakesMessage } from './quests/questStory';
import { latestStoryBeatForOverview } from './journal/journalPresentation';
import { isPlayerVisibleJournalEvent } from './journal/chronicle';
import { combatInterruptView } from './combat/combatInterruptCopy';
import { type JournalFilter } from './journalCategories';
import { InviteShareCard } from './components/InviteShareCard';
import { JournalChronicle } from './journal/JournalChronicle';
import { QuestChronicle } from './quests/QuestChronicle';
import { formatExperienceDisplay, isAtMaxMvpLevel } from './character/characterSheet';
import { HpBar, SpellSlots, titleCase } from './components/characterVitals';
import { GameScreenRouter } from './screens/GameScreenRouter';
import { readGameAudioEnabled, writeGameAudioEnabled } from './audio/gameAudio';
import { isLiteOnlyNarration } from './economy/narratorAvailability';

function ManaHelp({ economy }: { economy: Economy | null }) {
  const { t } = useI18n();
  const liteOnlyNarration = isLiteOnlyNarration(economy);
  const starsOn = Boolean(economy?.stars_payments_enabled);
  return (
    <details className="mana-info">
      <summary aria-label={t('About narrator credits')} title={t('About narrator credits')}>?</summary>
      <div className="mana-info-popover">
        <p>{t(liteOnlyNarration
          ? 'Lite is free. No narrator credits are charged in this beta.'
          : 'Narrator credits pay for changed turns at paid narration tiers. Lite turns, rests and no-op actions are free.')}</p>
        {!starsOn && <p>{t('Top-ups are not available yet')}</p>}
        {starsOn && (
          <p>{t('Stars are only for narrator credits — never for gold, HP, or spell slots.')}</p>
        )}
      </div>
    </details>
  );
}

export function HomeScreen({
  character,
  characters,
  presets,
  economy,
  events,
  freshHeroThisSession = false,
  questCatalog,
  onContinue,
  onCreate,
  onPreset,
  onOpenMap,
  onOpenQuests,
  onOpenJournal,
  xpPerLevel,
  maxLevel,
  unfinishedTurn = false,
}: {
  character: Character | null;
  characters: Character[];
  presets: HeroPreset[];
  economy: Economy | null;
  events: JournalEvent[];
  freshHeroThisSession?: boolean;
  questCatalog?: QuestCatalog;
  xpPerLevel?: number;
  maxLevel?: number;
  unfinishedTurn?: boolean;
  onContinue: () => void;
  onCreate: () => void;
  onPreset: (key: string) => void;
  onOpenMap?: () => void;
  onOpenQuests?: () => void;
  onOpenJournal?: () => void;
}) {
  const { t, locale } = useI18n();
  const flags = character?.quest_flags ?? {};
  const questTimeline = character
    ? visibleQuestTimelineForCharacter(character, questStepsFromCatalog(questCatalog))
  : null;
  const questStakes = character ? questStakesMessage(flags) : '';
  const lastBeat = character ? latestStoryBeatForOverview(events, locale) : '';
  const emptyJournalOverview = events.length === 0 && !lastBeat;
  const chapterOneFreshStart = Boolean(
    character
      && emptyJournalOverview
      && character.level <= 1
      && character.hp > 0
      && !flags.bell_quest_accepted
      && !flags.chapter_one_complete,
  );
  const freshCampaign = Boolean(
    character && (freshHeroThisSession || chapterOneFreshStart) && emptyJournalOverview,
  );
  const liteOnlyNarration = isLiteOnlyNarration(economy);
  const resumePlace = character ? displayLocation(character.location, locale) : '';
  const memoryEcho = firstCampaignRecallSummary(character?.scene_package?.campaign_recall, locale);
  const fight = character ? combatInterruptView(character) : null;
  return (
    <section className="screen home-screen home-screen-campaign home-fantasy-screen" data-testid="overview-fantasy-screen">
      <div className={`welcome-banner home-fantasy-banner${character ? ' has-character' : ''}`}>
        <div>
          <p className="eyebrow">{t('CHAPTER ONE')}</p>
          <h1>
            {character
              ? freshCampaign
                ? t('Your adventure begins, {name}.').replace('{name}', character.name)
                : `${t('Welcome back,')} ${character.name}.`
              : t('An adventure awaits.')}
          </h1>
          {!character && <p>{t('Step into a world of danger, discovery and dice.')}</p>}
        </div>
      </div>

      {!character && (
        <div className="home-stat-grid">
          {isLiteOnlyNarration(economy) ? (
            <article className="stat-card mana-card mana-card-lite-hint">
              <span className="stat-icon" aria-hidden="true">✧</span>
              <div>
                <small>{t('Lite storyteller')}</small>
                <p className="home-lite-hint">{t('Story turns use the free offline narrator. This closed beta build uses Lite only — paid narration cannot be enabled in Settings.')}</p>
              </div>
            </article>
          ) : (
            <article className="stat-card mana-card">
              <span className="stat-icon" aria-hidden="true">✧</span>
              <div className="mana-stat-copy"><small>{t('NARRATOR CREDITS')}</small><strong>{economy ? economy.balance.toFixed(1) : '—'} <i>⚡</i></strong><ManaHelp economy={economy} /></div>
              <small>
                {economy?.tier === 'lite' ? t('Lite') : economy?.tier === 'normal' ? t('Normal') : economy?.tier === 'pro' ? t('Pro') : t('Normal')}
                {' '}{t('tier')}
              </small>
            </article>
          )}
          <article className="stat-card">
            <span className="stat-icon" aria-hidden="true">◈</span>
            <div><small>{t('YOUR ADVENTURERS')}</small><strong>{Math.max(characters.length, character ? 1 : 0)}</strong></div>
            <small>{t('Ready when you are')}</small>
          </article>
        </div>
      )}

      {character ? (
        <article className="active-hero-card active-hero-card-focus home-fantasy-hero">
          <div className="active-hero-top">
            <div className="hero-portrait home-fantasy-portrait">{character.name.charAt(0).toUpperCase()}</div>
            <div className="active-hero-copy">
              <span className="eyebrow">{t('CURRENT ADVENTURER')}</span>
              <h2>{character.name}</h2>
              <p>{t(titleCase(character.race))} {t(titleCase(character.character_class))} <span>·</span> {t('Level')} {character.level}</p>
            </div>
            <span className="level-chip home-fantasy-level">{t('LV.')} {character.level}</span>
          </div>
          <HpBar character={character} />
          {character.hp <= 0 && (
            <p className="home-fallen-banner" role="status" data-testid="overview-fallen-banner">
              {t('You have fallen. Revive at a safe hub to continue — this is a setback, not the end of the chapter.')}
            </p>
          )}
          {!unfinishedTurn && emptyJournalOverview && character.hp > 0 && (
            <p className="home-first-session-hint" role="status" data-testid="home-first-session-hint">
              {t(
                freshCampaign && liteOnlyNarration
                  ? 'Lite storyteller is free for every turn in this beta. Adventure tab: tap the d6 or any chip — Czech or English works.'
                  : 'Adventure tab: tap the d6 to survey, or any chip — Czech or English works.',
              )}
            </p>
          )}
          {unfinishedTurn && character.hp > 0 && (
            <div
              className="home-session-recovery"
              role="status"
              data-testid="home-unfinished-turn"
            >
              <p>{t('You rejoined while a turn was still in flight. Continue adventure — your hero and journal are still saved.')}</p>
              <button type="button" className="ghost" onClick={onContinue}>
                {t('Continue adventure')} <span aria-hidden="true">→</span>
              </button>
            </div>
          )}
          <article className="home-resume-card home-fantasy-resume" aria-labelledby="home-resume-title">
            <p className="eyebrow">{t('Resume where you left off')}</p>
            <h2 id="home-resume-title" data-testid="overview-location">{resumePlace}</h2>
            {fight ? (
              <div
                className="home-resume-combat"
                data-testid="overview-combat-interrupt"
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
                <p className="home-resume-combat-turn">
                  {fight.playerTurn
                    ? t('Your turn — choose an action in Play.')
                    : t('Enemy turn — return to Play to see the next beat.')}
                </p>
              </div>
            ) : null}
            {questTimeline?.active && (
              <div className="home-resume-goal" data-testid="overview-objective" data-still-open="true">
                <p className="eyebrow">{t('Still open')} · {t('CURRENT OBJECTIVE')}</p>
                <p>
                  <strong>{t(questTimeline.active.label)}</strong>
                  <span> — {t(questTimeline.active.hint)}</span>
                </p>
              </div>
            )}
            {memoryEcho ? (
              <p className="home-resume-echo" data-testid="overview-resume-echo">
                <span className="eyebrow">{t('They remember')}</span>
                {memoryEcho}
              </p>
            ) : null}
            {questStakes && <p className="hub-quest-stakes">{t(questStakes)}</p>}
            {lastBeat && (
              <blockquote className="hub-last-beat home-resume-beat-block" data-testid="overview-last-beat">
                <p className="eyebrow">{t('LAST STORY BEAT')}</p>
                <p>{lastBeat}</p>
              </blockquote>
            )}
          </article>
          <div className="hero-card-footer">
            <span>{t('AC')} {character.armor_class}</span>
            <span>
              {formatExperienceDisplay(
                character.xp,
                xpPerLevel,
                isAtMaxMvpLevel(character.level, maxLevel),
                t,
              )}
            </span>
          </div>
          {character.hp <= 0 ? (
            <button
              type="button"
              className="primary continue-button"
              data-action="continue-to-revive"
              onClick={onContinue}
            >
              {t('Continue to revive')} <span aria-hidden="true">→</span>
            </button>
          ) : (
            <button
              type="button"
              className="primary continue-button"
              data-action={fight ? 'return-to-fight' : 'continue-adventure'}
              data-testid={fight ? 'overview-return-to-fight' : undefined}
              onClick={onContinue}
            >
              {fight ? t('Return to the fight') : t('Continue adventure')}{' '}
              <span aria-hidden="true">→</span>
            </button>
          )}
          <div className="home-shortcut-row">
            {onOpenJournal ? (
              <button type="button" className="home-shortcut" onClick={onOpenJournal}>{t('Journal')}</button>
            ) : null}
            {onOpenMap ? (
              <button type="button" className="home-shortcut" onClick={onOpenMap}>{t('Map')}</button>
            ) : null}
            {onOpenQuests ? (
              <button type="button" className="home-shortcut" onClick={onOpenQuests}>{t('Quests')}</button>
            ) : null}
          </div>
        </article>
      ) : (
        <article className="empty-adventure-card">
          <div className="empty-orbit" aria-hidden="true">✧</div>
          <h2>{t('Your story starts with a hero')}</h2>
          <p>{t('Choose a ready-made adventurer or create one of your own.')}</p>
          <button type="button" className="primary" onClick={onCreate}>{t('Create your character')} <span aria-hidden="true">→</span></button>
        </article>
      )}

      {!character && (
      <section className="section-block">
        <div className="section-heading">
          <div><p className="eyebrow">{t('QUICK START')}</p><h2>{t('Meet your first hero')}</h2></div>
          <button type="button" className="text-button" onClick={onCreate}>{t('Build your own')}</button>
        </div>
        <div className="preset-grid">
          {presets.map(preset => (
            <button type="button" className="preset-tile" key={preset.key} onClick={() => onPreset(preset.key)}>
              <span className={`preset-glyph ${preset.key}`} aria-hidden="true">{preset.key === 'healer' ? '♡' : preset.key === 'tank' ? '⬡' : preset.key === 'support' ? '♫' : '➶'}</span>
              <strong>{preset.name}</strong>
              <small>{t(preset.role)} · {t(titleCase(preset.character_class))}</small>
            </button>
          ))}
        </div>
      </section>
      )}
      {character && (
        <p className="screen-footnote">{t('Manage other heroes, invites, and references from the More tab.')}</p>
      )}
      {!character && (
        <p className="screen-footnote">{t('Pick a ready-made hero or build your own — after creation you land on Adventure to play Chapter One.')}</p>
      )}
    </section>
  );
}

export function GameScreen(props: {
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
  actionFeedback?: import('./screens/sharedPlayUI').ActionOutcomeFeedback | null;
  questToast?: string | null;
  onAction: (action: string) => void;
  onResumePending?: () => void;
  onOpenSheet: () => void;
  onOpenMap?: () => void;
  onOpenSettings?: () => void;
  onOpenQuests?: () => void;
  onOpenJournal?: () => void;
  onOpenFeedback?: () => void;
  onCancelTurn?: () => void;
  onRetryError?: () => void;
  onDismissActionFeedback?: () => void;
}) {
  return <GameScreenRouter {...props} turnPhase={props.turnPhase ?? 'idle'} />;
}

export { CharacterScreen } from './screens/CharacterScreen';

const CAMPAIGN_STYLE_GROUPS = [
  {
    key: 'difficulty' as const,
    label: 'Combat challenge',
    choices: [
      ['easy', 'Gentle', 'Enemies have less health, lower defense, and weaker attacks.'],
      ['normal', 'Balanced combat', 'Standard enemy strength.'],
      ['hard', 'Dangerous', 'Enemies are tougher, hit harder, and reward more XP.'],
    ] as const,
  },
  {
    key: 'tone' as const,
    label: 'Narrative tone',
    choices: [
      ['light', 'Hopeful', 'Hopeful adventures; danger feels survivable.'],
      ['balanced', 'Balanced tone', 'Balance wonder and danger with believable stakes.'],
      ['dark', 'Dark', 'Leans into dread and moral compromise.'],
      ['grimdark', 'Grim', 'An unforgiving world of decay, fear, and hard choices.'],
    ] as const,
  },
  {
    key: 'humor' as const,
    label: 'Humor',
    choices: [
      ['serious', 'Serious', 'No jokes; scenes stay straight.'],
      ['rare', 'Dry wit', 'Rare dry asides; no slapstick.'],
      ['frequent', 'Playful', 'Light banter and wry observations.'],
      ['comedy', 'Comedic', 'Comedic timing and absurd situations.'],
    ] as const,
  },
];

export function CampaignStylePanel({
  character,
  busy,
  onUpdate,
}: {
  character: Character;
  busy: boolean;
  onUpdate: (settings: Record<string, string | boolean>) => void;
}) {
  const { t, locale } = useI18n();
  return (
    <section className="section-block campaign-style-panel" aria-labelledby="campaign-style-heading">
      <div className="section-heading">
        <div>
          <p className="eyebrow">{t('ADVENTURE STYLE')}</p>
          <h2 id="campaign-style-heading">{t('Campaign mood and tone')}</h2>
        </div>
      </div>
      <p className="section-lead">{t('Difficulty, tone, and humor apply to this character only.')}</p>
      <article className="campaign-location campaign-location-compact">
        <span aria-hidden="true">⌖</span>
        <div>
          <small>{t('CURRENT LOCATION')}</small>
          <strong>{displayLocation(character.location, locale)}</strong>
        </div>
      </article>
      {CAMPAIGN_STYLE_GROUPS.map(group => (
        <fieldset className="settings-card" key={group.key} disabled={busy}>
          <legend>{t(group.label)}</legend>
          <div className="option-row">
            {group.choices.map(([value, label, detail]) => (
              <button
                type="button"
                key={value}
                className={`option-card ${character[group.key] === value ? 'selected' : ''}`}
                aria-pressed={character[group.key] === value}
                onClick={() => onUpdate({ [group.key]: value })}
              >
                <strong>{t(label)}</strong>
                <small>{t(detail)}</small>
              </button>
            ))}
          </div>
        </fieldset>
      ))}
      <fieldset className="settings-card verbose-setting" disabled={busy}>
        <legend>{t('Story detail')}</legend>
        <p>{t('Choose how much descriptive prose you want between the game facts.')}</p>
        <div className="option-row">
          {[{ value: true, label: 'Immersive', detail: '3–5 sentences' }, { value: false, label: 'Concise', detail: '1–2 sentences' }].map(option => (
            <button
              type="button"
              key={String(option.value)}
              className={`option-card ${character.verbose === option.value ? 'selected' : ''}`}
              aria-pressed={character.verbose === option.value}
              onClick={() => onUpdate({ verbose: option.value })}
            >
              <strong>{t(option.label)}</strong>
              <small>{t(option.detail)}</small>
            </button>
          ))}
        </div>
      </fieldset>
      </section>
  );
}

export function CampaignScreen({ onOpenSettings }: { onOpenSettings: () => void }) {
  const { t } = useI18n();
  return (
    <section className="screen empty-screen">
      <p className="eyebrow">{t('CAMPAIGN')}</p>
      <h1>{t('Adventure style moved')}</h1>
      <p>{t('Difficulty, tone, and humor now live under Settings → Campaign mood and tone.')}</p>
      <button type="button" className="primary" onClick={onOpenSettings}>{t('Open settings')}</button>
    </section>
  );
}

export { ToolsScreen } from './screens/ToolsScreen';

export { MapScreen } from './map/MapScreen';

export function QuestPanel(props: ComponentProps<typeof QuestChronicle>) {
  return <QuestChronicle {...props} />;
}

export function QuestScreen({
  character,
  questCatalog,
  journalEvents,
  onOpenJournal,
  onOpenMap,
  onContinueAdventure,
}: {
  character: Character | null;
  questCatalog?: QuestCatalog;
  journalEvents?: JournalEvent[];
  onOpenJournal?: () => void;
  onOpenMap?: (location?: string) => void;
  onContinueAdventure?: () => void;
}) {
  const { t } = useI18n();
  if (!character) {
    return <section className="screen"><p>{t('Choose or create an adventurer to track quests.')}</p></section>;
  }
  return (
    <section className="screen quest-screen quest-screen-v2">
      <QuestChronicle
        character={character}
        questCatalog={questCatalog}
        journalEvents={journalEvents}
        onOpenJournal={onOpenJournal}
        onOpenMap={onOpenMap}
        onContinueAdventure={onContinueAdventure}
      />
    </section>
  );
}

export function JournalScreen({
  events,
  character,
  onContinueAdventure,
}: {
  events: JournalEvent[];
  character: Character | null;
  /** Return to Play after an interrupt — journal alone is not enough orientation. */
  onContinueAdventure?: () => void;
}) {
  const { t, locale } = useI18n();
  const [filter, setFilter] = useState<JournalFilter>('all');
  const filters: Array<{ id: JournalFilter; label: string }> = [
    { id: 'all', label: t('All beats') },
    { id: 'story', label: t('Story') },
    { id: 'talk', label: t('Talk & NPCs') },
    { id: 'discover', label: t('Discoveries') },
    { id: 'combat', label: t('Combat') },
    { id: 'quest', label: t('Quest beats') },
    { id: 'rewards', label: t('Rewards & consequences') },
  ];
  const questTimeline = character
    ? visibleQuestTimelineForCharacter(character)
    : null;
  const lastBeat = character ? latestStoryBeatForOverview(events, locale) : '';
  const resumePlace = character ? displayLocation(character.location, locale) : '';
  const hasVisibleJournalEvents = events.some(isPlayerVisibleJournalEvent);
  const memoryEcho = firstCampaignRecallSummary(character?.scene_package?.campaign_recall, locale);
  const fight = character ? combatInterruptView(character) : null;
  return (
    <section className="screen journal-screen journal-screen-v2" data-testid="journal-fantasy-screen">
      <div className="page-title">
        <p className="eyebrow">{t('HISTORY')}</p>
        <h1>{t('Journal')}</h1>
        <p>{t('Chronicle of your adventure — newest entries at the bottom.')}</p>
        {hasVisibleJournalEvents && (
          <a className="journal-latest-link" href="#journal-latest-entry">
            {t('Jump to latest entry')} <span aria-hidden="true">↓</span>
          </a>
        )}
      </div>
      {character ? (
        <article
          className="journal-resume-card"
          aria-labelledby="journal-resume-title"
          data-testid="journal-resume-card"
        >
          <p className="eyebrow">{t('Resume where you left off')}</p>
          <h2 id="journal-resume-title" data-testid="journal-resume-location">{resumePlace}</h2>
          {fight ? (
            <div
              className="journal-resume-combat"
              data-testid="journal-combat-interrupt"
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
              <p className="journal-resume-combat-turn">
                {fight.playerTurn
                  ? t('Your turn — return to Play to choose an action.')
                  : t('Enemy turn — return to Play to see the next beat.')}
              </p>
            </div>
          ) : null}
          {questTimeline?.active ? (
            <div
              className="journal-resume-goal"
              data-testid="journal-still-open-objective"
              data-still-open="true"
              data-what-next="true"
            >
              <p className="eyebrow">{t('Still open')} · {t('CURRENT OBJECTIVE')}</p>
              <p>
                <strong>{t(questTimeline.active.label)}</strong>
                <span> — {t(questTimeline.active.hint)}</span>
              </p>
            </div>
          ) : null}
          {memoryEcho ? (
            <p className="journal-resume-echo" data-testid="journal-resume-echo">
              <span className="eyebrow">{t('They remember')}</span>
              {memoryEcho}
            </p>
          ) : null}
          {lastBeat ? (
            <blockquote className="journal-resume-beat" data-testid="journal-resume-last-beat">
              <p className="eyebrow">{t('LAST STORY BEAT')}</p>
              <p>{lastBeat}</p>
            </blockquote>
          ) : null}
          {onContinueAdventure ? (
            <button
              type="button"
              className="primary journal-resume-continue"
              data-testid="journal-continue-adventure"
              data-action={fight ? 'return-to-fight' : 'continue-adventure'}
              onClick={onContinueAdventure}
            >
              {fight ? t('Return to the fight') : t('Continue adventure')}{' '}
              <span aria-hidden="true">→</span>
            </button>
          ) : null}
        </article>
      ) : null}
      <div className="journal-filter-row" role="tablist" aria-label={t('Filter journal')}>
        {filters.map(item => (
          <button
            key={item.id}
            type="button"
            role="tab"
            aria-selected={filter === item.id}
            className={filter === item.id ? 'journal-filter active' : 'journal-filter'}
            onClick={() => setFilter(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <JournalChronicle events={events} character={character} filter={filter} mode="page" />
    </section>
  );
}

export type AccountAuthPresentation = 'telegram' | 'browser' | 'browser_pending_telegram';

export function SettingsScreen({
  character,
  economy,
  busy,
  error,
  onChangeTier,
  onLanguageChange,
  onUpdateCampaign,
  onOpenTools,
  onOpenPrivacy,
  onDeleteActiveCharacter,
  onDeleteAllGameData,
  dataDeleteBusy,
  dataDeleteNotice,
  accountAuth,
  showTelegramLink,
  telegramLinkBusy,
  telegramLinkNotice,
  onLinkTelegram,
  onPurchaseStarsPackage,
  purchaseBusy,
  purchaseNotice,
}: {
  character: Character | null;
  economy: Economy | null;
  busy: boolean;
  error: string | null;
  onChangeTier: (tier: string) => void;
  onLanguageChange?: (language: 'en' | 'cs') => void;
  onUpdateCampaign?: (settings: Record<string, string | boolean>) => void;
  onOpenTools?: () => void;
  onOpenPrivacy?: () => void;
  onDeleteActiveCharacter?: () => void;
  onDeleteAllGameData?: (confirm: string) => void;
  dataDeleteBusy?: boolean;
  dataDeleteNotice?: string | null;
  accountAuth?: AccountAuthPresentation;
  showTelegramLink?: boolean;
  telegramLinkBusy?: boolean;
  telegramLinkNotice?: string | null;
  onLinkTelegram?: () => void;
  onPurchaseStarsPackage?: (packageKey: string) => void;
  purchaseBusy?: boolean;
  purchaseNotice?: string | null;
}) {
  const { t, locale, setLocale } = useI18n();
  const liteOnlyNarration = isLiteOnlyNarration(economy);
  const starsOn = Boolean(economy?.stars_payments_enabled);
  const starsPackages = (economy?.packages ?? []).filter(pkg => typeof pkg.price_stars === 'number');
  const [wipeConfirm, setWipeConfirm] = useState('');
  const [gameSoundsOn, setGameSoundsOn] = useState(() => readGameAudioEnabled());
  const accountStatusLabel =
    accountAuth === 'telegram'
      ? t('Signed in with Telegram')
      : accountAuth === 'browser_pending_telegram'
        ? t('Browser account — link Telegram to unify access')
        : accountAuth === 'browser'
          ? t('Signed in with a browser account')
          : null;
  return (
    <section className="screen settings-screen">
      <div className="page-title"><p className="eyebrow">{t('YOUR PREFERENCES')}</p><h1>{t('Settings')}</h1><p>{t('Manage how each adventure turn is narrated.')}</p></div>
      {accountStatusLabel && (
        <section className="section-block account-status-block" aria-labelledby="account-status-heading">
          <div className="section-heading">
            <div>
              <p className="eyebrow">{t('ACCOUNT')}</p>
              <h2 id="account-status-heading">{t('Sign-in method')}</h2>
            </div>
          </div>
          <p className="account-status-copy" role="status">{accountStatusLabel}</p>
        </section>
      )}
      {showTelegramLink && onLinkTelegram && (
        <section className="section-block telegram-link-block" aria-labelledby="telegram-link-heading">
          <div className="section-heading">
            <div>
              <p className="eyebrow">{t('ACCOUNT')}</p>
              <h2 id="telegram-link-heading">{t('Link Telegram')}</h2>
            </div>
          </div>
          <p>{t('Connect this browser account to your Telegram identity so both entry points share the same heroes.')}</p>
          <button type="button" className="primary" disabled={busy || telegramLinkBusy} onClick={onLinkTelegram}>
            {telegramLinkBusy ? t('Linking…') : t('Link Telegram now')}
          </button>
          {telegramLinkNotice && <p className="notice" role="status">{telegramLinkNotice}</p>}
        </section>
      )}
      <section className="section-block locale-setting">
        <label className="field-label" htmlFor="app-language">
          <span className="settings-section-icon" aria-hidden="true">🌍</span>
          {t('Language')}
        </label>
        <select id="app-language" className="form-select" value={locale} onChange={event => {
          const next = event.target.value === 'cs' ? 'cs' : 'en';
          setLocale(next);
          onLanguageChange?.(next);
        }}>
          <option value="en">{t('English')}</option>
          <option value="cs">{t('Czech')}</option>
        </select>
      </section>
      <section className="section-block locale-setting" data-testid="settings-game-sounds">
        <label className="field-label" htmlFor="game-sounds-toggle">
          <span className="settings-section-icon" aria-hidden="true">🔊</span>
          {t('Game sounds')}
        </label>
        <p className="settings-tier-hint muted">{t('Short dice and combat cues when you roll or strike. Off automatically when reduced motion is on.')}</p>
        <label className="toggle-row">
          <input
            id="game-sounds-toggle"
            type="checkbox"
            checked={gameSoundsOn}
            onChange={event => {
              const next = event.target.checked;
              setGameSoundsOn(next);
              writeGameAudioEnabled(next);
            }}
          />
          <span>{t('Enable game sounds')}</span>
        </label>
      </section>
      {onOpenTools && (
        <div className="settings-shortcuts">
          <button type="button" className="text-button" onClick={onOpenTools}>{t('Rules and spell reference')}</button>
        </div>
      )}
      {character && onUpdateCampaign && (
        <CampaignStylePanel character={character} busy={busy} onUpdate={onUpdateCampaign} />
      )}
      {!liteOnlyNarration && (
        <article className="balance-card">
          <div className="balance-icon" aria-hidden="true">⚡</div>
          <div className="balance-copy">
            <small>{t('AVAILABLE NARRATOR CREDITS')}</small>
            <strong>{economy ? economy.balance.toFixed(1) : '—'} <i>⚡</i></strong>
            <p>{t('Spell slots are separate from narrator credits.')}</p>
          </div>
          <ManaHelp economy={economy} />
        </article>
      )}
      <section className="section-block">
        <div className="section-heading"><div><p className="eyebrow"><span aria-hidden="true">🎭</span> {t('THE STORYTELLER')}</p><h2>{t('Choose narration quality')}</h2></div></div>
        <div className="tier-list">
          {economy?.tiers.map(tier => (
            <button
              type="button"
              className={`tier-card ${economy.tier === tier.key ? 'selected' : ''}`}
              key={tier.key}
              disabled={busy || economy.tier === tier.key}
              onClick={() => onChangeTier(tier.key)}
            >
              <span className={`tier-dot ${tier.key}`} />
              <span className="tier-copy">
                <strong>{t(tier.label)}</strong>
                <small>{t(tier.description)}</small>
              </span>
              <span className="tier-cost">
                {tier.cost === 0 ? t('No cost') : (
                  <>
                    {tier.cost.toFixed(1)} <i>⚡</i>
                    <small>{t('/ changed turn')}</small>
                  </>
                )}
              </span>
            </button>
          ))}
        </div>
        {economy && economy.tiers.some(tier => tier.key === 'pro') === false
          && economy.tiers.some(tier => tier.key === 'normal') && (
          <p className="settings-tier-hint muted" role="note">{t('Pro tier is disabled in this beta.')}</p>
        )}
        {error && <p className="error" role="alert">{error}</p>}
      </section>
      {liteOnlyNarration ? (
        <article className="notice-card storyteller-note" role="note">
          <div>
            <strong>{t('Free offline storyteller (Lite)')}</strong>
            <p>{t('Paid narration and purchases are disabled in this beta. Narrator credits are unused; spell slots only power spellcasting.')}</p>
          </div>
        </article>
      ) : starsOn && onPurchaseStarsPackage ? (
        <>
          <section className="section-block" data-testid="settings-stars-purchase">
            <div className="section-heading">
              <div>
                <p className="eyebrow"><span aria-hidden="true">⭐</span> {t('Narrator credits purchase')}</p>
                <h2>{t('Buy narrator credits')}</h2>
              </div>
            </div>
            <p className="settings-tier-hint muted">{t('Stars are only for narrator credits — never for gold, HP, or spell slots.')}</p>
            <div className="tier-list">
              {starsPackages.map(pkg => (
                <button
                  type="button"
                  key={pkg.key}
                  className="tier-card"
                  disabled={busy || purchaseBusy}
                  onClick={() => onPurchaseStarsPackage(pkg.key)}
                >
                  <span className="tier-copy">
                    <strong>{t(pkg.label)}</strong>
                    <small>{pkg.mana.toFixed(1)} ⚡</small>
                  </span>
                  <span className="tier-cost">
                    {pkg.price_stars} <small>⭐</small>
                  </span>
                </button>
              ))}
            </div>
            {purchaseNotice && <p className="notice" role="status">{purchaseNotice}</p>}
          </section>
          <section className="section-block">
            <div className="section-heading"><div><p className="eyebrow"><span aria-hidden="true">⚡</span> {t('HOW IT WORKS')}</p><h2>{t('Narrator credits')}</h2></div></div>
            <div className="mana-explainer">
              <div><strong>⚡ {t('Narrator credits')}</strong><p>{t('Pays for a story turn when the game state changes. Balance is shared by your Telegram account.')}</p></div>
              <div><strong>✦ {t('Spell slots')}</strong><p>{t('Spell slots power casting for spellcaster classes. They are separate from narrator credits, which pay only for story turns.')}</p></div>
            </div>
          </section>
        </>
      ) : (
        <>
          <article className="notice-card"><span aria-hidden="true">ⓘ</span><div><strong>{t('Top-ups are not available yet')}</strong><p>{t('This build does not process payments. No real-money purchase can be made from the Mini App.')}</p></div></article>
          <section className="section-block">
            <div className="section-heading"><div><p className="eyebrow"><span aria-hidden="true">⚡</span> {t('HOW IT WORKS')}</p><h2>{t('Narrator credits')}</h2></div></div>
            <div className="mana-explainer">
              <div><strong>⚡ {t('Narrator credits')}</strong><p>{t('Pays for a story turn when the game state changes. Balance is shared by your Telegram account.')}</p></div>
              <div><strong>✦ {t('Spell slots')}</strong><p>{t('Spell slots power casting for spellcaster classes. They are separate from narrator credits, which pay only for story turns.')}</p></div>
            </div>
          </section>
          <article className="notice-card storyteller-note" role="note">
            <div>
              <strong>{t('When is the storyteller using AI?')}</strong>
              <p>{t(economy?.tiers.some(tier => tier.key === 'normal')
                ? 'Lite always uses the built-in offline storyteller for free. Normal charges narrator credits only when an external provider (for example NVIDIA NIM or Groq) is configured and delivers paid narration. Local Ollama is not billed on Normal. Pro is disabled in closed beta. Tiers never change game rules.'
                : 'Lite always uses the built-in offline storyteller for free. Paid narration tiers are not available in this closed beta build.')}</p>
            </div>
          </article>
        </>
      )}
      {(onOpenPrivacy || onDeleteActiveCharacter || onDeleteAllGameData) && (
        <section className="section-block privacy-data-section" aria-labelledby="privacy-data-heading">
          <div className="section-heading">
            <div>
              <p className="eyebrow">{t('YOUR DATA')}</p>
              <h2 id="privacy-data-heading">{t('Privacy & data')}</h2>
            </div>
          </div>
          <p>{t('Draft privacy notice for the closed friends playtest. You can delete saved heroes here; contact the operator for a full account wipe.')}</p>
          {onOpenPrivacy && (
            <button type="button" className="text-button" onClick={onOpenPrivacy}>{t('Open privacy policy (draft)')}</button>
          )}
          {character && onDeleteActiveCharacter && (
            <button
              type="button"
              className="danger-button"
              disabled={busy || dataDeleteBusy}
              onClick={() => {
                if (window.confirm(t('Delete this hero and all saved progress for them? This cannot be undone.'))) {
                  onDeleteActiveCharacter();
                }
              }}
            >
              {t('Delete active hero')}
            </button>
          )}
          {onDeleteAllGameData && (
            <div className="wipe-form">
              <label className="field-label" htmlFor="wipe-confirm">{t('Type DELETE to remove every hero on this account')}</label>
              <input
                id="wipe-confirm"
                className="form-input"
                autoComplete="off"
                value={wipeConfirm}
                disabled={busy || dataDeleteBusy}
                onChange={event => setWipeConfirm(event.target.value)}
              />
              <button
                type="button"
                className="danger-button"
                disabled={busy || dataDeleteBusy || wipeConfirm.trim() !== 'DELETE'}
                onClick={() => {
                  onDeleteAllGameData(wipeConfirm.trim());
                  setWipeConfirm('');
                }}
              >
                {t('Delete all heroes on this account')}
              </button>
            </div>
          )}
          {dataDeleteNotice && <p className="notice" role="status">{dataDeleteNotice}</p>}
        </section>
      )}
      <section className="section-block license-section">
        <div className="section-heading"><div><p className="eyebrow">{t('CONTENT CREDITS')}</p><h2>{t('SRD 5.1 license')}</h2></div></div>
        <details>
          <summary>{t('Show attribution and license')}</summary>
          <p>
            {t('This work includes material taken from the System Reference Document 5.1 (“SRD 5.1”) by Wizards of the Coast LLC and available at the official SRD page. The SRD 5.1 is licensed under the Creative Commons Attribution 4.0 International License.')}
            {' '}
            <a href="https://dnd.wizards.com/resources/systems-reference-document">{t('the official SRD page')}</a>
            {' · '}
            <a href="https://creativecommons.org/licenses/by/4.0/legalcode">{t('Creative Commons Attribution 4.0 International License')}</a>
          </p>
        </details>
      </section>
    </section>
  );
}

export function MoreScreen({
  onNavigate,
  onCreateHero,
  hasHero,
}: {
  onNavigate: (screen: AppScreen) => void;
  onCreateHero?: () => void;
  hasHero?: boolean;
}) {
  const { t } = useI18n();
  const links: Array<{ key: AppScreen; label: string; description: string; glyph: string }> = [
    { key: 'map', label: t('Map'), description: t('World map and travel'), glyph: '🗺' },
    { key: 'quests', label: t('Quests'), description: t('Main quest and progress'), glyph: '🎯' },
    { key: 'journal', label: t('Journal'), description: t('Story and action history'), glyph: '📜' },
    { key: 'settings', label: t('Settings'), description: t('Language, narrator and game'), glyph: '⚙' },
    { key: 'tools', label: t('Rules & spells'), description: t('SRD reference and encounter tools'), glyph: '⬡' },
  ];
  return (
    <section className="screen more-screen">
      <div className="page-title"><p className="eyebrow">{t('MENU')}</p><h1>{t('More')}</h1></div>
      <InviteShareCard />
      {hasHero && onCreateHero && (
        <button type="button" className="text-button more-create-hero" onClick={onCreateHero}>{t('Create another adventurer')}</button>
      )}
      <ul className="more-link-list">
        {links.map(link => (
          <li key={link.key}>
            <button type="button" className="more-link-card" onClick={() => onNavigate(link.key)}>
              <span aria-hidden="true">{link.glyph}</span>
              <div><strong>{link.label}</strong><small>{link.description}</small></div>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function BottomNav({ screen, onNavigate }: { screen: AppScreen; onNavigate: (screen: AppScreen) => void }) {
  const { t } = useI18n();
  const moreScreens = MORE_HUB_SCREENS;
  const characterScreens: AppScreen[] = ['character'];
  const active: AppScreen =
    screen === 'create' || screen === 'home'
      ? 'home'
      : screen === 'game'
        ? 'game'
        : characterScreens.includes(screen)
          ? 'character'
          : moreScreens.includes(screen)
            ? 'more'
            : screen;
  const items: Array<{ key: AppScreen; label: string; glyph: string }> = [
    { key: 'home', label: t('Overview'), glyph: '⌂' },
    { key: 'game', label: t('Adventure'), glyph: '⚔' },
    { key: 'character', label: t('Character'), glyph: '♙' },
    { key: 'more', label: t('More'), glyph: '•••' },
  ];
  return (
    <nav className="bottom-nav" aria-label={t('Main navigation')}>
      {items.map(item => (
        <button
          type="button"
          className={active === item.key ? 'active' : ''}
          aria-current={active === item.key ? 'page' : undefined}
          key={item.key}
          onClick={() => onNavigate(item.key)}
        >
          <span aria-hidden="true">{item.glyph}</span>
          <small>{item.label}</small>
        </button>
      ))}
    </nav>
  );
}
