import type { Character, JournalEvent } from '../types';
import { parseExplorationRollFromText } from '../game/exploreDice';
import { useI18n } from '../i18n';
import { JournalResultBody } from '../components/journalBlocks';
import { ShareButton } from '../components/ShareButton';
import { buildJournalShareMessage, journalExcerpt } from '../share/adventureShare';
import {
  categoryGlyph,
  categoryLabelKey,
  journalBeatCategory,
  journalBeatTimeLabel,
  shouldShowJournalActionLine,
} from './chronicle';
import { presentJournalAction } from '../i18n/journalActionPresent';

export function JournalBeatCard({
  event,
  anchorId,
  character,
  mode,
  collapseMechanics,
  showTurnBoundary = false,
  playFeedCompact = false,
  isLatestPlayBeat = false,
}: {
  event: JournalEvent;
  anchorId?: string;
  character?: Character | null;
  mode: 'play' | 'page';
  collapseMechanics?: boolean;
  /** Play feed: separator before a new player action beat. */
  showTurnBoundary?: boolean;
  playFeedCompact?: boolean;
  /** Peek feed shows only the latest beat — keep its action line for players and harness. */
  isLatestPlayBeat?: boolean;
}) {
  const { t, locale } = useI18n();
  const category = journalBeatCategory(event);
  const timeLabel = journalBeatTimeLabel(event.created_at, mode, locale);
  const location = character?.location;
  const showAction = shouldShowJournalActionLine(event, location);
  const levelUp = event.result.includes('LEVEL UP!');
  const action = presentJournalAction(event.action, locale);
  // Engine commands arrive in sentence-lowercase. Reuse the same translated
  // labels as the scene, without changing unknown free text or saved actions.
  const key = action.charAt(0).toUpperCase() + action.slice(1);
  const translated = locale === 'cs' && action === event.action ? t(key) : key;
  const turnActionLabel = translated === key ? action : translated;
  const exploreRoll = parseExplorationRollFromText(event.result);
  return (
    <article
      id={anchorId}
      className={`journal-beat journal-beat-${category} ${levelUp ? 'level-up-entry' : ''}${playFeedCompact ? ' journal-beat-play-feed' : ''}`}
      data-turn-boundary={showTurnBoundary ? 'true' : undefined}
      data-explore-roll={playFeedCompact && isLatestPlayBeat && exploreRoll !== null ? String(exploreRoll) : undefined}
    >
      {showTurnBoundary && (
        <div className="journal-turn-boundary" role="separator" aria-label={turnActionLabel}>
          <span className="journal-turn-boundary-label">{turnActionLabel}</span>
        </div>
      )}
      <div className={`journal-beat-head${playFeedCompact ? ' journal-beat-head-compact' : ''}`}>
        <span className="journal-beat-category" title={t(categoryLabelKey(category))}>
          <span aria-hidden="true">{categoryGlyph(category)}</span>
          <span className="journal-beat-category-label">{t(categoryLabelKey(category))}</span>
        </span>
        {timeLabel && <time dateTime={event.created_at}>{timeLabel}</time>}
        {character && (
          <ShareButton
            message={buildJournalShareMessage(character, journalExcerpt(event.result), event.action)}
          />
        )}
      </div>
      {showAction && !(playFeedCompact && showTurnBoundary && !isLatestPlayBeat) && (
        <p className="journal-action">
          <span aria-hidden="true">›</span> {turnActionLabel}
        </p>
      )}
      {levelUp && <strong className="level-up-banner">{t('LEVEL UP')}</strong>}
      {event.action.toLowerCase().includes('rest') && event.result.toLowerCase().includes('cannot rest') && (
        <strong className="spell-warning" role="status">
          {t('Rest unavailable during combat')}
        </strong>
      )}
      <div className="journal-narration">
        <JournalResultBody
          result={event.result}
          collapseMechanics={collapseMechanics}
          resolution={event.resolution}
        />
      </div>
    </article>
  );
}
