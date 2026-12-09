import { formatWizardSpeedFt } from '../character/wizardDisplay';
import type { Locale } from '../i18n';
import {
  displayAbilityAbbrev,
  displayCreature,
  displaySpell,
  displayWeaponLabel,
} from '../i18n/gameDisplay';
import type { Character, Spell, TurnResolution, TurnResolutionBeat } from '../types';
import { buildTacticalCombatHint } from './combatTacticalHint';

export type ResolutionChipTone = 'hit' | 'miss' | 'crit' | 'heal' | 'warn' | 'neutral';

export interface ResolutionChip {
  id: string;
  label: string;
  tone: ResolutionChipTone;
}

function attackSourceLabel(beat: TurnResolutionBeat, locale: Locale): string {
  const spell = typeof beat.spell_name === 'string' ? beat.spell_name.trim() : '';
  if (spell) return displaySpell(spell, locale);
  const weapon = typeof beat.weapon === 'string' ? beat.weapon.trim() : '';
  if (weapon) return displayWeaponLabel(weapon, locale);
  return locale === 'cs' ? 'Útok' : 'Attack';
}

function outcomeLabel(outcome: string | undefined, locale: Locale): string {
  const o = (outcome ?? '').toLowerCase();
  if (locale === 'cs') {
    if (o === 'hit') return 'zásah';
    if (o === 'miss') return 'minutí';
    if (o === 'critical_hit') return 'kritický zásah';
    if (o === 'critical_miss') return 'kritické minutí';
    return o || 'výsledek';
  }
  if (o === 'critical_hit') return 'critical hit';
  if (o === 'critical_miss') return 'critical miss';
  return o || 'outcome';
}

function outcomeTone(outcome: string | undefined): ResolutionChipTone {
  const o = (outcome ?? '').toLowerCase();
  if (o === 'critical_hit' || o === 'hit') return o === 'critical_hit' ? 'crit' : 'hit';
  if (o === 'miss' || o === 'critical_miss') return 'miss';
  return 'neutral';
}

function hpChip(
  id: string,
  who: string,
  hp: number | undefined,
  max: number | undefined,
  locale: Locale,
): ResolutionChip | null {
  if (hp == null || max == null) return null;
  const label = locale === 'cs'
    ? `${who}: ${hp}/${max} životů`
    : `${who}: ${hp}/${max} HP`;
  return { id, label, tone: hp / max <= 0.25 ? 'warn' : 'neutral' };
}

function formatDamageCs(amount: number): string {
  return `poškození ${amount}`;
}

/** Doubled damage is vulnerability. The chip shows the roll and the result the engine applied. */
function spellDamageDetail(beat: TurnResolutionBeat, damage: number, locale: Locale): string {
  const rolled = typeof beat.damage_rolled === 'number' ? beat.damage_rolled : undefined;
  const vulnerable = rolled != null && rolled > 0 && damage > rolled && !beat.half_damage_on_success;
  if (!vulnerable) {
    return locale === 'cs' ? formatDamageCs(damage) : `${damage} damage`;
  }
  const kind = typeof beat.vulnerability === 'string' ? beat.vulnerability.trim() : '';
  if (locale === 'cs') {
    const what = kind ? `zranitelnost vůči ${kind}` : 'zranitelnost';
    return `${what} (${rolled} → ${damage})`;
  }
  const what = kind ? `vulnerable to ${kind}` : 'vulnerable';
  return `${what} (${rolled} → ${damage})`;
}

const DAMAGE_TYPE_CS: Record<string, string> = {
  acid: 'kyselina',
  bludgeoning: 'drtivé',
  cold: 'chlad',
  fire: 'oheň',
  force: 'síla',
  lightning: 'blesk',
  necrotic: 'nekrotické',
  piercing: 'bodné',
  poison: 'jed',
  psychic: 'psychické',
  radiant: 'zářivé',
  slashing: 'sečné',
  thunder: 'hrom',
};

function damageTypeLabel(value: unknown, locale: Locale): string {
  if (typeof value !== 'string' || !value.trim()) return '';
  const key = value.trim().toLowerCase();
  if (locale === 'cs') return DAMAGE_TYPE_CS[key] ?? key;
  return key.charAt(0).toUpperCase() + key.slice(1);
}

function displayEffectSpell(value: string, locale: Locale): string {
  const cleaned = value.trim();
  const canonical = cleaned.toLowerCase() === 'magic weapon' ? 'Magic Weapon' : cleaned;
  return displaySpell(canonical, locale);
}

function effectSourceLabel(beat: TurnResolutionBeat, locale: Locale): string {
  const source = typeof beat.source === 'string' ? beat.source : '';
  const spell = typeof beat.spell_name === 'string' ? beat.spell_name.trim() : '';
  if (source === 'sneak_attack') return locale === 'cs' ? 'Kradmý útok' : 'Sneak Attack';
  if (source === 'second_wind') return locale === 'cs' ? 'Druhý dech' : 'Second Wind';
  if (source === 'weapon_enchantment' && spell) return displayEffectSpell(spell, locale);
  const localized = locale === 'cs' && typeof beat.source_label_cs === 'string'
    ? beat.source_label_cs.trim()
    : '';
  const plain = typeof beat.source_label === 'string' ? beat.source_label.trim() : '';
  return localized || plain || (locale === 'cs' ? 'Bonusový účinek' : 'Bonus effect');
}

function rollFormula(beat: TurnResolutionBeat): string {
  const dice = typeof beat.roll?.dice === 'string' ? beat.roll.dice.trim() : '';
  if (!dice) return '';
  const modifier = beat.roll?.modifier ?? 0;
  return modifier > 0 ? `${dice}+${modifier}` : modifier < 0 ? `${dice}${modifier}` : dice;
}

function savingThrowDetail(beat: TurnResolutionBeat, locale: Locale): string {
  const roll = beat.roll;
  if (roll?.automatic_failure || beat.automatic_failure === true) {
    return locale === 'cs' ? 'automatické selhání' : 'automatic failure';
  }
  if (!roll) return '';
  const natural = roll?.natural;
  const total = roll?.total;
  if (natural == null || total == null) return '';

  const mode = roll.second_d20 != null
    ? (roll.advantage
      ? (locale === 'cs' ? ` (druhý ${roll.second_d20}; výhoda)` : ` (other ${roll.second_d20}; advantage)`)
      : roll.disadvantage
        ? (locale === 'cs' ? ` (druhý ${roll.second_d20}; nevýhoda)` : ` (other ${roll.second_d20}; disadvantage)`)
        : (locale === 'cs' ? ` (druhý ${roll.second_d20})` : ` (other ${roll.second_d20})`))
    : '';
  const ability = displayAbilityAbbrev(String(beat.ability ?? ''), locale);
  const parts = (roll.modifier_breakdown ?? [])
    .filter(part => part.source === 'ability' || part.value !== 0)
    .map(part => {
      const signed = part.value >= 0 ? `+${part.value}` : String(part.value);
      const source = part.source === 'ability'
        ? ability
        : part.source === 'proficiency'
          ? (locale === 'cs' ? 'zdatnost' : 'proficiency')
          : part.source === 'bless'
            ? (locale === 'cs' ? 'Požehnání' : 'Bless')
            : part.source === 'monster_save'
              ? (locale === 'cs' ? 'bonus záchrany' : 'save bonus')
              : part.source;
      return `${signed} ${source}`;
    });
  if (parts.length === 0) {
    const modifier = roll.modifier >= 0 ? `+${roll.modifier}` : String(roll.modifier);
    parts.push(modifier);
  }
  return `${natural}${mode} ${parts.join(' ')} = ${total}`;
}

function shieldCastChip(beat: TurnResolutionBeat, locale: Locale): ResolutionChip {
  if (locale !== 'cs') {
    const ac = beat.ac;
    const suffix = ac != null ? ` (+${ac} AC)` : ' (+5 AC)';
    return { id: 'shield', label: `Shield cast${suffix}`, tone: 'hit' };
  }
  const ac = beat.ac;
  const label = ac != null ? `Štít seslán, OČ ${ac}` : 'Štít seslán';
  return { id: 'shield', label, tone: 'hit' };
}

/** Shared spell_effect beats reuse the chip text of the older per-spell kinds. */
function presentSpellEffect(beat: TurnResolutionBeat): TurnResolutionBeat {
  if (beat.kind !== 'spell_effect') return beat;
  if (beat.utility_effect) return { ...beat, kind: 'spell_utility' };
  if (beat.concentration_effect) return { ...beat, kind: 'spell_concentration' };
  if (typeof beat.applied === 'boolean') return { ...beat, kind: 'spell_mage_armor' };
  if (beat.sleep_pool != null || beat.asleep != null) return { ...beat, kind: 'spell_sleep' };
  if (beat.healing != null || beat.max_hp_bonus != null || beat.already_active) {
    return { ...beat, kind: 'healing' };
  }
  return beat;
}

export function beatToChips(beat: TurnResolutionBeat, locale: Locale): ResolutionChip[] {
  if (beat.kind === 'spell_effect') {
    return beatToChips(presentSpellEffect(beat), locale);
  }
  const chips: ResolutionChip[] = [];
  const kind = beat.kind;

  if (kind === 'action_denied') {
    const message = typeof beat.message === 'string' ? beat.message.trim() : '';
    const code = typeof beat.reason_code === 'string' ? beat.reason_code : 'action_denied';
    chips.push({
      id: 'denied',
      label: locale === 'cs'
        ? (message || 'Akce nebyla provedena')
        : (message || 'Action not performed'),
      tone: 'warn',
    });
    if (code === 'range_denied') {
      chips.push({
        id: 'denied-hint',
        label: locale === 'cs' ? 'Nejdřív se přibliž' : 'Move closer first',
        tone: 'warn',
      });
    }
    return chips;
  }

  if (kind === 'attack') {
    const src = attackSourceLabel(beat, locale);
    const roll = beat.attack_roll?.total;
    const ac = beat.target_ac;
    const out = outcomeLabel(beat.outcome, locale);
    if (roll != null && ac != null) {
      const item = typeof beat.item_attack_bonus === 'number' ? beat.item_attack_bonus : 0;
      const spell = typeof beat.spell_name === 'string' && beat.spell_name.trim();
      const showWeapon = item > 0 && !spell && beat.actor !== 'enemy';
      let bonusNote = '';
      if (showWeapon) {
        const modifier = beat.attack_roll?.modifier;
        const signed = typeof modifier === 'number'
          ? (modifier >= 0 ? `+${modifier}` : String(modifier))
          : '';
        bonusNote = locale === 'cs'
          ? (signed ? ` (k20 ${signed}, zbraň +${item})` : ` (zbraň +${item})`)
          : (signed ? ` (d20 ${signed}, weapon +${item})` : ` (weapon +${item})`);
      }
      const attackRoll = beat.attack_roll;
      const modeNote = attackRoll?.second_d20 != null
        ? (attackRoll.advantage
          ? (locale === 'cs'
            ? ` (druhý ${attackRoll.second_d20}; výhoda)`
            : ` (other ${attackRoll.second_d20}; advantage)`)
          : attackRoll.disadvantage
            ? (locale === 'cs'
              ? ` (druhý ${attackRoll.second_d20}; nevýhoda)`
              : ` (other ${attackRoll.second_d20}; disadvantage)`)
            : (locale === 'cs'
              ? ` (druhý ${attackRoll.second_d20})`
              : ` (other ${attackRoll.second_d20})`))
        : '';
      const rollLabel = locale === 'cs'
        ? `${src}: hod ${roll}${modeNote}${bonusNote} vs OČ ${ac} — ${out}`
        : `${src}: roll ${roll}${modeNote}${bonusNote} vs AC ${ac} — ${out}`;
      chips.push({ id: `${kind}-roll`, label: rollLabel, tone: outcomeTone(beat.outcome) });
    }
    const dmgObj = typeof beat.damage === 'object' && beat.damage !== null
      ? (beat.damage as { total?: number; applied?: number })
      : null;
    // Prefer applied (e.g. Uncanny Dodge half) over rolled total for player-facing damage.
    const dmg = dmgObj
      ? (dmgObj.applied ?? dmgObj.total)
      : typeof beat.damage === 'number'
        ? beat.damage
        : undefined;
    if (dmg != null && dmg > 0) {
      chips.push({
        id: `${kind}-dmg`,
        label: locale === 'cs' ? formatDamageCs(dmg) : `Damage ${dmg}`,
        tone: 'hit',
      });
    }
    const dueling = typeof beat.dueling_bonus === 'number' ? beat.dueling_bonus : 0;
    if (dueling > 0 && beat.actor !== 'enemy') {
      chips.push({
        id: `${kind}-dueling`,
        label: locale === 'cs' ? `Souboj (+${dueling} poškození)` : `Dueling (+${dueling} damage)`,
        tone: 'hit',
      });
    }
    const itemDamage = typeof beat.item_damage_bonus === 'number' ? beat.item_damage_bonus : 0;
    if (itemDamage > 0 && beat.actor !== 'enemy') {
      const source = typeof beat.item_damage_name === 'string' && beat.item_damage_name.trim()
        ? displayEffectSpell(beat.item_damage_name, locale)
        : (locale === 'cs' ? 'Zbraň' : 'Weapon');
      chips.push({
        id: `${kind}-item-dmg`,
        label: locale === 'cs'
          ? `${source} (+${itemDamage} poškození)`
          : `${source} (+${itemDamage} damage)`,
        tone: 'hit',
      });
    }
    const advantageSources = Array.isArray(beat.advantage_sources) ? beat.advantage_sources : [];
    if (advantageSources.includes('bell_weakness') && beat.actor !== 'enemy') {
      chips.push({
        id: `${kind}-bell-weakness`,
        label: locale === 'cs' ? 'Slabina zvonů (výhoda)' : 'Bell weakness (advantage)',
        tone: 'hit',
      });
    }
    const enemy = beat.enemy;
    if (enemy?.name) {
      const foe = displayCreature(enemy.name, locale);
      const chip = hpChip('enemy-hp', foe, enemy.hp_current, enemy.hp_max, locale);
      if (chip) chips.push(chip);
    }
    const hero = beat.hero;
    if (hero) {
      const chip = hpChip('hero-hp', locale === 'cs' ? 'Hrdina' : 'Hero', hero.hp_current, hero.hp_max, locale);
      if (chip) chips.push(chip);
    }
    return chips;
  }

  if (kind === 'damage') {
    const applied = typeof beat.damage === 'number' ? beat.damage : undefined;
    const rolled = typeof beat.damage_rolled === 'number' ? beat.damage_rolled : undefined;
    const amount = applied ?? rolled;
    if (amount != null) {
      const source = effectSourceLabel(beat, locale);
      const formula = rollFormula(beat);
      const type = damageTypeLabel(beat.damage_type, locale);
      const amountLabel = applied === 0
        ? (locale === 'cs' ? 'bez poškození' : 'no damage applied')
        : locale === 'cs'
          ? `+${amount} poškození${type ? ` (${type})` : ''}`
          : `+${amount}${type ? ` ${type}` : ''} damage`;
      const rollNote = formula ? ` (${formula})` : '';
      const varianceNote = applied != null && rolled != null && applied !== rolled
        ? (locale === 'cs' ? ` (hod ${rolled} → ${applied})` : ` (rolled ${rolled} → ${applied})`)
        : '';
      chips.push({
        id: 'bonus-damage',
        label: `${source}: ${amountLabel}${rollNote}${varianceNote}`,
        tone: applied === 0 ? 'neutral' : 'hit',
      });
    }
    const enemy = beat.enemy;
    if (enemy?.name) {
      const foe = displayCreature(enemy.name, locale);
      const chip = hpChip('enemy-hp', foe, enemy.hp_current, enemy.hp_max, locale);
      if (chip) chips.push(chip);
    }
    return chips;
  }

  if (kind === 'movement' && beat.distance_ft) {
    const from = beat.distance_ft.from;
    const to = beat.distance_ft.to;
    chips.push({
      id: 'movement',
      label: locale === 'cs'
        ? `Vzdálenost ${formatWizardSpeedFt(from, locale)} → ${formatWizardSpeedFt(to, locale)}`
        : `Distance ${from} → ${to} ft`,
      tone: 'neutral',
    });
    return chips;
  }

  if (kind === 'healing') {
    const spell = typeof beat.spell_name === 'string' && beat.spell_name.trim()
      ? displaySpell(beat.spell_name, locale)
      : '';
    if (beat.already_active === true && spell) {
      chips.push({
        id: 'healing',
        label: locale === 'cs' ? `${spell}: už tě posiluje` : `${spell}: already bolstering you`,
        tone: 'neutral',
      });
      return chips;
    }
    const maxBonus = typeof beat.max_hp_bonus === 'number' ? beat.max_hp_bonus : null;
    if (maxBonus != null && spell) {
      chips.push({
        id: 'healing',
        label: locale === 'cs' ? `${spell}: +${maxBonus} max. HP` : `${spell}: +${maxBonus} max HP`,
        tone: 'heal',
      });
      return chips;
    }
    const amount = typeof beat.healing === 'number' ? beat.healing : null;
    if (amount != null) {
      if (beat.source === 'second_wind') {
        const formula = rollFormula(beat);
        const resourceState = beat.resource_available_after === false
          ? (locale === 'cs' ? ' · vyčerpáno' : ' · spent')
          : '';
        const detail = formula ? ` (${formula})` : '';
        chips.push({
          id: 'healing',
          label: locale === 'cs'
            ? `Druhý dech: +${amount} ŽP${detail}${resourceState}`
            : `Second Wind: +${amount} HP${detail}${resourceState}`,
          tone: 'heal',
        });
        return chips;
      }
      chips.push({
        id: 'healing',
        label: spell
          ? `${spell}: +${amount} HP`
          : (locale === 'cs' ? `Léčení +${amount}` : `Healing +${amount}`),
        tone: 'heal',
      });
    }
    return chips;
  }

  if (kind === 'saving_throw') {
    const total = beat.roll?.total;
    const dc = beat.dc;
    const ability = displayAbilityAbbrev(String(beat.ability ?? ''), locale);
    const ok = beat.success;
    if (total != null && dc != null) {
      const verdict = ok
        ? (locale === 'cs' ? 'úspěch' : 'success')
        : (locale === 'cs' ? 'neúspěch' : 'failure');
      chips.push({
        id: 'save',
        label: locale === 'cs'
          ? `Záchranný hod ${ability}: ${savingThrowDetail(beat, locale) || total} vs OČ ${dc} — ${verdict}`
          : `${ability} save: ${savingThrowDetail(beat, locale) || total} vs DC ${dc} — ${verdict}`,
        tone: ok ? 'hit' : 'miss',
      });
    }
    return chips;
  }

  if (kind === 'reaction') {
    if (beat.name === 'shield') {
      if (beat.cast) {
        chips.push(shieldCastChip(beat, locale));
      } else if (beat.declined) {
        chips.push({ id: 'shield-no', label: locale === 'cs' ? 'Reakce nevyužita' : 'Reaction declined', tone: 'neutral' });
      }
    } else if (beat.name === 'uncanny_dodge') {
      if (beat.used) {
        const applied = typeof beat.damage_applied === 'number' ? beat.damage_applied : undefined;
        chips.push({
          id: 'uncanny',
          label: locale === 'cs'
            ? (applied != null ? `Neuvěřitelný úhyb — poškození ${applied}` : 'Neuvěřitelný úhyb')
            : (applied != null ? `Uncanny Dodge — ${applied} damage` : 'Uncanny Dodge'),
          tone: 'hit',
        });
      } else if (beat.declined) {
        chips.push({
          id: 'uncanny-no',
          label: locale === 'cs' ? 'Neuvěřitelný úhyb nevyužit' : 'Uncanny Dodge declined',
          tone: 'neutral',
        });
      }
    } else if (beat.name === 'opportunity_attack') {
      chips.push({
        id: 'oa',
        label: locale === 'cs' ? 'Příležitostný útok' : 'Opportunity attack',
        tone: 'warn',
      });
    }
    return chips;
  }

  if (kind === 'defend') {
    chips.push({
      id: 'defend',
      label: locale === 'cs' ? 'Obranný postoj' : 'Defensive stance',
      tone: 'neutral',
    });
    return chips;
  }

  if (kind === 'disengage') {
    chips.push({
      id: 'disengage',
      label: locale === 'cs' ? 'Odpoutání — bez útoků příležitosti' : 'Disengage — no opportunity attacks',
      tone: 'neutral',
    });
    return chips;
  }

  if (kind === 'flee') {
    const ok = beat.success;
    chips.push({
      id: 'flee',
      label: ok
        ? (locale === 'cs' ? 'Útěk — povedlo se' : 'Fled — success')
        : (locale === 'cs' ? 'Útěk — neúspěch' : 'Fled — failed'),
      tone: ok ? 'hit' : 'miss',
    });
    if (beat.roll?.total != null && beat.dc != null) {
      chips.push({
        id: 'flee-roll',
        label: locale === 'cs'
          ? `Hod ${beat.roll.total} vs OČ ${beat.dc}`
          : `Roll ${beat.roll.total} vs DC ${beat.dc}`,
        tone: 'neutral',
      });
    }
    return chips;
  }

  if (kind === 'spell_damage') {
    const spell = beat.spell_name
      ? displaySpell(beat.spell_name, locale)
      : (locale === 'cs' ? 'Kouzlo' : 'Spell');
    const dmg = typeof beat.damage === 'number' ? beat.damage : undefined;
    if (beat.subtype === 'auto_hit') {
      chips.push({
        id: 'spell-auto',
        label: locale === 'cs'
          ? `${spell}: automatický zásah${dmg != null ? `, ${spellDamageDetail(beat, dmg, locale)}` : ''}`
          : `${spell}: auto hit${dmg != null ? `, ${spellDamageDetail(beat, dmg, locale)}` : ''}`,
        tone: 'hit',
      });
    } else if (beat.subtype === 'saving_throw') {
      const ok = beat.success;
      const saveDetail = savingThrowDetail(beat, locale);
      chips.push({
        id: 'spell-save',
        label: locale === 'cs'
          ? `${spell}: záchrana ${ok ? 'úspěšná' : 'neúspěšná'}${dmg != null ? `, ${spellDamageDetail(beat, dmg, locale)}` : ''}${saveDetail ? ` (${saveDetail} vs OČ ${beat.dc})` : ''}`
          : `${spell}: save ${ok ? 'success' : 'fail'}${dmg != null ? `, ${spellDamageDetail(beat, dmg, locale)}` : ''}${saveDetail ? ` (${saveDetail} vs DC ${beat.dc})` : ''}`,
        tone: ok ? 'neutral' : 'hit',
      });
    }
    const enemy = beat.enemy;
    if (enemy?.name && enemy.hp_current != null) {
      const foe = displayCreature(enemy.name, locale);
      const chip = hpChip('enemy-hp', foe, enemy.hp_current, enemy.hp_max, locale);
      if (chip) chips.push(chip);
    }
    return chips;
  }

  if (kind === 'spell_utility') {
    const spell = beat.spell_name
      ? displaySpell(beat.spell_name, locale)
      : (locale === 'cs' ? 'Kouzlo' : 'Spell');
    const effect = typeof beat.utility_effect === 'string' ? beat.utility_effect : '';
    if (effect === 'not_modeled') {
      chips.push({
        id: 'spell-not-modeled',
        label: locale === 'cs'
          ? `${spell}: efekt zatím není implementován`
          : `${spell}: effect not yet modeled`,
        tone: 'miss',
      });
      return chips;
    }
    const label = effect === 'stabilize'
      ? (locale === 'cs' ? `${spell}: stabilní při 0 HP` : `${spell}: stable at 0 HP`)
      : effect === 'standing'
        ? (locale === 'cs'
          ? `${spell}: dokud stojíš, nic se nemění`
          : `${spell}: no effect while you are standing`)
        : effect === 'dexterity'
          ? (locale === 'cs'
            ? `${spell}: výhoda k dalšímu obratnostnímu ověření`
            : `${spell}: advantage on your next Dexterity check`)
          : (locale === 'cs'
            ? `${spell}: výhoda k dalšímu vnímání`
            : `${spell}: advantage on your next Perception check`);
    chips.push({ id: 'spell-utility', label, tone: 'hit' });
    return chips;
  }

  if (kind === 'spell_mage_armor') {
    const spell = beat.spell_name
      ? displaySpell(beat.spell_name, locale)
      : 'Mage Armor';
    const ac = typeof beat.ac === 'number' ? beat.ac : null;
    const applied = beat.applied === true;
    const label = applied && ac != null
      ? (locale === 'cs' ? `${spell}: OČ ${ac} (13 + OBR)` : `${spell}: AC ${ac} (13 + DEX)`)
      : (locale === 'cs' ? `${spell}: v brnění neúčinkuje` : `${spell}: no effect while you wear armor`);
    chips.push({ id: 'spell-mage-armor', label, tone: applied ? 'hit' : 'neutral' });
    return chips;
  }

  if (kind === 'spell_concentration') {
    const spell = beat.spell_name
      ? displaySpell(beat.spell_name, locale)
      : (locale === 'cs' ? 'Kouzlo' : 'Spell');
    const bonus = typeof beat.bonus === 'number' ? beat.bonus : 0;
    const effect = typeof beat.concentration_effect === 'string' ? beat.concentration_effect : '';
    const ac = typeof beat.ac === 'number' ? beat.ac : null;
    let label: string;
    if (effect === 'bless') {
      label = locale === 'cs'
        ? `${spell}: +${bonus} k útokům a záchranám`
        : `${spell}: +${bonus} to attacks and saving throws`;
    } else if (effect === 'guidance') {
      label = locale === 'cs'
        ? `${spell}: +${bonus} k dalšímu ověření`
        : `${spell}: +${bonus} on your next check`;
    } else if (effect === 'shield_of_faith') {
      label = ac != null
        ? (locale === 'cs' ? `${spell}: +2 OČ (OČ ${ac})` : `${spell}: +2 AC (AC ${ac})`)
        : (locale === 'cs' ? `${spell}: +2 OČ` : `${spell}: +2 AC`);
    } else {
      label = locale === 'cs'
        ? `${spell}: soustředění držíš`
        : `${spell}: you are concentrating`;
    }
    chips.push({ id: 'spell-concentration', label, tone: 'hit' });
    return chips;
  }

  if (kind === 'spell_sleep') {
    const spell = beat.spell_name
      ? displaySpell(beat.spell_name, locale)
      : (locale === 'cs' ? 'Kouzlo' : 'Spell');
    const foeName = beat.enemy?.name ? displayCreature(beat.enemy.name, locale) : '';
    const foe = foeName || (locale === 'cs' ? 'nepřítel' : 'the enemy');
    const pool = typeof beat.sleep_pool === 'number' ? beat.sleep_pool : 0;
    const asleep = beat.asleep === true;
    chips.push({
      id: 'spell-sleep',
      label: asleep
        ? (locale === 'cs'
          ? `${spell}: ${foe} usíná (zásoba ${pool} HP)`
          : `${spell}: ${foe} falls asleep (${pool} HP pool)`)
        : (locale === 'cs'
          ? `${spell}: zásoba ${pool} HP nestačí na ${foe}`
          : `${spell}: ${pool} HP pool is not enough for ${foe}`),
      tone: asleep ? 'hit' : 'neutral',
    });
    return chips;
  }

  return chips;
}

export function chipsFromResolution(
  resolution: TurnResolution | null | undefined,
  locale: Locale,
): ResolutionChip[] {
  if (!resolution?.beats?.length) return [];
  const chips: ResolutionChip[] = [];
  resolution.beats.forEach((beat, index) => {
    beatToChips(beat, locale).forEach(chip => {
      chips.push({ ...chip, id: `${index}-${chip.id}` });
    });
  });
  return chips;
}

export function suggestNextCombatAction(
  character: Character,
  locale: Locale,
  t: (key: string) => string,
  spells: Spell[] = [],
): string | null {
  return buildTacticalCombatHint(character, locale, t, spells)?.summary ?? null;
}

export function attackResolutionUsesSpellName(
  beat: TurnResolutionBeat,
): boolean {
  return Boolean(beat.spell_name) && beat.kind === 'attack';
}

export function foeDisplayName(name: string, locale: Locale): string {
  return displayCreature(name, locale);
}
