import { fireEvent, render, screen, within } from '@testing-library/react';
import type { ReactNode } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import type { Character, Spell } from '../types';
import { equipBlockReason, isEquippableGear } from '../game/equipmentRules';
import { inventoryItemMeta } from '../game/inventoryCatalog';
import { CharacterInventoryPanel } from './CharacterInventoryPanel';
import {
  buildCombatActionDeck,
  buildReactionCombatActions,
} from '../combat/combatActions';
import { sneakAttackCombatStatus } from '../combat/combatSneakAttack';
import { resolveMarketShopChips } from '../game/gameActions';

const t = (s: string) => s;
const spells: Spell[] = [];

/** Mirrors app/engine/equipment.INVENTORY_GEAR weapon rows (Ch1 equip contract). */
const INVENTORY_GEAR_WEAPON_LABELS = [
  'shortsword +1',
  'shortsword',
  'scimitar',
  'longsword',
  'rapier',
  'mace',
  'dagger',
  'longbow',
  'shortbow',
  'light crossbow',
  'heavy crossbow',
  'javelin',
  'spear',
  'handaxe',
  'quarterstaff',
] as const;

/** First MVP-four class that should wield each weapon per SRD training (display + engine parity). */
const PROFICIENT_CLASS_BY_WEAPON_LABEL: Record<(typeof INVENTORY_GEAR_WEAPON_LABELS)[number], Character['character_class']> = {
  'shortsword +1': 'fighter',
  shortsword: 'fighter',
  scimitar: 'fighter',
  longsword: 'fighter',
  rapier: 'rogue',
  mace: 'cleric',
  dagger: 'wizard',
  longbow: 'fighter',
  shortbow: 'fighter',
  'light crossbow': 'wizard',
  'heavy crossbow': 'fighter',
  javelin: 'fighter',
  spear: 'cleric',
  handaxe: 'fighter',
  quarterstaff: 'wizard',
};

const CH1_INVENTORY_AUDIT_LABELS = [
  ...INVENTORY_GEAR_WEAPON_LABELS,
  'healing potion',
  'leather armor',
  'chain mail',
  'shield',
  '20 arrows',
  "traveler's clothes",
  'Shrine bell',
  'Shrine goods ledger',
  'Echo shard',
];

function escapeRegex(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function baseCharacter(overrides: Partial<Character> = {}): Character {
  return {
    id: '1',
    name: 'Gate',
    race: 'human',
    character_class: 'fighter',
    level: 1,
    abilities: { strength: 16, dexterity: 14, constitution: 14, intelligence: 10, wisdom: 12, charisma: 10 },
    hp: 10,
    max_hp: 12,
    armor_class: 14,
    mana: 0,
    max_mana: 0,
    xp: 0,
    gold: 30,
    inventory: [],
    item_instances: [],
    location: 'The Goblin Market',
    in_combat: false,
    spell_slots: {},
    max_spell_slots: {},
    known_spells: [],
    prepared_spells: [],
    spellcasting_ability: 'int',
    difficulty: 'normal',
    tone: 'balanced',
    humor: 'rare',
    verbose: false,
    ...overrides,
  };
}

function wrap(ui: ReactNode) {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

describe('inventory combat contract — UI equip rules vs engine gear', () => {
  it.each(INVENTORY_GEAR_WEAPON_LABELS)(
    'proficient class can wield %s in sheet equip rules',
    label => {
      const characterClass = PROFICIENT_CLASS_BY_WEAPON_LABEL[label];
      const hero = baseCharacter({ character_class: characterClass });
      expect(isEquippableGear(label)).toBe(true);
      expect(equipBlockReason(hero, label)).toBeNull();
    },
  );
});

describe('inventory combat contract — class combat controls', () => {
  const combatEnemy = { name: 'Goblin scout', hp: 6, max_hp: 7, armor_class: 13 };

  it('fighter Second Wind and Action Surge appear when ready', () => {
    const deck = buildCombatActionDeck(
      {
        ...baseCharacter({ level: 3, in_combat: true, combat_turn: 'player' }),
        second_wind_available: true,
        action_surge_available: true,
        combat_flags: { action_used: true, bonus_action_used: false },
        combatant: combatEnemy,
      },
      spells,
      t,
    );
    expect(deck.classPowerActions.some(a => a.id === 'second_wind' && a.action === 'second wind')).toBe(true);
    expect(deck.classPowerActions.some(a => a.id === 'action_surge' && a.action === 'action surge')).toBe(true);
  });

  it('cleric Turn/Destroy Undead appears versus undead with Channel Divinity', () => {
    const deck = buildCombatActionDeck(
      {
        ...baseCharacter({
          character_class: 'cleric',
          level: 5,
          in_combat: true,
          combat_turn: 'player',
        }),
        channel_divinity_available: true,
        destroy_undead_available: true,
        combatant: { name: 'Skeleton', hp: 10, max_hp: 13, armor_class: 13 },
      },
      spells,
      t,
    );
    const turn = deck.classPowerActions.find(a => a.id === 'turn_undead');
    expect(turn?.label).toBe('Destroy Undead');
    expect(turn?.action).toBe('turn undead');
  });

  it('rogue Cunning Action dash/hide and Sneak Attack chrome in combat', () => {
    const rogue = baseCharacter({
      character_class: 'rogue',
      level: 3,
      in_combat: true,
      combat_turn: 'player',
      combatant: combatEnemy,
    });
    const deck = buildCombatActionDeck(rogue, spells, t);
    expect(deck.classPowerActions.some(a => a.id === 'cunning_dash' && a.action === 'dash')).toBe(true);
    expect(deck.classPowerActions.some(a => a.id === 'hide' && a.action === 'hide')).toBe(true);
    expect(sneakAttackCombatStatus(rogue, t)?.label).toMatch(/Sneak Attack/i);
  });

  it('rogue Uncanny Dodge appears in reaction window at level 5+', () => {
    const reactions = buildReactionCombatActions(
      {
        ...baseCharacter({
          character_class: 'rogue',
          level: 5,
          in_combat: true,
          combat_turn: 'reaction',
        }),
        uncanny_dodge_available: true,
        combat_reaction_pending: { kind: 'uncanny_dodge_vs_attack' },
      },
      t,
    );
    expect(reactions.some(a => a.id === 'uncanny_dodge' && a.action === 'uncanny dodge')).toBe(true);
  });
});

describe('inventory combat contract — Nib sell policy', () => {
  it('fails until ownable gear beyond potions is sellable at market', () => {
    const hero = baseCharacter({
      inventory: ['longsword', 'chain mail', 'healing potion'],
      location: 'The Goblin Market',
    });
    const chipActions = resolveMarketShopChips(hero, t).map(c => c.action);
    expect(chipActions).toContain('sell healing potion');
    expect(chipActions.some(a => /sell longsword/i.test(a))).toBe(true);
    expect(chipActions.some(a => /sell chain mail/i.test(a))).toBe(true);
  });
});

describe('inventory combat contract — CharacterInventoryPanel action audit', () => {
  it.each(CH1_INVENTORY_AUDIT_LABELS)('primary buttons for %s fire actions or are disabled with reason', label => {
    const onAction = vi.fn();
    const hero = baseCharacter({
      character_class: PROFICIENT_CLASS_BY_WEAPON_LABEL[label as keyof typeof PROFICIENT_CLASS_BY_WEAPON_LABEL]
        ?? 'fighter',
      inventory: [label],
      hp: 6,
    });
    const labelPattern = new RegExp(escapeRegex(label), 'i');
    wrap(<CharacterInventoryPanel character={hero} onInventoryAction={onAction} />);
    expect(inventoryItemMeta(label).descriptionKey).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: labelPattern }));
    const dialog = screen.getByRole('dialog');
    const buttons = within(dialog).getAllByRole('button').filter(btn => !/^close$/i.test(btn.textContent ?? ''));
    for (const btn of buttons) {
      if (btn.hasAttribute('disabled') || (btn as HTMLButtonElement).disabled) {
        const reason = btn.getAttribute('title') ?? within(dialog).queryByRole('note')?.textContent;
        expect(reason?.trim().length ?? 0).toBeGreaterThan(0);
        continue;
      }
      fireEvent.click(btn);
      if (onAction.mock.calls.length) {
        const lastCall = onAction.mock.calls[onAction.mock.calls.length - 1];
        expect(lastCall?.[0]?.trim().length ?? 0).toBeGreaterThan(0);
      }
    }
  });
});