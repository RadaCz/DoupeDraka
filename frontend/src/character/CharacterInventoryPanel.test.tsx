import { cleanup, fireEvent, render, screen, type RenderResult } from '@testing-library/react';
import type { ReactNode } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { LocaleProvider } from '../i18n';
import { CharacterInventoryPanel } from './CharacterInventoryPanel';
import type { Character } from '../types';

const base: Character = {
  id: '1',
  name: 'Rada',
  race: 'human',
  character_class: 'fighter',
  level: 1,
  abilities: {},
  hp: 8,
  max_hp: 12,
  armor_class: 14,
  mana: 0,
  max_mana: 0,
  xp: 0,
  gold: 0,
  inventory: ['Longsword', 'Longbow'],
  item_instances: [
    { instance_id: '1', definition_id: 'longsword', name: 'Longsword', equipped: false, attack_bonus: 0 },
  ],
  location: 'Cellar',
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
};

function wrap(ui: ReactNode): RenderResult {
  return render(<LocaleProvider>{ui}</LocaleProvider>);
}

describe('CharacterInventoryPanel', () => {
  it('shows fantasy pack chrome and offers equip for wieldable weapons', () => {
    const onAction = vi.fn();
    wrap(<CharacterInventoryPanel character={base} onInventoryAction={onAction} />);
    expect(screen.getByTestId('inventory-fantasy-pack')).toBeInTheDocument();
    expect(screen.getByText(/YOUR PACK|TVŮJ BATOH/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Longsword/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Equip$/i }));
    expect(onAction).toHaveBeenCalledWith('equip Longsword');
  });

  it('dismantles a spare dagger from the pack and hides the button on the only weapon', () => {
    const onAction = vi.fn();
    const wielding = {
      ...base,
      inventory: ['shortsword', 'dagger'],
      item_instances: [
        { instance_id: '1', definition_id: 'shortsword', name: 'shortsword', equipped_slot: 'weapon' as const, equipped: true, attack_bonus: 0 },
        { instance_id: '2', definition_id: 'dagger', name: 'dagger', equipped: false, attack_bonus: 0 },
      ],
    };
    wrap(<CharacterInventoryPanel character={wielding} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /dagger/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Dismantle$|^Rozebrat$/i }));
    expect(onAction).toHaveBeenCalledWith('dismantle the dagger');

    const only = {
      ...base,
      inventory: ['shortsword'],
      item_instances: [
        { instance_id: '1', definition_id: 'shortsword', name: 'shortsword', equipped: false, attack_bonus: 0 },
      ],
    };
    wrap(<CharacterInventoryPanel character={only} onInventoryAction={onAction} />);
    fireEvent.click(screen.getAllByRole('button', { name: /shortsword/i })[0]);
    expect(screen.queryByRole('button', { name: /^Dismantle$|^Rozebrat$/i })).not.toBeInTheDocument();
  });

  it('fuses five white shards from the pack and hides the button when short', () => {
    const onAction = vi.fn();
    const ready = {
      ...base,
      inventory: ['White shard', 'White shard', 'White shard', 'White shard', 'White shard'],
    };
    wrap(<CharacterInventoryPanel character={ready} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /White shard/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Fuse white shards$|^Složit bílé střepy$/i }));
    expect(onAction).toHaveBeenCalledWith('fuse the white shards');

    const short = { ...base, inventory: ['White shard', 'White shard', 'White shard', 'White shard'] };
    wrap(<CharacterInventoryPanel character={short} onInventoryAction={onAction} />);
    const shardCards = screen.getAllByRole('button', { name: /White shard/i });
    fireEvent.click(shardCards[shardCards.length - 1]);
    expect(screen.queryByRole('button', { name: /^Fuse white shards$|^Složit bílé střepy$/i })).not.toBeInTheDocument();
  });

  it('imbues a worn shortsword from the pack when a green shard and spark residue are carried', () => {
    const onAction = vi.fn();
    const ready = {
      ...base,
      inventory: ['shortsword', 'Green shard', 'spark residue'],
      item_instances: [
        { instance_id: '1', definition_id: 'shortsword', name: 'shortsword', equipped_slot: 'weapon' as const, equipped: true, attack_bonus: 0 },
      ],
    };
    wrap(<CharacterInventoryPanel character={ready} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /shortsword/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Imbue magic weapon$|^Očarovat magickou zbraň$/i }));
    expect(onAction).toHaveBeenCalledWith('imbue the shortsword with magic weapon');

    const missingSpark = {
      ...ready,
      inventory: ['shortsword', 'Green shard'],
    };
    wrap(<CharacterInventoryPanel character={missingSpark} onInventoryAction={onAction} />);
    const swordCards = screen.getAllByRole('button', { name: /shortsword/i });
    fireEvent.click(swordCards[swordCards.length - 1]);
    expect(screen.queryByRole('button', { name: /^Imbue magic weapon$|^Očarovat magickou zbraň$/i })).not.toBeInTheDocument();

    const hidden = [
      { ...ready, inventory: ['shortsword', 'spark residue'] },
      { ...ready, in_combat: true },
      {
        ...ready,
        item_instances: [
          {
            instance_id: '1',
            definition_id: 'shortsword',
            name: 'shortsword',
            equipped_slot: 'weapon' as const,
            equipped: true,
            attack_bonus: 1,
            enchantment: { spell: 'magic weapon', attack_bonus: 1 },
          },
        ],
      },
      {
        ...ready,
        item_instances: [
          {
            instance_id: '1',
            definition_id: 'shortsword',
            name: 'shortsword',
            equipped_slot: 'weapon' as const,
            equipped: true,
            attack_bonus: 0,
            crafted_from_green: true,
          },
        ],
      },
    ];
    for (const character of hidden) {
      cleanup();
      wrap(<CharacterInventoryPanel character={character} onInventoryAction={onAction} />);
      fireEvent.click(screen.getByRole('button', { name: /shortsword/i }));
      expect(screen.queryByRole('button', { name: /^Imbue magic weapon$|^Očarovat magickou zbraň$/i })).not.toBeInTheDocument();
    }
  });

  it('sheathes a wielded weapon through the pack', () => {
    const onAction = vi.fn();
    const wielding = {
      ...base,
      inventory: ['shortsword', 'dagger'],
      item_instances: [
        { instance_id: '1', definition_id: 'shortsword', name: 'shortsword', equipped_slot: 'weapon' as const, equipped: true, attack_bonus: 0 },
        { instance_id: '2', definition_id: 'dagger', name: 'dagger', equipped: false, attack_bonus: 0 },
      ],
    };
    wrap(<CharacterInventoryPanel character={wielding} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /shortsword/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Sheathe weapon$|^Zasunout zbraň$/i }));
    expect(onAction).toHaveBeenCalledWith('unequip shortsword');
  });

  it('offers equip for ranged weapons like longbow', () => {
    const onAction = vi.fn();
    wrap(<CharacterInventoryPanel character={base} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /Longbow/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Equip$/i }));
    expect(onAction).toHaveBeenCalledWith('equip Longbow');
  });

  it('shows honest copy for pack gear without engine verbs', () => {
    const scout = {
      ...base,
      inventory: ["thieves' tools", '20 arrows'],
    };
    wrap(<CharacterInventoryPanel character={scout} onInventoryAction={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /arrows/i }));
    expect(screen.getByText(/Ammunition for bows/i)).toBeInTheDocument();
  });

  it('ignores duplicate fire while busy', () => {
    const onAction = vi.fn();
    const { rerender } = wrap(<CharacterInventoryPanel character={base} busy={false} onInventoryAction={onAction} />);
    fireEvent.click(screen.getByRole('button', { name: /Longsword/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Equip$/i }));
    expect(onAction).toHaveBeenCalledTimes(1);
    rerender(
      <LocaleProvider>
        <CharacterInventoryPanel character={base} busy onInventoryAction={onAction} />
      </LocaleProvider>,
    );
    fireEvent.click(screen.getByRole('button', { name: /Longsword/i }));
    const equip = screen.getByRole('button', { name: /^Equip$/i });
    expect(equip).toBeDisabled();
    fireEvent.click(equip);
    expect(onAction).toHaveBeenCalledTimes(1);
  });

  it('orients inventory mid-fight with enemy and potion guidance', () => {
    const onContinue = vi.fn();
    wrap(
      <CharacterInventoryPanel
        character={{
          ...base,
          inventory: ['Healing Potion', 'Longsword'],
          in_combat: true,
          combat_turn: 'player',
          combatant: { name: 'Goblin scout', hp: 7, max_hp: 7, armor_class: 13 },
        }}
        onContinueAdventure={onContinue}
      />,
    );
    const callout = screen.getByTestId('inventory-combat-interrupt');
    expect(callout).toHaveAttribute('data-in-combat', 'true');
    expect(callout).toHaveTextContent(/Goblin scout/i);
    expect(callout).toHaveTextContent(/potion|lektvar|Play|Hře/i);
    expect(screen.getByTestId('inventory-return-to-fight')).toHaveAttribute('data-action', 'return-to-fight');
    fireEvent.click(screen.getByTestId('inventory-return-to-fight'));
    expect(onContinue).toHaveBeenCalledTimes(1);
  });
});
