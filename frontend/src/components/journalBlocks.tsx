import type { TurnResolution } from '../types';
import { parseExplorationRollFromText } from '../game/exploreDice';
import { useI18n } from '../i18n';
import { localizeMechanicsLine, presentEngineEventLine } from '../i18n/gameDisplay';
import { presentNarrationProse } from '../i18n/narrationPresent';
import { beatToChips } from '../combat/combatResolution';

const MECHANIC_LINE = /^(Attack roll:|Attack with\b|.*\bdamage\b|Saving throw[:—-]|Roll \d+(?:\/\d+)?(?: \([^)]+\))? [+\-]?\d+.*(?:total save modifier|=).*|Automatic failure —|Exploration roll:|Intelligence check:|Wisdom check:|Strength check:|Dexterity check:|Constitution check:|Charisma check:|.* vs (DC|AC) \d+)/i;
const QUEST_LINE = /\b(quest|shrine bell|return the bell|caldus|nib|vault of echoes|bell warden|echo shard|úkol|zvon|chrámový zvon|nibovo|krypta|strážce zvonu)\b/i;
const STATE_LINE = /\b(your hp:|hp:|gold|inventory|level up!|xp|recover \d+ hp|ready your|you ready your|spell slot)\b/i;
const DISCOVERY_LINE = /^New discovery:/i;

export function splitNarrationAndFacts(
  result: string, roles?: TurnResolution['npc_line_roles'],
): { narration: string; facts: string; memories?: string } {
  const trimmed = result.trim();
  if (!trimmed) return { narration: '', facts: '' };
  // The same event can arrive before prose, after multi-paragraph narration, or on reload.
  // Never fold anything if the persisted lines and the resolver's annotations disagree.
  if (roles?.includes('reply')) {
    const boundary = trimmed.lastIndexOf('\n\n');
    const lines = (boundary < 0 ? trimmed : trimmed.slice(boundary + 2)).split('\n');
    if (lines.length === roles.length && roles.every(role => role === 'reply' || role === 'memory')) {
      return {
        narration: boundary < 0 ? '' : trimmed.slice(0, boundary).trim(),
        facts: lines.filter((_, i) => roles[i] === 'reply').join('\n'),
        memories: lines.filter((_, i) => roles[i] === 'memory').join('\n'),
      };
    }
  }
  const splitAt = trimmed.indexOf('\n\n');
  if (splitAt === -1) {
    if (
      MECHANIC_LINE.test(trimmed)
      || QUEST_LINE.test(trimmed)
      || STATE_LINE.test(trimmed)
      || DISCOVERY_LINE.test(trimmed)
    ) {
      return { narration: '', facts: trimmed };
    }
    return { narration: trimmed, facts: '' };
  }
  return {
    narration: trimmed.slice(0, splitAt).trim(),
    facts: trimmed.slice(splitAt + 2).trim(),
  };
}

function localizeMechanic(line: string, locale: 'en' | 'cs') {
  return localizeMechanicsLine(line, locale);
}

function presentJournalProse(line: string, locale: 'en' | 'cs'): string {
  if (locale !== 'cs') return line;
  return presentNarrationProse(presentEngineEventLine(line, locale), locale);
}

function mechanicTone(line: string): 'success' | 'failure' | 'neutral' {
  const lower = line.toLowerCase();
  if (/failure|miss|fail/.test(lower)) return 'failure';
  if (/success|hit\.|defeated/.test(lower)) return 'success';
  return 'neutral';
}

type JournalBlockKind = 'prose' | 'dialogue' | 'mechanic' | 'quest' | 'state' | 'outcome';

const DIALOGUE_LINE = /^(?:[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][\wÁČĎÉĚÍŇÓŘŠŤÚŮÝŽáčďéěíňóřšťúůýž'’.-]+(?:\s+[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][\wÁČĎÉĚÍŇÓŘŠŤÚŮÝŽáčďéěíňóřšťúůýž'’.-]+){0,2}\s*[:—–-]\s*)?[„"«].+[“"»]\.?$/;

export function splitJournalResult(result: string, locale: 'en' | 'cs') {
  const blocks: Array<{ kind: JournalBlockKind; text: string; tone?: 'success' | 'failure' | 'neutral' }> = [];
  const paragraphs = result.split('\n\n');
  for (const paragraph of paragraphs) {
    const lines = paragraph.split('\n');
    let prose: string[] = [];
    const flushProse = () => {
      if (prose.length) {
        blocks.push({ kind: 'prose', text: prose.join('\n') });
        prose = [];
      }
    };
    for (const line of lines) {
      const trimmed = line.trim();
      if (MECHANIC_LINE.test(trimmed)) {
        flushProse();
        const text = localizeMechanic(trimmed, locale);
        blocks.push({ kind: 'mechanic', text, tone: mechanicTone(text) });
      } else if (QUEST_LINE.test(trimmed)) {
        flushProse();
        blocks.push({
          kind: 'quest',
          text: locale === 'cs' ? presentEngineEventLine(trimmed, locale) : trimmed,
        });
      } else if (STATE_LINE.test(trimmed)) {
        flushProse();
        blocks.push({
          kind: 'state',
          text: locale === 'cs' ? presentEngineEventLine(trimmed, locale) : trimmed,
        });
      } else if (DISCOVERY_LINE.test(trimmed)) {
        flushProse();
        blocks.push({
          kind: 'quest',
          text: locale === 'cs' ? presentEngineEventLine(trimmed, locale) : trimmed,
        });
      } else if (DIALOGUE_LINE.test(trimmed)) {
        flushProse();
        const text = presentJournalProse(trimmed, locale);
        if (text) blocks.push({ kind: 'dialogue', text });
      } else if (trimmed) {
        const text = presentJournalProse(trimmed, locale);
        if (text) prose.push(text);
      }
    }
    flushProse();
  }
  return blocks;
}

function blockClass(kind: JournalBlockKind, tone?: 'success' | 'failure' | 'neutral', text?: string) {
  if (kind === 'mechanic') {
    const exploration = Boolean(text && parseExplorationRollFromText(text) !== null);
    return `journal-mechanic journal-mechanic-${tone ?? 'neutral'}${exploration ? ' journal-mechanic-exploration' : ''}`;
  }
  if (kind === 'quest') return 'journal-quest';
  if (kind === 'state') return 'journal-state';
  if (kind === 'dialogue') return 'journal-dialogue';
  if (kind === 'outcome') return 'journal-outcome';
  return 'journal-prose';
}

function FactBlocks({
  blocks,
  collapseMechanics,
  t,
}: {
  blocks: ReturnType<typeof splitJournalResult>;
  collapseMechanics: boolean;
  t: (value: string) => string;
}) {
  const mechanicBlocks = blocks.filter(block => block.kind === 'mechanic');
  const visible = collapseMechanics ? blocks.filter(block => block.kind !== 'mechanic') : blocks;
  return (
    <>
      {visible.map((block, index) => (
        <p
          key={`sec-${index}`}
          className={blockClass(block.kind, block.tone, block.text)}
          role={block.kind === 'prose' ? undefined : 'status'}
        >
          {block.text}
        </p>
      ))}
      {collapseMechanics && mechanicBlocks.length > 0 && (
        <details className="journal-mechanics-fold">
          <summary>{t('Rolls and outcomes')}</summary>
          {mechanicBlocks.map((block, index) => (
            <p
              key={`mech-${index}`}
              className={blockClass(block.kind, block.tone, block.text)}
              role="status"
            >
              {block.text}
            </p>
          ))}
        </details>
      )}
    </>
  );
}

/** Player-visible attack line. The total modifier includes a Magic Weapon +1 when the beat carries it. */
export function attackRollLine(
  beat: {
    attack_roll?: {
      total?: number;
      modifier?: number;
      second_d20?: number;
      advantage?: boolean;
      disadvantage?: boolean;
    };
    target_ac?: number;
    item_attack_bonus?: number;
  },
  locale: 'en' | 'cs',
): string {
  const roll = beat.attack_roll;
  const total = roll?.total ?? 0;
  const modifier = typeof roll?.modifier === 'number' ? roll.modifier : 0;
  const signed = modifier >= 0 ? `+${modifier}` : String(modifier);
  const item = typeof beat.item_attack_bonus === 'number' ? beat.item_attack_bonus : 0;
  const itemNote = item > 0
    ? (locale === 'cs' ? `, zbraň +${item}` : `, weapon +${item}`)
    : '';
  const modeNote = roll?.second_d20 != null
    ? (roll.advantage
      ? (locale === 'cs' ? ` (druhý ${roll.second_d20}; výhoda)` : ` (other ${roll.second_d20}; advantage)`)
      : roll.disadvantage
        ? (locale === 'cs' ? ` (druhý ${roll.second_d20}; nevýhoda)` : ` (other ${roll.second_d20}; disadvantage)`)
        : (locale === 'cs' ? ` (druhý ${roll.second_d20})` : ` (other ${roll.second_d20})`))
    : '';
  const ac = beat.target_ac != null ? ` vs AC ${beat.target_ac}` : '';
  return `Attack roll: ${total}${modeNote} (d20 ${signed}${itemNote})${ac}`;
}

/** Prefer structured resolution beats over English regex heuristics when present. */
export function blocksFromResolution(
  resolution: TurnResolution | null | undefined,
  locale: 'en' | 'cs',
): ReturnType<typeof splitJournalResult> {
  if (!resolution?.beats?.length) return [];
  const blocks: ReturnType<typeof splitJournalResult> = [];
  for (const beat of resolution.beats) {
    const kind = String(beat.kind);
    const message = typeof beat.message === 'string' ? beat.message : '';
    if (kind === 'action_denied') {
      const text = message || resolution.player_message || '';
      if (text) blocks.push({ kind: 'outcome', text, tone: 'failure' });
      continue;
    }
    if (
      kind === 'attack'
      || kind === 'damage'
      || kind === 'healing'
      || kind === 'spell_damage'
      || kind === 'saving_throw'
      || kind === 'check'
    ) {
      const parts: string[] = [];
      if (message) parts.push(message);
      else {
        if (kind === 'damage' || kind === 'healing') {
          const chipId = kind === 'damage' ? 'bonus-damage' : 'healing';
          const effectLabel = beatToChips(beat, locale).find(chip => chip.id === chipId)?.label;
          if (effectLabel) parts.push(effectLabel);
        }
        if (kind === 'attack' && beat.attack_roll) {
          parts.push(attackRollLine(beat, locale));
        }
        if (kind === 'attack') {
          const effectChips = beatToChips(beat, locale).filter(chip =>
            chip.id === 'attack-dmg'
            || chip.id === 'attack-dueling'
            || chip.id === 'attack-item-dmg'
            || chip.id === 'attack-bell-weakness'
          );
          parts.push(...effectChips.map(chip => chip.label));
        }
        if (kind === 'saving_throw') {
          const save = beatToChips(beat, locale).find(chip => chip.id === 'save');
          if (save) parts.push(save.label);
        }
        if (beat.outcome) parts.push(String(beat.outcome));
        const dmg = typeof beat.damage === 'number' ? beat.damage : beat.damage_rolled;
        if (kind === 'spell_damage' && beat.subtype === 'saving_throw') {
          const save = beatToChips(beat, locale).find(chip => chip.id === 'spell-save');
          if (save) parts.push(save.label);
        } else if (kind === 'spell_damage' && dmg != null) {
          parts.push(`Damage: ${dmg}`);
        }
      }
      const text = parts.join(' ').trim();
      if (text) {
        blocks.push({
          kind: 'mechanic',
          text: localizeMechanic(text, locale),
          tone: mechanicTone(text),
        });
      }
      continue;
    }
    if (message) {
      blocks.push({
        kind: kind === 'quest' ? 'quest' : 'outcome',
        text: locale === 'cs' ? presentEngineEventLine(message, locale) : message,
      });
    }
  }
  return blocks;
}

export function JournalResultBody({
  result,
  collapseMechanics = false,
  resolution,
}: {
  result: string;
  collapseMechanics?: boolean;
  resolution?: TurnResolution | null;
}) {
  const { locale, t } = useI18n();
  const { narration, facts, memories } = splitNarrationAndFacts(
    result, resolution?.intent_kind === 'talk' ? resolution.npc_line_roles : undefined,
  );
  const recall = memories ? memories.split('\n').flatMap(line => splitJournalResult(line, locale)) : [];
  const structured = blocksFromResolution(resolution, locale);
  const factBlocks = memories !== undefined
    ? facts.split('\n').flatMap(line => splitJournalResult(line, locale))
    : splitJournalResult(facts, locale);
  // When resolution carries mechanics, still show leftover prose from narration/facts split.
  const proseOnly = structured.length > 0 ? factBlocks.filter(block => block.kind !== 'mechanic') : [];
  const merged = structured.length > 0 ? [...proseOnly, ...structured] : factBlocks;
  const outcome = merged.length > 0 && (
    <FactBlocks blocks={merged} collapseMechanics={collapseMechanics} t={t} />
  );
  return (
    <>
      {memories !== undefined && outcome}
      {narration && (
        <p className="journal-narration-prose" aria-label={t('Narration')}>
          {presentNarrationProse(narration, locale)}
        </p>
      )}
      {memories === undefined && outcome}
      {recall.length > 0 && (
        <details className="journal-recall">
          <summary>{t('They remember')}</summary>
          <FactBlocks blocks={recall} collapseMechanics={false} t={t} />
        </details>
      )}
    </>
  );
}
