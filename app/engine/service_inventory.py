"""Inventory, equipment, and shard crafting actions for GameEngine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .equipment import equip_item_from_query, sync_item_instances, unequip_item
from .models import CharacterState, MonsterState, TurnResult, combat_action_denied

if TYPE_CHECKING:
    from .service import GameEngine


class InventorySurface:
    """Potion use, equip/unequip, shard craft/imbue — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def use_item(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        game = self._engine
        if monster is not None and character.in_combat:
            blocked = game._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
            blocked_turn = game._begin_player_combat_action(character, action)[1]
            if blocked_turn:
                return game._finish_paralyzed_player_turn(character, action, monster)
            from .combat_action_economy import reserve_combat_cost

            ok, reason = reserve_combat_cost(character, "action")
            if not ok:
                return combat_action_denied(action, reason), monster
        potion = next((item for item in character.inventory if "potion" in item.casefold()), None)
        if potion is None:
            return TurnResult(action, ["You have no usable potion."], False), monster
        if character.hp >= character.max_hp:
            return TurnResult(action, ["You are already at full health."], False), monster
        healing = game.roll("2d4", 2)
        amount = min(character.max_hp - character.hp, max(1, healing.total))
        character.hp += amount
        character.inventory.remove(potion)
        sync_item_instances(character)
        from .turn_resolution import beat_healing

        game._record_resolution_beat(
            beat_healing(actor="hero", amount=amount, character=character, monster=monster)
        )
        events = [
            f"You drink a healing potion and recover {amount} HP. Your HP: {character.hp}/{character.max_hp}.",
        ]
        save_payload: dict = {}
        if monster and character.in_combat:
            events, save_payload = game._maybe_advance_enemy_after_player_action(character, monster, events)
        return TurnResult(action, events, True, save_facts=save_payload), None if not character.in_combat else monster

    def craft_shards(self, character: CharacterState, action: str) -> TurnResult:
        from .item_crafting import (
            craft_green_shards,
            craft_white_shards,
            dismantle_spare_gear,
            mentions_dismantle,
            mentions_white_shards,
        )

        game = self._engine
        if mentions_dismantle(action):
            ok, message = dismantle_spare_gear(
                character, action, in_combat=bool(character.in_combat)
            )
        elif mentions_white_shards(action):
            ok, message = craft_white_shards(character, in_combat=bool(character.in_combat))
        else:
            ok, message = craft_green_shards(character, game.rng, in_combat=bool(character.in_combat))
        return TurnResult(action, [message], ok, costs_adventure_mana=False)

    def imbue_gear(self, character: CharacterState, action: str) -> TurnResult:
        from .item_crafting import imbue_crafted_gear

        ok, message = imbue_crafted_gear(character, action, in_combat=bool(character.in_combat))
        return TurnResult(action, [message], ok, costs_adventure_mana=False)

    def equip_item(
        self,
        character: CharacterState,
        action: str,
        monster: MonsterState | None,
    ) -> tuple[TurnResult, MonsterState | None]:
        game = self._engine
        if monster is not None and character.in_combat:
            blocked = game._require_player_combat_turn(character, action)
            if blocked:
                return blocked, monster
        from .intent import EQUIP_PATTERN, UNEQUIP_PATTERN

        unequip_match = UNEQUIP_PATTERN.search(action)
        if unequip_match:
            ok, message = unequip_item(character, unequip_match.group(1).strip())
        else:
            match = EQUIP_PATTERN.search(action)
            query = match.group(1).strip() if match else action
            ok, message = equip_item_from_query(character, query)
        if not ok:
            return TurnResult(action, [message], False, costs_adventure_mana=False), monster
        return TurnResult(action, [message], True, costs_adventure_mana=False), monster