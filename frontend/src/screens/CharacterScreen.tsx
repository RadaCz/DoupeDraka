import { useMemo } from 'react';
import type { Character, Spell } from '../types';
import { useI18n } from '../i18n';
import { displayInventoryLabel, displayLocation } from '../i18n/gameDisplay';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import { displaySpellName } from '../spells/spellDisplay';
import { IconChevron, IconCheck, IconShield, IconWeapon } from '../components/characterIcons';
import { HpBar, SpellSlots, titleCase } from '../components/characterVitals';
import { CharacterInventoryPanel } from '../character/CharacterInventoryPanel';
import {
  ABILITY_HINT_KEYS,
  ABILITY_KEYS,
  ABILITY_LABEL_KEYS,
  equippedArmorInstance,
  equippedShieldInstance,
  equippedWeaponInstance,
  formatModifier,
  formatSavingThrowProficiencies,
  formatExperienceDisplay,
  formatExperienceVitalsValue,
  proficiencyBonus,
  isAtMaxMvpLevel,
  xpProgress,
} from '../character/characterSheet';
import { backgroundFeatureFor, backgroundFeatureUsed } from '../character/backgroundFeatures';
import { classFeatureLines } from '../character/classFeatures';
import { resolveMarketShopChips } from '../game/gameActions';
import { characterRaceFeatureRows, displayRaceTraits, raceTraitStatus } from '../character/raceTraits';
import {
  CAST_BLOCK_MESSAGES,
  castBlockReasonKey,
  heroModeledSpellRows,
  heroSpellRows,
  heroStoryOnlySpellRows,
} from '../spells/spellbook';
import { SpellNarrativeOnlyTag } from '../spells/SpellNarrativeOnlyTag';
import { MVP_RULESET_DISPLAY_FALLBACK } from '../game/mvpRulesetDisplay';
import { visibleQuestTimelineForCharacter } from '../questProgress';
import { combatInterruptView } from '../combat/combatInterruptCopy';

export function CharacterScreen({
  character,
  characters,
  spells,
  onSelect,
  onCreate,
  onOpenTools,
  onInventoryAction,
  onContinueAdventure,
  busy,
  error,
  maxLevel,
  xpPerLevel,
}: {
  character: Character | null;
  characters: Character[];
  spells: Spell[];
  onSelect: (character: Character) => void;
  onCreate: () => void;
  onOpenTools?: () => void;
  onInventoryAction?: (action: string) => void;
  /** Return to Play mid-fight after checking gear. */
  onContinueAdventure?: () => void;
  busy?: boolean;
  error?: string;
  /** Chapter level cap from `/reference` → `ruleset.max_level`. */
  maxLevel?: number;
  /** XP threshold per level from `/reference` → `ruleset.xp_per_level`. */
  xpPerLevel?: number;
}) {
  const { t, locale } = useI18n();

  const stillOpenObjective = useMemo(
    () => (character ? visibleQuestTimelineForCharacter(character).active : null),
    [character],
  );
  const fight = useMemo(
    () => (character ? combatInterruptView(character) : null),
    [character],
  );

  const spellRows = useMemo(
    () => (character ? heroSpellRows(character, spells) : []),
    [character, spells],
  );
  const modeledSpellRows = useMemo(
    () => (character ? heroModeledSpellRows(character, spells) : []),
    [character, spells],
  );
  const castableSpellRows = useMemo(
  () => (character
    ? modeledSpellRows.filter(row => castBlockReasonKey(character, row.spell, false) === null)
    : []),
    [character, modeledSpellRows],
  );
  const modeledNotReadyRows = useMemo(
    () => (character
      ? modeledSpellRows.filter(row => castBlockReasonKey(character, row.spell, false) !== null)
      : []),
    [character, modeledSpellRows],
  );
  const storySpellRows = useMemo(
    () => (character ? heroStoryOnlySpellRows(character, spells) : []),
    [character, spells],
  );
  const features = useMemo(
    () => (character ? classFeatureLines(character, t) : []),
    [character, t],
  );
  const backgroundFeature = useMemo(
    () => (character ? backgroundFeatureFor(character) : undefined),
    [character],
  );
  const raceTraits = useMemo(
    () => (character
      ? displayRaceTraits(
        characterRaceFeatureRows(character).map(trait => ({
          name: trait.name,
          text: '',
          trait_id: trait.id,
          modeled: trait.modeled,
          deferred: trait.deferred,
        })),
      )
      : []),
    [character],
  );

  if (!character) {
    return (
      <section className="screen empty-screen character-v2 character-fantasy-screen">
        <p className="eyebrow">{t('CHARACTER')}</p>
        <h1>{t('Your adventurers')}</h1>
        <p>{t('Create a hero and their full sheet will live here.')}</p>
        <button type="button" className="primary" onClick={onCreate}>{t('Create character')}</button>
      </section>
    );
  }

  const equippedWeapon = equippedWeaponInstance(character.item_instances);
  const equippedArmor = equippedArmorInstance(character.item_instances);
  const equippedShield = equippedShieldInstance(character.item_instances);
  const resolvedMaxLevel = maxLevel ?? MVP_RULESET_DISPLAY_FALLBACK.maxLevel;
  const resolvedXpPerLevel = xpPerLevel ?? MVP_RULESET_DISPLAY_FALLBACK.xpPerLevel;
  const atLevelCap = isAtMaxMvpLevel(character.level, resolvedMaxLevel);
  const xp = xpProgress(character.xp, resolvedXpPerLevel, atLevelCap);
  const hasSpellcasting = Object.values(character.max_spell_slots ?? {}).some(count => count > 0);
  const vitalsXp = formatExperienceVitalsValue(character.xp, resolvedXpPerLevel, atLevelCap);
  const experienceDisplay = formatExperienceDisplay(character.xp, resolvedXpPerLevel, atLevelCap, t);
  const marketShop = resolveMarketShopChips(character, t, locale);
  const inventoryItemCount = character.inventory?.length ?? 0;

  return (
    <section
      className="screen character-screen character-v2 character-fantasy-screen"
      aria-busy={busy || undefined}
      data-testid="character-fantasy-screen"
    >
      <header className="char-v2-identity char-fantasy-identity">
        <div className="char-v2-identity-row">
          <span className="char-v2-portrait" aria-hidden="true">{character.name.charAt(0).toUpperCase()}</span>
          <div className="char-v2-identity-copy">
            <h1 className="char-v2-name" data-testid="character-hero-name">{character.name}</h1>
            <p className="char-v2-subtitle">
              {t(titleCase(character.race))} · {t(titleCase(character.character_class))}
              {character.background ? ` · ${t(titleCase(character.background.replace(/_/g, ' ')))}` : ''}
            </p>
            <p className="char-v2-location" title={character.location} data-testid="character-hero-location">
              <span aria-hidden="true">⌖</span> {displayLocation(character.location, locale)}
            </p>
          </div>
        </div>
        <button
          type="button"
          className="char-v2-inventory-shortcut"
          data-testid="character-inventory-shortcut"
          aria-label={`${t('Open inventory')} (${inventoryItemCount})`}
          aria-controls="char-inventory-section"
          onClick={() => {
            const inventoryHeading = document.getElementById('char-inventory-heading');
            inventoryHeading?.scrollIntoView({ block: 'start' });
            inventoryHeading?.focus({ preventScroll: true });
          }}
        >
          <span className="char-v2-inventory-shortcut-label">
            <span aria-hidden="true">🎒</span> {t('Open inventory')}
          </span>
          <span className="char-v2-inventory-shortcut-count" aria-hidden="true">{inventoryItemCount}</span>
        </button>
        {fight ? (
          <div
            className="char-v2-combat-interrupt char-v2-combat-interrupt-lead"
            data-testid="character-combat-interrupt"
            data-in-combat="true"
            role="status"
          >
            <p className="char-v2-condition char-v2-combat">{t('Combat in progress')}</p>
            <p className="char-v2-combat-enemy">
              {fight.enemyName
                ? (
                  <>
                    <strong>{t(fight.enemyName)}</strong>
                    {fight.enemyHpLine ? ` · HP ${fight.enemyHpLine}` : ''}
                  </>
                )
                : t('A fight is still open — return to Play to finish it.')}
            </p>
            <p className="char-v2-combat-turn">
              {fight.playerTurn
                ? t('Your turn — drink a potion here or return to Play for attacks.')
                : t('Enemy turn — return to Play to see the next beat.')}
            </p>
            {onContinueAdventure ? (
              <button
                type="button"
                className="primary char-v2-return-fight"
                data-testid="character-return-to-fight"
                onClick={onContinueAdventure}
              >
                {t('Return to the fight')} <span aria-hidden="true">→</span>
              </button>
            ) : null}
          </div>
        ) : null}
        {stillOpenObjective ? (
          <div
            className="char-v2-still-open"
            data-testid="character-still-open-objective"
            data-still-open="true"
            data-what-next="true"
            aria-label={t('CURRENT OBJECTIVE')}
          >
            <p className="eyebrow">{t('Still open')} · {t('CURRENT OBJECTIVE')}</p>
            <p className="char-v2-still-open-label">
              <strong>{t(stillOpenObjective.label)}</strong>
              <span> — {t(stillOpenObjective.hint)}</span>
            </p>
          </div>
        ) : null}
        <div className="char-v2-vitals-primary" aria-label={t('Hero vitals')}>
          <span className="char-v2-vital">
            <small>{t('Hit points short')}</small>
            <strong className="tabular-nums" data-testid="character-hero-hp">{character.hp}/{character.max_hp}</strong>
          </span>
          <span className="char-v2-vital"><small>{t('Defense (AC)')}</small><strong className="tabular-nums">{character.armor_class}</strong></span>
          <span className="char-v2-vital"><small>{t('Level')}</small><strong className="tabular-nums">{character.level}</strong></span>
          <span className="char-v2-vital"><small>{t('Experience (XP)')}</small><strong className="tabular-nums">{vitalsXp}</strong></span>
        </div>
        <div className="char-v2-vitals-secondary">
          <span className="char-v2-vital"><small>{t('Gold')}</small><strong className="tabular-nums">{character.gold} {t('gp')}</strong></span>
          {hasSpellcasting && (
            <span className="char-v2-vital char-v2-vital-wide">
              <small>{t('Spell slots')}</small>
              <strong><SpellSlots character={character} t={t} /></strong>
            </span>
          )}
        </div>
        <HpBar character={character} />
        <div className="char-v2-combat-basics" aria-labelledby="char-combat-basics-heading">
          <h2 id="char-combat-basics-heading" className="char-v2-section-title visually-compact">{t('Combat basics')}</h2>
          <p className="char-v2-section-lead">
            <span>{t('Proficiency bonus')}: <strong className="tabular-nums">+{proficiencyBonus(character.level)}</strong></span>
            {' · '}
            <span>{t('Speed')}: <strong className="tabular-nums">{formatWizardSpeedFt(character.speed ?? 30, locale)}</strong></span>
          </p>
          {character.saving_throw_proficiencies && character.saving_throw_proficiencies.length > 0 && (
            <p className="char-v2-section-lead">
              {t('Saving throw proficiencies')}: {formatSavingThrowProficiencies(character.saving_throw_proficiencies, t)}
            </p>
          )}
          <p className="char-v2-section-lead char-v2-muted-hint">{t('Initiative in combat uses your Dexterity modifier on the roll.')}</p>
        </div>
        {character.concentration_spell ? (
          <p className="char-v2-condition" role="status">
            {t('Concentration')}: {t(character.concentration_spell)}
            {character.concentration_effect === 'bless' && character.concentration_bonus
              ? ` (+${character.concentration_bonus} ${t('attack & save bonus')})`
              : ''}
          </p>
        ) : null}
        {character.mage_armor_active ? (
          <p className="char-v2-condition" role="status">{t('Mage Armor active')}</p>
        ) : null}
        {character.invisible && (
          <p className="char-v2-condition" role="status">{t('Condition')}: {t('Invisible')}</p>
        )}
      </header>

      {error && (
        <p className="char-v2-inline-error" role="alert">{error}</p>
      )}
      {busy && (
        <p className="char-v2-busy" role="status">{t('Sending your action…')}</p>
      )}

      <section className="char-v2-section" aria-labelledby="char-equipment-heading">
        <h2 id="char-equipment-heading" className="char-v2-section-title">{t('Equipped gear')}</h2>
        <p className="char-v2-section-lead">
          {t('Equipped items set your armor class and attack. Armor and shields follow SRD 5.1 rules.')}
        </p>
        <div className="char-v2-equipped-row">
          {equippedWeapon ? (
            <article className="char-v2-equipped-card">
              <IconWeapon />
              <div className="char-v2-equipped-copy">
                <small>{t('Weapon')}</small>
                <strong>{displayInventoryLabel(equippedWeapon.name, locale)}</strong>
                {equippedWeapon.attack_bonus > 0 && (
                  <p className="char-v2-equipped-bonus">{t('Attack bonus')}: +{equippedWeapon.attack_bonus}</p>
                )}
              </div>
            </article>
          ) : (
            <p className="empty-note">{t('No weapon wielded.')}</p>
          )}
          {equippedArmor ? (
            <article className="char-v2-equipped-card">
              <IconShield />
              <div className="char-v2-equipped-copy">
                <small>{t('Armor')}</small>
                <strong>{displayInventoryLabel(equippedArmor.name, locale)}</strong>
              </div>
            </article>
          ) : (
            <p className="empty-note">{t('No armor worn (unarmored defense).')}</p>
          )}
          {equippedShield ? (
            <article className="char-v2-equipped-card">
              <IconShield />
              <div className="char-v2-equipped-copy">
                <small>{t('Shield')}</small>
                <strong>{displayInventoryLabel(equippedShield.name, locale)}</strong>
              </div>
            </article>
          ) : null}
        </div>
      </section>

      {marketShop.length > 0 && onInventoryAction && (
        <section className="char-v2-section char-market-trade" aria-labelledby="char-market-trade-heading" data-testid="char-market-trade">
          <h2 id="char-market-trade-heading" className="char-v2-section-title">{t('Buy & sell')}</h2>
          <p className="char-v2-section-lead">{t('Buy potions or sell gear you carry — Nib trades at the Goblin Market.')}</p>
          <div className="play-npc-topics">
            {marketShop.map(chip => (
              <button
                key={chip.action}
                type="button"
                className="play-npc-topic"
                disabled={busy}
                data-action={chip.action}
                data-price-gp={chip.priceGp ?? undefined}
                data-testid={chip.priceGp != null ? 'char-market-trade-chip' : undefined}
                onClick={() => onInventoryAction(chip.action)}
              >
                <strong>{chip.label}</strong>
                {chip.priceGp != null ? (
                  <span className="tabular-nums" data-testid="char-market-trade-price">
                    {chip.priceGp} {t('gp')}
                  </span>
                ) : null}
              </button>
            ))}
          </div>
        </section>
      )}

      <section id="char-inventory-section" className="char-v2-section" aria-labelledby="char-inventory-heading">
        <h2 id="char-inventory-heading" className="char-v2-section-title" tabIndex={-1}>{t('Inventory')}</h2>
        <CharacterInventoryPanel
          character={character}
          busy={busy}
          onInventoryAction={onInventoryAction}
          onContinueAdventure={onContinueAdventure}
        />
      </section>

      <section className="char-v2-section" aria-labelledby="char-progress-heading">
        <h2 id="char-progress-heading" className="char-v2-section-title">{t('Progress')}</h2>
        <article className="char-v2-progress-card">
          {atLevelCap ? (
            <>
              <p className="char-v2-xp-caption tabular-nums">{experienceDisplay}</p>
              <p className="char-v2-xp-caption" data-testid="level-cap-note">
                {t('In chapter 1, the highest level is {max_level}.').replace('{max_level}', String(resolvedMaxLevel))}
              </p>
            </>
          ) : xp.showBar ? (
            <>
              <div
                className="char-v2-xp-track"
                role="progressbar"
                aria-valuenow={xp.current}
                aria-valuemin={0}
                aria-valuemax={xp.threshold}
                aria-label={t('Experience toward next level')}
              >
                <span style={{ width: `${Math.min(100, (xp.current / xp.threshold) * 100)}%` }} />
              </div>
              <p className="char-v2-xp-caption tabular-nums">
                {formatExperienceDisplay(xp.xp, xp.threshold, false, t)}
              </p>
            </>
          ) : (
            <p className="char-v2-xp-caption tabular-nums">{experienceDisplay}</p>
          )}
        </article>
      </section>

      {backgroundFeature && (
        <section className="char-v2-section" aria-labelledby="char-background-feature-heading">
          <h2 id="char-background-feature-heading" className="char-v2-section-title">{t('Background feature')}</h2>
          <ul className="char-v2-spell-list">
            <li className="char-v2-spell-row">
              <div className="char-v2-spell-head">
                <strong>{t(backgroundFeature.nameKey)}</strong>
                <small>
                  {backgroundFeatureUsed(character, backgroundFeature)
                    ? t('Used this chapter')
                    : character.location === backgroundFeature.location
                      ? t('Available here')
                      : t('Travel to use')}
                </small>
              </div>
              <p className="char-v2-spell-text">{t(backgroundFeature.descriptionKey)}</p>
              <p className="char-v2-section-lead">
                {t('Usable at')}: {displayLocation(backgroundFeature.location, locale)}
              </p>
            </li>
          </ul>
        </section>
      )}

      {raceTraits.length > 0 && (
        <section className="char-v2-section" aria-labelledby="char-race-heading">
          <h2 id="char-race-heading" className="char-v2-section-title">{t('Racial traits')}</h2>
          {character.race_features?.darkvision_ft != null && (
            <p className="char-v2-section-lead" data-testid="char-darkvision-lead">
              {t('Darkvision')}:{' '}
              <strong className="tabular-nums">
                {formatWizardSpeedFt(character.race_features.darkvision_ft, locale)}
              </strong>
              {locale === 'cs' ? '. ' : ' — '}
              <span className="char-v2-muted-hint">{t('Used when the engine models light and vision.')}</span>
            </p>
          )}
          <ul className="char-v2-spell-list">
            {raceTraits.map(trait => (
              <li key={trait.trait_id ?? trait.name} className="char-v2-spell-row">
                <div className="char-v2-spell-head">
                  <strong>{t(trait.name)}</strong>
                  <small>{raceTraitStatus(trait, t)}</small>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      {features.length > 0 && (
        <section className="char-v2-section" aria-labelledby="char-features-heading">
          <h2 id="char-features-heading" className="char-v2-section-title">{t('Class features')}</h2>
          <ul className="char-v2-spell-list">
            {features.map(row => (
              <li key={row.key} className="char-v2-spell-row">
                <div className="char-v2-spell-head">
                  <strong>{row.label}</strong>
                  {row.status && <small>{row.status}</small>}
                </div>
                {row.detail && <p className="char-v2-spell-text">{row.detail}</p>}
              </li>
            ))}
          </ul>
        </section>
      )}

      {character.skill_proficiencies && character.skill_proficiencies.length > 0 && (
        <section className="char-v2-section" aria-labelledby="char-skills-heading">
          <h2 id="char-skills-heading" className="char-v2-section-title">{t('Skill proficiencies')}</h2>
          <p className="char-v2-section-lead">
            {character.skill_proficiencies.map(skill => {
              const expert = character.expertise_skills?.includes(skill);
              const label = t(skill);
              return expert ? `${label} (${t('expertise')})` : label;
            }).join(' · ')}
          </p>
        </section>
      )}

      <details className="char-v2-section char-v2-abilities-fold">
        <summary className="char-v2-section-title">{t('Ability scores')}</summary>
        <p className="char-v2-section-lead">{t('Core attributes from your hero sheet. Modifiers apply to rolls in play.')}</p>
        <div className="char-v2-ability-grid">
          {ABILITY_KEYS.map(key => {
            const score = character.abilities?.[key] ?? 10;
            return (
              <article key={key} className="char-v2-ability-card">
                <small>{t(ABILITY_LABEL_KEYS[key])}</small>
                <strong className="tabular-nums">{score}</strong>
                <span className="char-v2-mod tabular-nums">{formatModifier(score)}</span>
                <p className="char-v2-ability-hint">{t(ABILITY_HINT_KEYS[key])}</p>
              </article>
            );
          })}
        </div>
      </details>

      <section className="char-v2-section" aria-labelledby="char-spells-heading">
        <h2 id="char-spells-heading" className="char-v2-section-title">{t('Spells & abilities')}</h2>
        {!spellRows.length ? (
          <div className="spell-empty-state">
            <p>
              {hasSpellcasting
                ? t('Your hero has no prepared spells yet. Level up or learn spells through play when the engine grants them.')
                : t('This class does not cast spells in the current chapter. Fighters and Rogues use weapons and skills instead.')}
            </p>
            {onOpenTools && (
              <button type="button" className="text-button" onClick={onOpenTools}>{t('Open spell rules reference')}</button>
            )}
          </div>
        ) : (
          <>
            <p className="char-v2-section-lead">
              {t('Only spells marked “Engine modeled” spend slots and change HP or combat through the game engine.')}
            </p>
            {castableSpellRows.length > 0 ? (
              <>
                <h3 className="char-v2-subsection-title">{t('Castable spells')}</h3>
                <ul className="char-v2-spell-list">
                  {castableSpellRows.map(({ spell, known, prepared }) => (
                    <li key={spell.name} className="char-v2-spell-row">
                      <div className="char-v2-spell-head">
                        <strong>{displaySpellName(spell.name, locale, t)}</strong>
                        <small>{spell.level === 0 ? t('Cantrip') : t(`Level ${spell.level}`)}</small>
                      </div>
                      <p className="char-v2-spell-text">{spell.text || t('No description in the reference yet.')}</p>
                      <div className="char-v2-spell-tags">
                        {known && <span className="char-v2-tag">{t('Known')}</span>}
                        {prepared && <span className="char-v2-tag prepared">{t('Prepared')}</span>}
                        <span className="char-v2-tag">{t('Engine modeled')}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              </>
            ) : modeledNotReadyRows.length > 0 ? (
              <p className="empty-note">{t('No modeled spells are ready to cast right now (check slots or combat turn).')}</p>
            ) : (
              <p className="empty-note">{t('No modeled combat spells are ready.')}</p>
            )}
            {modeledNotReadyRows.length > 0 ? (
              <details className="char-v2-spell-story-details">
                <summary>{t('Modeled spells (not ready)')} ({modeledNotReadyRows.length})</summary>
                <ul className="char-v2-spell-list">
                  {modeledNotReadyRows.map(({ spell, known, prepared }) => {
                    const block = character ? castBlockReasonKey(character, spell, false) : null;
                    return (
                      <li key={spell.name} className="char-v2-spell-row muted">
                        <div className="char-v2-spell-head">
                          <strong>{displaySpellName(spell.name, locale, t)}</strong>
                          <small>{spell.level === 0 ? t('Cantrip') : t(`Level ${spell.level}`)}</small>
                        </div>
                        <p className="char-v2-spell-text">{spell.text || t('No description in the reference yet.')}</p>
                        <div className="char-v2-spell-tags">
                          {known && <span className="char-v2-tag">{t('Known')}</span>}
                          {prepared && <span className="char-v2-tag prepared">{t('Prepared')}</span>}
                          <span className="char-v2-tag">{t('Engine modeled')}</span>
                          {block && <span className="char-v2-tag warn">{t(CAST_BLOCK_MESSAGES[block])}</span>}
                        </div>
                      </li>
                    );
                  })}
                </ul>
              </details>
            ) : null}
            {storySpellRows.length > 0 ? (
              <details className="char-v2-spell-story-details">
                <summary>{t('Story-only catalog')} ({storySpellRows.length})</summary>
                <ul className="char-v2-spell-list">
                  {storySpellRows.map(({ spell, known, prepared }) => (
                    <li key={spell.name} className="char-v2-spell-row muted">
                      <div className="char-v2-spell-head">
                        <strong>{displaySpellName(spell.name, locale, t)}</strong>
                        <small>{spell.level === 0 ? t('Cantrip') : t(`Level ${spell.level}`)}</small>
                      </div>
                      <p className="char-v2-spell-text">{spell.text || t('No description in the reference yet.')}</p>
                      <div className="char-v2-spell-tags">
                        {known && <span className="char-v2-tag">{t('Known')}</span>}
                        {prepared && <span className="char-v2-tag prepared">{t('Prepared')}</span>}
                        <SpellNarrativeOnlyTag />
                      </div>
                    </li>
                  ))}
                </ul>
              </details>
            ) : null}
          </>
        )}
      </section>

      {characters.length > 1 && (
        <section className="char-v2-section" aria-labelledby="char-roster-heading">
          <h2 id="char-roster-heading" className="char-v2-section-title">{t('Switch adventurer')}</h2>
          <div className="roster-list">
            {characters.map(item => (
              <button
                type="button"
                className={`roster-card ${item.id === character.id ? 'current' : ''}`}
                key={item.id}
                onClick={() => onSelect(item)}
              >
                <span className="mini-portrait">{item.name.charAt(0).toUpperCase()}</span>
                <span className="roster-copy">
                  <strong>{item.name}</strong>
                  <small>{t(titleCase(item.race))} {t(titleCase(item.character_class))} · {t('Lv.')} {item.level}</small>
                </span>
                <span className="choice-arrow" aria-hidden="true">
                  {item.id === character.id ? <IconCheck /> : <IconChevron />}
                </span>
              </button>
            ))}
          </div>
        </section>
      )}
    </section>
  );
}
