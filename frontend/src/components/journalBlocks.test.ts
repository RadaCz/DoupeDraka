import { describe, expect, it } from 'vitest';
import { attackRollLine, blocksFromResolution, splitJournalResult, splitNarrationAndFacts } from './journalBlocks';

describe('journalBlocks', () => {
  it('keeps dialogue separate from recalled facts through streaming, translation and reload', () => {
    const roles = ['memory', 'reply', 'reply'] as const;
    const lines = 'Starší rozhodnutí.\nTeď jdi na trh.\nLéčení +2.';
    const turn = { narration: '', facts: 'Teď jdi na trh.\nLéčení +2.', memories: 'Starší rozhodnutí.' };
    expect(splitNarrationAndFacts(lines, [...roles])).toEqual(turn);
    const prose = 'První odstavec.\n\nDruhý odstavec.';
    expect(splitNarrationAndFacts(prose + '\n\n' + lines, [...roles])).toEqual({ ...turn, narration: prose });
    expect(splitNarrationAndFacts('Ask again.\nAsk again.', ['reply', 'memory']))
      .toEqual({ narration: '', facts: 'Ask again.', memories: 'Ask again.' });
    const legacy = 'The shrine falls quiet.\n\nOne.\nTwo.';
    expect(splitNarrationAndFacts(legacy, [...roles])).toEqual(splitNarrationAndFacts(legacy));
  });

  it('shows the d20 modifier and a Magic Weapon +1 on the attack line', () => {
    const line = attackRollLine({
      attack_roll: { total: 22, modifier: 6 },
      target_ac: 12,
      item_attack_bonus: 1,
    }, 'en');
    expect(line).toBe('Attack roll: 22 (d20 +6, weapon +1) vs AC 12');
    const blocks = blocksFromResolution({
      beats: [{
        kind: 'attack',
        attack_roll: { natural: 16, modifier: 6, total: 22 },
        target_ac: 12,
        outcome: 'hit',
        item_attack_bonus: 1,
        item_damage_bonus: 1,
        item_damage_name: 'Magic Weapon',
        damage: { total: 9, dice: '1d6' },
      }],
    }, 'en');
    expect(blocks[0]?.text).toContain('(d20 +6, weapon +1)');
    expect(blocks[0]?.text).toContain('hit');
    expect(blocks[0]?.text).toContain('Damage 9');
    expect(blocks[0]?.text).toContain('Magic Weapon (+1 damage)');
  });

  it('uses shared effect beats to show named damage and resource-backed healing in the journal', () => {
    const blocks = blocksFromResolution({
      beats: [
        {
          kind: 'damage',
          source: 'sneak_attack',
          damage: 4,
          damage_rolled: 4,
          roll: { dice: '1d6', modifier: 0, total: 4 },
        },
        {
          kind: 'healing',
          source: 'second_wind',
          healing: 8,
          roll: { dice: '1d10', modifier: 3, total: 8 },
          resource_id: 'second_wind',
          resource_available_after: false,
        },
      ],
    }, 'en');
    expect(blocks.map(block => block.text)).toContain('Sneak Attack: +4 damage (1d6)');
    expect(blocks.map(block => block.text)).toContain('Second Wind: +8 HP (1d10+3) · spent');
  });

  it('shows saving throw resolution and its resolved modifier in the journal', () => {
    const blocks = blocksFromResolution({
      beats: [{
        kind: 'saving_throw',
        ability: 'wisdom',
        dc: 20,
        success: true,
        source: 'spell',
        source_id: 'test_bless',
        roll: {
          natural: 16,
          second_d20: 8,
          modifier: 6,
          total: 22,
          advantage: true,
          modifier_breakdown: [
            { source: 'ability', value: 2 },
            { source: 'proficiency', value: 2 },
            { source: 'bless', value: 2 },
          ],
        },
      }],
    }, 'en');

    expect(blocks).toHaveLength(1);
    expect(blocks[0]?.text).toContain('16 (other 8; advantage) +2 wisdom +2 proficiency +2 Bless = 22 vs DC 20');
  });

  it('matches the combat panel save label for disadvantage without Bless', () => {
    const beat = {
      kind: 'saving_throw' as const,
      ability: 'dexterity',
      dc: 12,
      success: false,
      roll: {
        natural: 4,
        second_d20: 17,
        modifier: 3,
        total: 7,
        disadvantage: true,
        modifier_breakdown: [{ source: 'ability', value: 3 }],
      },
    };
    const blocks = blocksFromResolution({ beats: [beat] }, 'en');
    expect(blocks[0]?.text).toBe(
      'dexterity save: 4 (other 17; disadvantage) +3 dexterity = 7 vs DC 12 — failure',
    );
  });

  it('shows the d20 modifier when the weapon has no enchantment', () => {
    expect(attackRollLine({
      attack_roll: { total: 17, modifier: 5 },
      target_ac: 12,
    }, 'en')).toBe('Attack roll: 17 (d20 +5) vs AC 12');
  });

  it('splits narrator prose from engine facts', () => {
    const result = 'The corridor yawns ahead.\n\nAttack roll: 18 vs AC 14 — hit.\nSkeleton takes 6 damage.';
    const parts = splitNarrationAndFacts(result);
    expect(parts.narration).toBe('The corridor yawns ahead.');
    expect(parts.facts).toContain('Attack roll');
  });

  it('localizes Czech mechanic lines', () => {
    const blocks = splitJournalResult(
      'Scéna.\n\nDexterity check: 14 vs DC 12 — success.',
      'cs',
    );
    const mechanic = blocks.find(block => block.kind === 'mechanic');
    expect(mechanic?.text).toContain('obratnosti');
    expect(mechanic?.text).toContain('úspěch');
  });

  it('localizes engine attack-with-weapon lines in CS', () => {
    const blocks = splitJournalResult(
      'Steel rings.\n\nAttack with shortsword: 18 (d20+5) vs AC 13 — hit.',
      'cs',
    );
    const mechanic = blocks.find(block => block.kind === 'mechanic');
    expect(mechanic?.text).toMatch(/krátkým mečem/i);
    expect(mechanic?.text).toContain('18');
    expect(mechanic?.text).toMatch(/zásah/i);
  });

  it('localizes exploration prose lines in CS facts', () => {
    const blocks = splitJournalResult(
      'Narrace.\n\nYou explore the area but find no immediate threat.\n\nExploration roll: 5 on a six-sided die.',
      'cs',
    );
    const explorationProse = blocks.find(
      block => block.kind === 'prose' && block.text.includes('hrozbu'),
    );
    expect(explorationProse).toBeTruthy();
    expect(blocks.some(block => block.kind === 'mechanic' && block.text.startsWith('Průzkum:'))).toBe(true);
  });

  it('does not reintroduce unknown English narration in the Czech journal', () => {
    const knownCaldusLine =
      "Caldus glances at the damp prints you tracked from the flooded corridor — Mara's lantern already marked that same trail under these doors.";
    const unknownCaldusLine =
      'He somehow already sees you mapped a floor in vaulted bells. Spend that echo inside on your first strike.';
    const result = splitJournalResult(`${knownCaldusLine}\n\n${unknownCaldusLine}`, 'cs');
    const visibleText = result.map(block => block.text).join('\n');

    expect(visibleText).toContain('Caldus se podívá na mokré stopy');
    expect(visibleText).not.toMatch(/He somehow|Spend that echo/i);
  });

  it('preserves Czech prose and English narration in their own locales', () => {
    const czech = 'Caldus přikývne a ukáže k řece.';
    const english = 'Caldus nods and points toward the river.';

    expect(splitJournalResult(czech, 'cs').map(block => block.text)).toContain(czech);
    expect(splitJournalResult(english, 'en').map(block => block.text)).toContain(english);
  });

  it('labels quest and mechanic lines in the facts block', () => {
    const blocks = splitJournalResult(
      'Caldus nods grimly.\n\nYou accept the quest to recover the shrine bell.\n\nAttack roll: 12 vs AC 10 — hit.',
      'en',
    );
    expect(blocks.some(block => block.kind === 'quest')).toBe(true);
    expect(blocks.some(block => block.kind === 'mechanic')).toBe(true);
  });
});
