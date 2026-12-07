import { describe, expect, it } from 'vitest';
import { formatWizardSpeedFt } from '../character/wizardDisplay';
import {
  attackResolutionUsesSpellName,
  beatToChips,
  chipsFromResolution,
} from './combatResolution';
import type { TurnResolution, TurnResolutionBeat } from '../types';

describe('AC16-4 resolution chips', () => {
  it('builds attack chips from structured beats only', () => {
    const resolution: TurnResolution = {
      beats: [
        {
          kind: 'attack',
          actor: 'hero',
          attack_roll: { natural: 15, modifier: 5, total: 20 },
          target_ac: 13,
          outcome: 'hit',
          weapon: 'longsword',
          damage: { total: 8 },
        },
      ],
    };
    const chips = chipsFromResolution(resolution, 'cs');
    expect(chips.some(c => c.label.includes('dlouhý meč'))).toBe(true);
    expect(chips.some(c => c.label.includes('zásah'))).toBe(true);
    expect(chips.some(c => c.label.includes('poškození 8'))).toBe(true);
  });

  it('names the Magic Weapon bonus on the fight chip', () => {
    const beat: TurnResolutionBeat = {
      kind: 'attack',
      actor: 'hero',
      weapon: 'shortsword',
      attack_roll: { natural: 14, modifier: 6, total: 20 },
      target_ac: 13,
      outcome: 'hit',
      item_attack_bonus: 1,
      damage: { total: 7 },
    };
    expect(beatToChips(beat, 'en')[0]?.label).toContain('(d20 +6, weapon +1)');
    expect(beatToChips(beat, 'cs')[0]?.label).toContain('(k20 +6, zbraň +1)');
    const plain = beatToChips({ ...beat, item_attack_bonus: 0 }, 'en')[0]?.label ?? '';
    expect(plain).not.toContain('weapon +');
  });

  it('shows Fire Bolt as spell attack label, not a weapon', () => {
    const beat: TurnResolutionBeat = {
      kind: 'attack',
      spell_name: 'Fire Bolt',
      attack_roll: { total: 14, modifier: 5, natural: 9 },
      target_ac: 13,
      outcome: 'hit',
      damage: { total: 6 },
    };
    expect(attackResolutionUsesSpellName(beat)).toBe(true);
    const chips = beatToChips(beat, 'cs');
    expect(chips[0]?.label.startsWith('Ohnivý paprsek:')).toBe(true);
    expect(chips[0]?.label).not.toMatch(/longsword|zbraň/i);
  });

  it('names Spare the Dying when it stabilizes and when it does nothing', () => {
    const stable = beatToChips({
      kind: 'spell_utility',
      spell_name: 'Spare the Dying',
      utility_effect: 'stabilize',
    }, 'en');
    expect(stable[0]?.label).toBe('Spare the Dying: stable at 0 HP');
    const standing = beatToChips({
      kind: 'spell_utility',
      spell_name: 'Spare the Dying',
      utility_effect: 'standing',
    }, 'en');
    expect(standing[0]?.label).toBe('Spare the Dying: no effect while you are standing');
  });

  it('names Light and Mage Hand on the turn outcome', () => {
    const light = beatToChips({
      kind: 'spell_utility',
      spell_name: 'Light',
      utility_effect: 'perception',
    }, 'en');
    expect(light[0]?.label).toBe('Light: advantage on your next Perception check');
    const hand = beatToChips({
      kind: 'spell_utility',
      spell_name: 'Mage Hand',
      utility_effect: 'dexterity',
    }, 'en');
    expect(hand[0]?.label).toBe('Mage Hand: advantage on your next Dexterity check');
  });

  it('names Aid max HP and a second cast that changes nothing', () => {
    const aid = beatToChips({
      kind: 'healing',
      spell_name: 'Aid',
      healing: 5,
      max_hp_bonus: 5,
    }, 'en');
    expect(aid[0]?.label).toBe('Aid: +5 max HP');
    const again = beatToChips({
      kind: 'healing',
      spell_name: 'Aid',
      healing: 0,
      already_active: true,
    }, 'en');
    expect(again[0]?.label).toBe('Aid: already bolstering you');
    const czech = beatToChips({
      kind: 'healing',
      spell_name: 'Aid',
      healing: 5,
      max_hp_bonus: 5,
    }, 'cs');
    expect(czech[0]?.label).toBe('Aid: +5 max. HP');
  });

  it('names Cure Wounds healing and leaves a potion line unnamed', () => {
    const cure = beatToChips({
      kind: 'healing',
      spell_name: 'Cure Wounds',
      healing: 7,
    }, 'en');
    expect(cure[0]?.label).toBe('Cure Wounds: +7 HP');
    const potion = beatToChips({ kind: 'healing', healing: 4 }, 'en');
    expect(potion[0]?.label).toBe('Healing +4');
  });

  it('names Mage Armor AC on the turn outcome', () => {
    const on = beatToChips({
      kind: 'spell_mage_armor',
      spell_name: 'Mage Armor',
      applied: true,
      ac: 15,
    }, 'en');
    expect(on[0]?.label).toBe('Mage Armor: AC 15 (13 + DEX)');
    const blocked = beatToChips({
      kind: 'spell_mage_armor',
      spell_name: 'Mage Armor',
      applied: false,
      ac: 16,
    }, 'en');
    expect(blocked[0]?.label).toBe('Mage Armor: no effect while you wear armor');
  });

  it('names Bless and Shield of Faith on the turn outcome', () => {
    const bless = beatToChips({
      kind: 'spell_concentration',
      spell_name: 'Bless',
      concentration_effect: 'bless',
      bonus: 3,
    }, 'en');
    expect(bless[0]?.label).toBe('Bless: +3 to attacks and saving throws');
    const faith = beatToChips({
      kind: 'spell_concentration',
      spell_name: 'Shield of Faith',
      concentration_effect: 'shield_of_faith',
      ac: 18,
    }, 'en');
    expect(faith[0]?.label).toBe('Shield of Faith: +2 AC (AC 18)');
  });

  it('names a Sleep pool on the turn outcome', () => {
    const asleep = beatToChips({
      kind: 'spell_sleep',
      spell_name: 'Sleep',
      sleep_pool: 18,
      asleep: true,
      enemy: { name: 'Kobold skirmisher', hp_current: 5, hp_max: 5 },
    }, 'en');
    expect(asleep[0]?.label).toBe('Sleep: Kobold skirmisher falls asleep (18 HP pool)');
    const short = beatToChips({
      kind: 'spell_sleep',
      spell_name: 'Sleep',
      sleep_pool: 6,
      asleep: false,
      enemy: { name: 'Goblin scout', hp_current: 7, hp_max: 7 },
    }, 'en');
    expect(short[0]?.label).toBe('Sleep: 6 HP pool is not enough for Goblin scout');
  });

  it('includes movement and shield reaction chips', () => {
    const resolution: TurnResolution = {
      beats: [
        { kind: 'movement', distance_ft: { from: 15, to: 5 } },
        { kind: 'reaction', name: 'shield', cast: true, ac: 19 },
      ],
    };
    const chips = chipsFromResolution(resolution, 'cs');
    const moveLabel = `${formatWizardSpeedFt(15, 'cs')} → ${formatWizardSpeedFt(5, 'cs')}`;
    expect(chips.some(c => c.label.includes(moveLabel))).toBe(true);
    expect(chips.some(c => c.label.includes('Štít seslán, OČ 19'))).toBe(true);
  });

  it('names Dueling on a fighter melee hit beat', () => {
    const chips = beatToChips({
      kind: 'attack',
      actor: 'hero',
      weapon: 'shortsword',
      attack_roll: { natural: 15, modifier: 5, total: 20 },
      target_ac: 13,
      outcome: 'hit',
      damage: { total: 9, dice: '1d6' },
      dueling_bonus: 2,
      enemy: { name: 'Shadow', hp_current: 7, hp_max: 16 },
    }, 'en');
    expect(chips.some(c => c.id === 'attack-dueling' && c.label === 'Dueling (+2 damage)')).toBe(true);
    const cs = beatToChips({
      kind: 'attack',
      actor: 'hero',
      weapon: 'shortsword',
      attack_roll: { natural: 15, modifier: 5, total: 20 },
      target_ac: 13,
      outcome: 'hit',
      damage: { total: 9, dice: '1d6' },
      dueling_bonus: 2,
    }, 'cs');
    expect(cs.some(c => c.label === 'Souboj (+2 poškození)')).toBe(true);
  });

  it('shows Uncanny Dodge applied damage, not the unhalved roll', () => {
    const beat: TurnResolutionBeat = {
      kind: 'attack',
      actor: 'enemy',
      attack_roll: { natural: 18, modifier: 4, total: 22 },
      target_ac: 14,
      outcome: 'hit',
      damage: { total: 7, applied: 3, dice: '1d8' },
    };
    const chips = beatToChips(beat, 'cs');
    expect(chips.some(c => c.label === 'poškození 3')).toBe(true);
    expect(chips.some(c => c.label === 'poškození 7')).toBe(false);

    const reaction: TurnResolutionBeat = {
      kind: 'reaction',
      name: 'uncanny_dodge',
      used: true,
      damage_rolled: 7,
      damage_applied: 3,
    };
    expect(beatToChips(reaction, 'cs')[0]?.label).toContain('Neuvěřitelný úhyb');
    expect(beatToChips(reaction, 'cs')[0]?.label).toContain('3');
  });

  it('renders the shared spell_effect beat with the same labels', () => {
    const cases: Array<{ beat: TurnResolutionBeat; label: string }> = [
      {
        beat: { kind: 'spell_effect', spell_name: 'Spare the Dying', utility_effect: 'stabilize' },
        label: 'Spare the Dying: stable at 0 HP',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Spare the Dying', utility_effect: 'standing' },
        label: 'Spare the Dying: no effect while you are standing',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Light', utility_effect: 'perception' },
        label: 'Light: advantage on your next Perception check',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Mage Hand', utility_effect: 'dexterity' },
        label: 'Mage Hand: advantage on your next Dexterity check',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Aid', healing: 5, max_hp_bonus: 5 },
        label: 'Aid: +5 max HP',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Aid', healing: 0, already_active: true },
        label: 'Aid: already bolstering you',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Cure Wounds', healing: 7 },
        label: 'Cure Wounds: +7 HP',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Mage Armor', applied: true, ac: 15 },
        label: 'Mage Armor: AC 15 (13 + DEX)',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Mage Armor', applied: false, ac: 16 },
        label: 'Mage Armor: no effect while you wear armor',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Bless', concentration_effect: 'bless', bonus: 3 },
        label: 'Bless: +3 to attacks and saving throws',
      },
      {
        beat: {
          kind: 'spell_effect',
          spell_name: 'Shield of Faith',
          concentration_effect: 'shield_of_faith',
          ac: 18,
        },
        label: 'Shield of Faith: +2 AC (AC 18)',
      },
      {
        beat: {
          kind: 'spell_effect',
          spell_name: 'Sleep',
          sleep_pool: 18,
          asleep: true,
          enemy: { name: 'Kobold skirmisher', hp_current: 5, hp_max: 5 },
        },
        label: 'Sleep: Kobold skirmisher falls asleep (18 HP pool)',
      },
      {
        beat: {
          kind: 'spell_effect',
          spell_name: 'Sleep',
          sleep_pool: 6,
          asleep: false,
          enemy: { name: 'Goblin scout', hp_current: 7, hp_max: 7 },
        },
        label: 'Sleep: 6 HP pool is not enough for Goblin scout',
      },
      {
        beat: { kind: 'spell_effect', spell_name: 'Detect Magic', utility_effect: 'not_modeled' },
        label: 'Detect Magic: effect not yet modeled',
      },
    ];
    for (const row of cases) {
      expect(beatToChips(row.beat, 'en')[0]?.label).toBe(row.label);
    }
    expect(beatToChips({ kind: 'healing', healing: 4 }, 'en')[0]?.label).toBe('Healing +4');
  });

  it('shows doubled spell damage as vulnerability, not a flat total', () => {
    const beat: TurnResolutionBeat = {
      kind: 'spell_damage',
      subtype: 'saving_throw',
      spell_name: 'Sacred Flame',
      success: false,
      damage: 8,
      damage_rolled: 4,
      vulnerability: 'radiant',
    };
    const chips = beatToChips(beat, 'en');
    expect(chips.some(c => c.label === 'Sacred Flame: save fail, vulnerable to radiant (4 → 8)')).toBe(true);
  });
});