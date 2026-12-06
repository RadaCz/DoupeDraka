"""Static wares at The Goblin Market (Nib's stall)."""

from dataclasses import dataclass
import re

from .economy_balance import (
    HEALING_POTION_PRICE_GP,
    SHORTSWORD_PLUS_ONE_PRICE_GP,
    healing_potion_price_gp,
    healing_potion_sellback_gp,
)
from .models import CharacterState

_BUY_VERBS = ("buy", "purchase", "kup", "nakup", "koupit")
_SELL_VERBS = ("sell", "prodej", "prodat", "odprodat")


@dataclass(frozen=True)
class ShopListing:
    key: str
    aliases: tuple[str, ...]
    price_gp: int
    inventory_label: str
    shelf_name: str
    sellable: bool = False


SHOP_LOCATION = "The Goblin Market"

SHOP_LISTINGS: tuple[ShopListing, ...] = (
    ShopListing(
        key="healing_potion",
        aliases=("healing potion", "potion", "lektvar"),
        price_gp=HEALING_POTION_PRICE_GP,
        inventory_label="healing potion",
        shelf_name="Healing Potion (2d4+2 HP)",
        sellable=True,
    ),
    ShopListing(
        key="shortsword_plus_1",
        aliases=("shortsword +1", "shortsword+1", "short sword +1", "+1 shortsword"),
        price_gp=SHORTSWORD_PLUS_ONE_PRICE_GP,
        inventory_label="shortsword +1",
        shelf_name="Shortsword +1",
        sellable=False,
    ),
)


def listing_price_for_character(character: CharacterState, listing: ShopListing) -> int:
    if listing.key == "healing_potion":
        return healing_potion_price_gp(character.quest_flags)
    return listing.price_gp


def listing_sellback_gp(listing: ShopListing) -> int | None:
    if not listing.sellable:
        return None
    if listing.key == "healing_potion":
        return healing_potion_sellback_gp()
    return None


def shop_catalog_message(character: CharacterState | None = None) -> str:
    lines = []
    for item in SHOP_LISTINGS:
        price = listing_price_for_character(character, item) if character else item.price_gp
        lines.append(f"{item.shelf_name} — {price} gp")
    sell_line = ""
    potion = next((item for item in SHOP_LISTINGS if item.key == "healing_potion"), None)
    if potion and potion.sellable:
        sell_line = f" Nib buys back {potion.shelf_name} for {healing_potion_sellback_gp()} gp."
    return "Nib's wares: " + "; ".join(lines) + f". Say buy <item> or sell <item>.{sell_line}"


def _best_listing_match(text: str, verbs: tuple[str, ...]) -> ShopListing | None:
    if not any(verb in text for verb in verbs):
        return None
    best: ShopListing | None = None
    best_len = 0
    for listing in SHOP_LISTINGS:
        for alias in listing.aliases:
            if alias in text and len(alias) > best_len:
                best = listing
                best_len = len(alias)
    return best


def match_shop_listing(action: str) -> ShopListing | None:
    text = re.sub(r"\s+", " ", action.casefold().strip())
    return _best_listing_match(text, _BUY_VERBS)


def match_sell_listing(action: str) -> ShopListing | None:
    text = re.sub(r"\s+", " ", action.casefold().strip())
    listing = _best_listing_match(text, _SELL_VERBS)
    if listing is None or not listing.sellable:
        return None
    return listing