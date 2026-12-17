import { useCallback, useEffect, useMemo, useState } from 'react';
import { useOverlayDismiss } from '../hooks/useOverlayDismiss';
import type { Character } from '../types';
import { useI18n } from '../i18n';
import { displayInventoryLabel } from '../i18n/gameDisplay';
import { inventoryItemMeta } from '../game/inventoryCatalog';
import { armorImpactHint, equipBlockReason, gearKind, isEquippableGear } from '../game/equipmentRules';
import {
  canWieldInventoryItem,
  describeItemType,
  equipBlocked,
  inventoryCounts,
  itemDetailDescription,
  inventoryPackItemNote,
  itemEquippedSlot,
  mutedBrassDustUseBlocked,
  potionUseBlocked,
} from './characterSheet';
import { inventoryAdventureCallout } from '../quests/adventureChronicle';
import { combatInterruptView } from '../combat/combatInterruptCopy';

type Props = {
  character: Character;
  busy?: boolean;
  onInventoryAction?: (action: string) => void;
  onContinueAdventure?: () => void;
};

export function CharacterInventoryPanel({
  character,
  busy = false,
  onInventoryAction,
  onContinueAdventure,
}: Props) {
  const { t, locale } = useI18n();
  const [selected, setSelected] = useState<string | null>(null);
  const [lastSent, setLastSent] = useState('');
  const closeDetail = useCallback(() => setSelected(null), []);
  useOverlayDismiss(Boolean(selected), closeDetail);
  const instances = character.item_instances ?? [];
  const rows = useMemo(() => inventoryCounts(character.inventory ?? []), [character.inventory]);

  useEffect(() => {
    if (!busy) setLastSent('');
  }, [busy]);

  const grouped = useMemo(() => {
    const weapons: typeof rows = [];
    const armorShields: typeof rows = [];
    const consumables: typeof rows = [];
    const gear: typeof rows = [];
    for (const row of rows) {
      const kind = gearKind(row.label);
      if (kind === 'weapon') weapons.push(row);
      else if (kind === 'armor' || kind === 'shield') armorShields.push(row);
      else if (
        row.label.toLowerCase().includes('potion')
        || row.label.toLowerCase().includes('muted brass dust')
      ) {
        consumables.push(row);
      }
      else gear.push(row);
    }
    return { weapons, armorShields, consumables, gear };
  }, [rows]);

  if (!rows.length) {
    return <p className="empty-note">{t('Your pack is empty')}</p>;
  }

  const activeLabel = selected;
  const meta = activeLabel ? inventoryItemMeta(activeLabel) : null;
  const equippedSlot = activeLabel ? itemEquippedSlot(instances, activeLabel) : null;
  const wieldable = activeLabel ? canWieldInventoryItem(activeLabel) : false;
  const equippable = activeLabel ? isEquippableGear(activeLabel) : false;
  const potionBlock = potionUseBlocked(character);
  const mutedDustBlock = mutedBrassDustUseBlocked(character);
  const equipTurnBlock = equipBlocked(character);
  const proficiencyBlock = activeLabel ? equipBlockReason(character, activeLabel) : null;
  const isPotion = activeLabel?.toLowerCase().includes('potion');
  const isMutedBrassDust = Boolean(activeLabel?.toLowerCase().includes('muted brass dust'));
  const acHint = activeLabel ? armorImpactHint(character, activeLabel) : null;
  const adventureCallout = activeLabel ? inventoryAdventureCallout(character, activeLabel) : null;
  const packNote = activeLabel ? inventoryPackItemNote(activeLabel) : null;
  const activeKind = activeLabel ? gearKind(activeLabel) : 'other';
  const weaponCount = rows.reduce(
    (sum, row) => sum + (gearKind(row.label) === 'weapon' ? row.count : 0),
    0,
  );
  const echoShard = Boolean(activeLabel && /echo/i.test(activeLabel));
  const sparePiece = activeKind === 'armor' || activeKind === 'shield'
    || (activeKind === 'weapon' && weaponCount > 1);
  const canDismantle = Boolean(
    onInventoryAction
    && activeLabel
    && sparePiece
    && !equippedSlot
    && !echoShard
    && !character.in_combat,
  );
  const whiteShardCount = rows.reduce(
    (sum, row) => sum + (/^white shard$/i.test(row.label) ? row.count : 0),
    0,
  );
  const canFuseWhites = Boolean(
    onInventoryAction
    && activeLabel
    && /^white shard$/i.test(activeLabel)
    && whiteShardCount >= 5
    && !character.in_combat,
  );
  const carriedCount = (needle: string) => rows.reduce(
    (sum, row) => sum + (row.label.toLowerCase() === needle ? row.count : 0),
    0,
  );
  const wornWeapon = instances.find(row => (
    activeLabel != null
    && row.name.toLowerCase() === activeLabel.toLowerCase()
    && row.equipped_slot === 'weapon'
  ));
  const canImbue = Boolean(
    onInventoryAction
    && activeLabel
    && equippedSlot === 'weapon'
    && activeKind === 'weapon'
    && carriedCount('green shard') >= 1
    && carriedCount('spark residue') >= 1
    && !wornWeapon?.crafted_from_green
    && !wornWeapon?.enchantment?.spell
    && !character.in_combat,
  );

  const fire = (action: string) => {
    if (busy || !onInventoryAction || !action.trim()) return;
    if (lastSent === action) return;
    setLastSent(action);
    onInventoryAction(action);
    setSelected(null);
  };

  const renderGrid = (title: string, items: typeof rows) => {
    if (!items.length) return null;
    return (
      <div className="inventory-section">
        <p className="inventory-section-label">{title}</p>
        <div className="inventory-grid char-v2-inventory-grid">
          {items.map(({ label, count }) => {
            const itemMeta = inventoryItemMeta(label);
            const slot = itemEquippedSlot(instances, label);
            return (
              <button
                type="button"
                key={label}
                className={`inventory-item-card${slot ? ' equipped' : ''}`}
                onClick={() => setSelected(label)}
                aria-label={`${t(itemMeta.nameKey)}: ${label}`}
              >
                <span className="inventory-item-icon" aria-hidden="true">{itemMeta.icon}</span>
                <span className="inventory-item-label">{displayInventoryLabel(label, locale)}</span>
                {count > 1 && <span className="char-v2-item-qty">×{count}</span>}
                {slot && <span className="inventory-equipped-tag">{t('Equipped')}</span>}
              </button>
            );
          })}
        </div>
      </div>
    );
  };

  const fight = combatInterruptView(character);

  return (
    <div className="inventory-fantasy-pack" data-testid="inventory-fantasy-pack">
      <header className="inventory-fantasy-head">
        <p className="eyebrow">{t('YOUR PACK')}</p>
        <p className="inventory-fantasy-blurb">
          {t('Tap an item to read it. Equip weapons and armor, or drink a potion when wounded.')}
        </p>
        {fight ? (
          <div
            className="inventory-combat-callout"
            data-testid="inventory-combat-interrupt"
            data-in-combat="true"
            role="status"
          >
            <p>
              {fight.playerTurn
                ? t('Combat in progress — potions work on your turn; attacks stay on the Play tab.')
                : t('Enemy turn in combat — wait before drinking a potion or swapping gear.')}
              {fight.enemyName ? ` (${t(fight.enemyName)}${fight.enemyHpLine ? ` ${fight.enemyHpLine}` : ''})` : ''}
            </p>
            {onContinueAdventure ? (
              <button
                type="button"
                className="primary inventory-return-fight"
                data-testid="inventory-return-to-fight"
                data-action="return-to-fight"
                disabled={busy}
                onClick={onContinueAdventure}
              >
                {t('Return to the fight')} <span aria-hidden="true">→</span>
              </button>
            ) : null}
          </div>
        ) : null}
      </header>
      {renderGrid(t('Weapons'), grouped.weapons)}
      {renderGrid(t('Armor & shields'), grouped.armorShields)}
      {renderGrid(t('Consumables'), grouped.consumables)}
      {renderGrid(t('Other gear'), grouped.gear)}

      {activeLabel && meta && (
        <div
          className="inventory-detail-overlay"
          role="dialog"
          aria-modal="true"
          aria-labelledby="inventory-detail-title"
          onClick={() => !busy && setSelected(null)}
        >
          <div className="inventory-detail-card char-v2-item-dialog inventory-fantasy-detail" onClick={event => event.stopPropagation()}>
            <span className="inventory-detail-icon" aria-hidden="true">{meta.icon}</span>
            <h3 id="inventory-detail-title">{displayInventoryLabel(activeLabel, locale)}</h3>
            <p className="char-v2-item-type">{describeItemType(activeLabel, t)}</p>
            <p>{itemDetailDescription(activeLabel, t)}</p>
            {adventureCallout && (
              <p className="char-v2-item-note inventory-adventure-callout" role="note">{t(adventureCallout)}</p>
            )}
            {acHint && <p className="inventory-stat-line">{t(acHint)}</p>}
            <p className="inventory-stat-line">
              {t('Armor class')}: <strong>{character.armor_class}</strong>
            </p>
            {equippedSlot === 'weapon' && wieldable && (
              <p className="inventory-stat-line">{t('This weapon is currently wielded.')}</p>
            )}
            {equippedSlot === 'armor' && (
              <p className="inventory-stat-line">{t('This armor is currently worn.')}</p>
            )}
            {equippedSlot === 'shield' && (
              <p className="inventory-stat-line">{t('This shield is currently equipped.')}</p>
            )}
            {proficiencyBlock && (
              <p className="char-v2-item-note" role="note">{t(proficiencyBlock)}</p>
            )}
            {packNote && (
              <p className="char-v2-item-note" role="note">{t(packNote)}</p>
            )}
            <div className="inventory-detail-actions">
              {equippable && onInventoryAction && !equippedSlot && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy || Boolean(equipTurnBlock) || Boolean(proficiencyBlock)}
                  aria-busy={busy && lastSent === `equip ${activeLabel}` ? true : undefined}
                  title={equipTurnBlock ?? proficiencyBlock ?? undefined}
                  onClick={() => fire(`equip ${activeLabel}`)}
                >
                  {t('Equip')}
                </button>
              )}
              {canImbue && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy}
                  aria-busy={busy && lastSent === `imbue the ${activeLabel} with magic weapon` ? true : undefined}
                  onClick={() => fire(`imbue the ${activeLabel} with magic weapon`)}
                >
                  {t('Imbue magic weapon')}
                </button>
              )}
              {canFuseWhites && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy}
                  aria-busy={busy && lastSent === 'fuse the white shards' ? true : undefined}
                  onClick={() => fire('fuse the white shards')}
                >
                  {t('Fuse white shards')}
                </button>
              )}
              {canDismantle && (
                <button
                  type="button"
                  className="ghost"
                  disabled={busy}
                  aria-busy={busy && lastSent === `dismantle the ${activeLabel}` ? true : undefined}
                  onClick={() => fire(`dismantle the ${activeLabel}`)}
                >
                  {t('Dismantle')}
                </button>
              )}
              {equippedSlot === 'weapon' && onInventoryAction && (
                <button
                  type="button"
                  className="ghost"
                  disabled={busy || Boolean(equipTurnBlock)}
                  onClick={() => fire(`unequip ${activeLabel}`)}
                >
                  {t('Sheathe weapon')}
                </button>
              )}
              {equippedSlot === 'armor' && onInventoryAction && (
                <button
                  type="button"
                  className="ghost"
                  disabled={busy || Boolean(equipTurnBlock)}
                  onClick={() => fire('unequip armor')}
                >
                  {t('Unequip armor')}
                </button>
              )}
              {equippedSlot === 'shield' && onInventoryAction && (
                <button
                  type="button"
                  className="ghost"
                  disabled={busy || Boolean(equipTurnBlock)}
                  onClick={() => fire('unequip shield')}
                >
                  {t('Unequip shield')}
                </button>
              )}
              {isPotion && onInventoryAction && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy || Boolean(potionBlock)}
                  aria-busy={busy && lastSent === 'use potion' ? true : undefined}
                  title={potionBlock ?? undefined}
                  onClick={() => fire('use potion')}
                >
                  {t('Use potion')}
                </button>
              )}
              {isPotion && potionBlock && (
                <p className="char-v2-item-note" role="note">{t(potionBlock)}</p>
              )}
              {isMutedBrassDust && onInventoryAction && (
                <button
                  type="button"
                  className="primary"
                  data-testid="inventory-use-muted-brass-dust"
                  disabled={busy || Boolean(mutedDustBlock)}
                  aria-busy={busy && lastSent === 'use muted brass dust' ? true : undefined}
                  title={mutedDustBlock ?? undefined}
                  onClick={() => fire('use muted brass dust')}
                >
                  {t('Use muted brass dust')}
                </button>
              )}
              {isMutedBrassDust && mutedDustBlock && (
                <p className="char-v2-item-note" role="note">{t(mutedDustBlock)}</p>
              )}
              <button type="button" className="ghost" disabled={busy} onClick={() => setSelected(null)}>
                {t('Close')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
