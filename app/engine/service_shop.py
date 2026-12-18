"""Market / Nib shop buy and sell-back for GameEngine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .chapter_one_srd_data import HEALING_POTION_ITEM_KEY
from .equipment import sync_item_instances
from .models import CharacterState, TurnResult
from .shop import (
    SHOP_LOCATION,
    listing_price_for_character,
    listing_sellback_gp,
    match_sell_listing,
    match_shop_listing,
    shop_catalog_message,
)

if TYPE_CHECKING:
    from .service import GameEngine


class ShopSurface:
    """Nib ledger shop transactions — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def shop(self, character: CharacterState, action: str) -> TurnResult:
        if character.location != SHOP_LOCATION:
            return TurnResult(action, ["There is no shop here."], False)
        sell_listing = match_sell_listing(action)
        if sell_listing is not None:
            sell_gp = listing_sellback_gp(sell_listing)
            if sell_gp is None:
                return TurnResult(
                    action,
                    [f"Nib will not buy back {sell_listing.shelf_name}."],
                    False,
                )
            inv_by_key = {item.casefold(): item for item in character.inventory}
            stocked = inv_by_key.get(sell_listing.inventory_label.casefold())
            if stocked is None:
                return TurnResult(action, [shop_catalog_message(character)], False)
            character.inventory.remove(stocked)
            sync_item_instances(character)
            character.gold += sell_gp
            return TurnResult(
                action,
                [f"Nib buys back {sell_listing.shelf_name} for {sell_gp} gp."],
                True,
                purchase_facts={
                    "item_name": sell_listing.shelf_name,
                    "gold_received": sell_gp,
                    "transaction": "sell_back",
                },
            )
        listing = match_shop_listing(action)
        if listing is None:
            return TurnResult(action, [shop_catalog_message(character)], False)
        price_gp = listing_price_for_character(character, listing)
        if listing.inventory_label.casefold() in {item.casefold() for item in character.inventory}:
            return TurnResult(action, [f"You already carry {listing.shelf_name}."], False)
        if character.gold < price_gp:
            return TurnResult(
                action,
                [f"{listing.shelf_name} costs {price_gp} gp. You cannot afford it (you have {character.gold} gp)."],
                False,
            )
        character.gold -= price_gp
        character.inventory.append(listing.inventory_label)
        sync_item_instances(character)
        if listing.key == HEALING_POTION_ITEM_KEY:
            from .nib_ledger_bargain import (
                FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE,
                FLAG_NIB_LEDGER_DISCOUNT_CONSUMED,
            )

            if character.quest_flags.pop(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, None):
                character.quest_flags[FLAG_NIB_LEDGER_DISCOUNT_CONSUMED] = True
        from .shop import record_nib_shop_purchase

        recorded = record_nib_shop_purchase(character, listing.key, price_gp)
        events = [f"You buy {listing.shelf_name} from Nib for {price_gp} gp."]
        if listing.key == HEALING_POTION_ITEM_KEY:
            from .waterway_silt_coda import (
                HUSH_COLLECT_XP,
                FLAG_STORY_XP_HUSH,
                mark_silt_market_hush_collected,
            )
            from .chapter_one_progression import grant_idempotent_story_xp

            if mark_silt_market_hush_collected(character):
                events.append(
                    "Nib taps the Soft Ledger hush-mark — the crossing quiet shows on his potion chalk."
                )
                xp_events, _, _ = grant_idempotent_story_xp(
                    character,
                    HUSH_COLLECT_XP,
                    FLAG_STORY_XP_HUSH,
                    self._engine._level_up,
                    f"You gain {HUSH_COLLECT_XP} XP for collecting Nib's Soft Ledger hush.",
                )
                events.extend(xp_events)
        return TurnResult(
            action,
            events,
            True,
            purchase_facts={
                "item_name": listing.shelf_name,
                "gold_spent": price_gp,
                "purchase_recorded": recorded,
            },
        )