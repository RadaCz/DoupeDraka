import type { Character, JournalEvent, QuestCatalog } from '../types';
import { combatInterruptView } from '../combat/combatInterruptCopy';
import { useI18n } from '../i18n';
import { displayLocation } from '../i18n/gameDisplay';
import { firstCampaignRecallSummary } from '../i18n/campaignRecallDisplay';
import { bellWardenLevelGateNotice } from '../game/gameActions';
import { journalExcerpt } from '../share/adventureShare';
import { questStepsFromCatalog, visibleQuestTimelineForCharacter } from '../questProgress';
import {
  questJournalSnippets,
  questLearnedFromFlags,
  questObjectiveWhy,
  questStakesMessage,
} from './questStory';
import { bellWardenPreparations, optionalLeads } from './adventureChronicle';

export function QuestChronicle({
  character,
  questCatalog,
  journalEvents = [],
  onOpenJournal,
  onOpenMap,
  onContinueAdventure,
}: {
  character: Character;
  questCatalog?: QuestCatalog;
  journalEvents?: JournalEvent[];
  onOpenJournal?: () => void;
  onOpenMap?: (location?: string) => void;
  onContinueAdventure?: () => void;
}) {
  const { t, locale } = useI18n();
  const flags = character.quest_flags ?? {};
  const levelGateNotice = bellWardenLevelGateNotice(character, t);
  const stepSource = questStepsFromCatalog(questCatalog);
  const { done, active, teaser } = visibleQuestTimelineForCharacter(character, stepSource);
  const learned = questLearnedFromFlags(flags);
  const stakes = questStakesMessage(flags);
  const why = active ? questObjectiveWhy(active, flags) : '';
  const sideQuest = questCatalog?.side_quests?.[0];
  const sideComplete = sideQuest ? Boolean(flags[sideQuest.reward_flag]) : false;
  const atNextLocation = active?.location && character.location === active.location;
  const journalSnippets = questJournalSnippets(journalEvents);
  const leads = optionalLeads(character);
  const preparations = bellWardenPreparations(character);
  const fight = combatInterruptView(character);
  const resumePlace = displayLocation(character.location, locale);
  const memoryEcho = firstCampaignRecallSummary(character.scene_package?.campaign_recall, locale);

  const renderChronicleCards = (cards: ReturnType<typeof optionalLeads>, sectionId: string) => (
    <ul className="adventure-chronicle-list" aria-labelledby={sectionId}>
      {cards.map(card => (
        <li key={card.id} className={`adventure-chronicle-card status-${card.status}`}>
          <div className="adventure-chronicle-card-head">
            <h3 className="adventure-chronicle-card-title">{t(card.titleKey)}</h3>
            <span className={`adventure-chronicle-status status-${card.status}`}>{t(card.statusLabelKey)}</span>
          </div>
          <p className="adventure-chronicle-card-body">{t(card.bodyKey)}</p>
        </li>
      ))}
    </ul>
  );

  return (
    <>
      <div className="page-title">
        <p className="eyebrow">{t('CAMPAIGN')}</p>
        <h1>{t('Quests')}</h1>
      </div>
      <article
        className="quest-resume-card"
        data-testid="quest-resume-card"
        aria-labelledby="quest-resume-title"
      >
        <p className="eyebrow">{t('Resume where you left off')}</p>
        <h2 id="quest-resume-title" data-testid="quest-resume-location">{resumePlace}</h2>
        {fight ? (
          <div
            className="quest-resume-combat"
            data-testid="quest-combat-interrupt"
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
            <p className="quest-resume-combat-turn">
              {fight.playerTurn
                ? t('Your turn — return to Play to choose an action.')
                : t('Enemy turn — return to Play to see the next beat.')}
            </p>
          </div>
        ) : null}
        {memoryEcho ? (
          <p className="quest-resume-echo" data-testid="quest-resume-echo">
            <span className="eyebrow">{t('They remember')}</span>
            {memoryEcho}
          </p>
        ) : null}
        {onContinueAdventure ? (
          <button
            type="button"
            className="primary quest-resume-continue"
            data-testid="quest-continue-adventure"
            data-action={fight ? 'return-to-fight' : 'continue-adventure'}
            onClick={onContinueAdventure}
          >
            {fight ? t('Return to the fight') : t('Continue adventure')}{' '}
            <span aria-hidden="true">→</span>
          </button>
        ) : null}
      </article>
      <article className="quest-main-card quest-v2-main">
        <p className="eyebrow">{t('MAIN QUEST')}</p>
        <h2>{t('The lost shrine bell')}</h2>
        <p>{t('Return Caldus’s stolen bell and quiet the Vault of Echoes.')}</p>
        {stakes && <p className="quest-stakes">{t(stakes)}</p>}
      </article>
      {active ? (
        <article
          className={`quest-next-card quest-v2-active ${atNextLocation ? 'here' : ''}`}
          data-testid="quest-still-open-objective"
          data-still-open="true"
          data-what-next="true"
        >
          <p className="eyebrow">{t('Still open')} · {t('CURRENT OBJECTIVE')}</p>
          <h2>{t(active.label)}</h2>
          <p>{t(active.hint)}</p>
          {levelGateNotice ? (
            <p className="quest-level-gate" role="status">{levelGateNotice}</p>
          ) : null}
          {why && <p className="quest-why">{t(why)}</p>}
          {active.location && (
            <p className="quest-next-meta">
              {atNextLocation
                ? t('You are at the right location.')
                : `${t('Head to')}: ${displayLocation(active.location, locale)}`}
            </p>
          )}
          <div className="quest-v2-actions">
            {onContinueAdventure && !fight ? (
              <button type="button" className="primary" onClick={onContinueAdventure}>
                {t('Continue adventure')}
              </button>
            ) : null}
            {active.location && onOpenMap && (
              <button type="button" className="text-button" onClick={() => onOpenMap(active.location)}>
                {t('Open map')}
              </button>
            )}
          </div>
        </article>
      ) : (
        <article className="quest-next-card done">
          <p className="eyebrow">{t('CHAPTER ONE')}</p>
          <h2>{t('Bell quest complete')}</h2>
          <p>{t('The shrine bell is home and the Bell Warden is defeated.')}</p>
        </article>
      )}
      {teaser && <p className="quest-teaser">{t(teaser)}</p>}
      {leads.length > 0 && (
        <section className="adventure-chronicle-section" aria-labelledby="quest-optional-leads-heading">
          <h2 id="quest-optional-leads-heading" className="adventure-chronicle-section-title eyebrow">
            {t('Optional leads')}
          </h2>
          {renderChronicleCards(leads, 'quest-optional-leads-heading')}
        </section>
      )}
      {preparations.length > 0 && (
        <section className="adventure-chronicle-section" aria-labelledby="quest-boss-prep-heading">
          <h2 id="quest-boss-prep-heading" className="adventure-chronicle-section-title eyebrow">
            {t('Preparation for the Bell Warden')}
          </h2>
          {renderChronicleCards(preparations, 'quest-boss-prep-heading')}
        </section>
      )}
      {learned.length > 0 && (
        <section className="quest-learned-block">
          <p className="eyebrow">{t('What you have learned')}</p>
          <ul className="quest-learned-list">
            {learned.map(item => (
              <li key={item}>{t(item)}</li>
            ))}
          </ul>
        </section>
      )}
      {journalSnippets.length > 0 && (
        <section className="quest-journal-block">
          <div className="section-heading quest-journal-heading">
            <p className="eyebrow">{t('From your journal')}</p>
            {onOpenJournal && (
              <button type="button" className="text-button" onClick={onOpenJournal}>
                {t('Full journal')}
              </button>
            )}
          </div>
          <ul className="quest-journal-snippets">
            {journalSnippets.map(event => (
              <li key={event.id}>
                <span className="quest-journal-action">{event.action}</span>
                <p>{journalExcerpt(event.result, 160)}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
      {sideQuest && (
        <article className={`quest-next-card ${sideComplete ? 'done' : ''}`}>
          <p className="eyebrow">{t('SIDE QUEST')}</p>
          <h2>{t(sideQuest.title)}</h2>
          <p>{sideComplete ? t('Relic secured in the Forgotten Crypt.') : t(sideQuest.hint)}</p>
        </article>
      )}
      {done.length > 0 && (
        <ol className="quest-step-list">
          {done.map(step => (
            <li key={step.id} className="quest-step done">
              <span className="quest-step-marker" aria-hidden="true">✓</span>
              <div>
                <strong>{t(step.label)}</strong>
                <small>{t('Complete')}</small>
              </div>
            </li>
          ))}
        </ol>
      )}
    </>
  );
}
