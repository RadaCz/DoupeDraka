import type { Locale } from '../i18n';
import type { TurnResolution, TurnResolutionBeat } from '../types';

function abilityLabel(ability: string | undefined, locale: Locale): string {
  if (!ability) return locale === 'cs' ? 'Zkouška' : 'Check';
  const key = ability.toLowerCase();
  if (locale !== 'cs') {
    return key.charAt(0).toUpperCase() + key.slice(1);
  }
  const cs: Record<string, string> = {
    strength: 'Síla',
    dexterity: 'Obratnost',
    constitution: 'Odolnost',
    intelligence: 'Inteligence',
    wisdom: 'Moudrost',
    charisma: 'Charisma',
  };
  return cs[key] ?? ability;
}

function toneWord(success: boolean | undefined, outcome: string | undefined, locale: Locale): string {
  const fail = success === false || /fail|miss/i.test(String(outcome || ''));
  if (fail) return locale === 'cs' ? 'neúspěch' : 'failure';
  if (success === true || /success|hit/i.test(String(outcome || ''))) {
    return locale === 'cs' ? 'úspěch' : 'success';
  }
  return '';
}

function formatCheckBeat(beat: TurnResolutionBeat, locale: Locale): string | null {
  const roll = beat.roll ?? beat.attack_roll;
  const total = roll?.total;
  const dc = beat.dc ?? beat.target_ac;
  const skill = typeof beat.skill === 'string' ? beat.skill : undefined;
  const label = skill
    ? skill
    : abilityLabel(typeof beat.ability === 'string' ? beat.ability : undefined, locale);
  const verdict = toneWord(
    typeof beat.success === 'boolean' ? beat.success : undefined,
    typeof beat.outcome === 'string' ? beat.outcome : undefined,
    locale,
  );
  if (typeof beat.message === 'string' && beat.message.trim()) {
    // Prefer engine message when it already carries dice + stakes.
    return beat.message.trim().replace(/\.$/, '');
  }
  if (total == null || dc == null) return null;
  const vs = locale === 'cs' ? 'proti OC' : 'vs DC';
  const tail = verdict ? ` — ${verdict}` : '';
  return `${label} ${total} ${vs} ${dc}${tail}`;
}

function formatAttackBeat(beat: TurnResolutionBeat, locale: Locale): string | null {
  const roll = beat.attack_roll ?? beat.roll;
  const total = roll?.total;
  const ac = beat.target_ac;
  const outcome = typeof beat.outcome === 'string' ? beat.outcome : undefined;
  if (typeof beat.message === 'string' && beat.message.trim()) {
    return beat.message.trim().replace(/\.$/, '');
  }
  if (total == null) return null;
  const item = typeof beat.item_attack_bonus === 'number' ? beat.item_attack_bonus : 0;
  const spell = typeof beat.spell_name === 'string' && beat.spell_name.trim();
  let bonusNote = '';
  if (item > 0 && !spell && beat.actor !== 'enemy') {
    const modifier = roll?.modifier;
    const signed = typeof modifier === 'number'
      ? (modifier >= 0 ? `+${modifier}` : String(modifier))
      : '';
    bonusNote = locale === 'cs'
      ? (signed ? ` (k20 ${signed}, zbraň +${item})` : ` (zbraň +${item})`)
      : (signed ? ` (d20 ${signed}, weapon +${item})` : ` (weapon +${item})`);
  }
  const vs = ac != null ? (locale === 'cs' ? ` proti OZ ${ac}` : ` vs AC ${ac}`) : '';
  const hit = /hit|crit/i.test(String(outcome || ''))
    ? (locale === 'cs' ? 'zásah' : 'hit')
    : /miss/i.test(String(outcome || ''))
      ? (locale === 'cs' ? 'vedle' : 'miss')
      : '';
  const head = locale === 'cs' ? 'Útok' : 'Attack';
  return `${head} ${total}${bonusNote}${vs}${hit ? ` — ${hit}` : ''}`;
}

/**
 * Compact dice/stakes line for Play TurnDelta — table tension without prose-only resolution.
 */
export function formatResolutionStakes(
  resolution: TurnResolution | null | undefined,
  locale: Locale = 'en',
): string | null {
  const beats = resolution?.beats;
  if (!beats?.length) return null;

  for (const beat of beats) {
    const kind = String(beat.kind || '');
    if (kind === 'check' || kind === 'saving_throw') {
      const line = formatCheckBeat(beat, locale);
      if (line) return line;
    }
  }
  let firstAttack: string | null = null;
  let enchanted: string | null = null;
  for (const beat of beats) {
    if (String(beat.kind || '') !== 'attack') continue;
    const line = formatAttackBeat(beat, locale);
    if (!line) continue;
    if (!firstAttack) firstAttack = line;
    const item = typeof beat.item_attack_bonus === 'number' ? beat.item_attack_bonus : 0;
    if (item > 0 && beat.actor !== 'enemy') enchanted = line;
  }
  if (enchanted) return enchanted;
  if (firstAttack) return firstAttack;
  for (const beat of beats) {
    if (kindIsDamage(beat) && (beat.damage != null || beat.damage_rolled != null)) {
      const dmg = typeof beat.damage === 'number' ? beat.damage : beat.damage_rolled;
      if (dmg == null) continue;
      return locale === 'cs' ? `Zásah ${dmg} zranění` : `Damage ${dmg}`;
    }
  }
  return null;
}

function kindIsDamage(beat: TurnResolutionBeat): boolean {
  const kind = String(beat.kind || '');
  return kind === 'damage' || kind === 'spell_damage';
}

/** Merge HP/gold delta with dice stakes so neither hides the other. */
export function mergeTurnDeltaWithStakes(
  delta: string | null,
  stakes: string | null,
): string | null {
  if (delta && stakes) {
    if (delta.toLowerCase().includes(stakes.toLowerCase().slice(0, 12))) return delta;
    return `${stakes} · ${delta}`;
  }
  return stakes || delta;
}
