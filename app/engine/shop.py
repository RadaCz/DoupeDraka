"""Static wares at The Goblin Market (Nib's stall)."""

from dataclasses import dataclass
import re

from .chapter_one_economy_prices import list_price_gp as catalog_list_price_gp
from .chapter_one_srd_data import HEALING_POTION_ITEM_KEY
from .economy_balance import (
    FLAG_NIB_SHOP_HEALING_POTION_BOUGHT,
    FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT,
    SHORTSWORD_PLUS_ONE_PRICE_GP,
    gear_sellback_gp,
    healing_potion_price_gp,
    healing_potion_sellback_gp,
    shortsword_plus_one_price_gp,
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
        key=HEALING_POTION_ITEM_KEY,
        aliases=("healing potion", "potion", "lektvar"),
        price_gp=catalog_list_price_gp(HEALING_POTION_ITEM_KEY),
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

# Sell-back only — Nib buys used gear the hero carries (no buy row in SHOP_LISTINGS).
SELL_BACK_LISTINGS: tuple[ShopListing, ...] = (
    ShopListing("shortsword", ("shortsword", "short sword"), 0, "shortsword", "Shortsword", sellable=True),
    ShopListing("longsword", ("longsword", "long sword"), 0, "longsword", "Longsword", sellable=True),
    ShopListing("rapier", ("rapier",), 0, "rapier", "Rapier", sellable=True),
    ShopListing("mace", ("mace",), 0, "mace", "Mace", sellable=True),
    ShopListing("dagger", ("dagger",), 0, "dagger", "Dagger", sellable=True),
    ShopListing("longbow", ("longbow", "long bow"), 0, "longbow", "Longbow", sellable=True),
    ShopListing("shortbow", ("shortbow", "short bow"), 0, "shortbow", "Shortbow", sellable=True),
    ShopListing(
        "light_crossbow",
        ("light crossbow", "light_crossbow"),
        0,
        "light crossbow",
        "Light crossbow",
        sellable=True,
    ),
    ShopListing(
        "heavy_crossbow",
        ("heavy crossbow", "heavy_crossbow"),
        0,
        "heavy crossbow",
        "Heavy crossbow",
        sellable=True,
    ),
    ShopListing("javelin", ("javelin",), 0, "javelin", "Javelin", sellable=True),
    ShopListing("spear", ("spear",), 0, "spear", "Spear", sellable=True),
    ShopListing("handaxe", ("handaxe", "hand axe"), 0, "handaxe", "Handaxe", sellable=True),
    ShopListing("quarterstaff", ("quarterstaff", "quarter staff"), 0, "quarterstaff", "Quarterstaff", sellable=True),
    ShopListing("leather_armor", ("leather armor",), 0, "leather armor", "Leather armor", sellable=True),
    ShopListing("studded_leather", ("studded leather",), 0, "studded leather", "Studded leather", sellable=True),
    ShopListing("scale_mail", ("scale mail",), 0, "scale mail", "Scale mail", sellable=True),
    ShopListing("chain_mail", ("chain mail",), 0, "chain mail", "Chain mail", sellable=True),
    ShopListing("shield", ("shield",), 0, "shield", "Shield", sellable=True),
)

_ALL_SELL_MATCH_LISTINGS: tuple[ShopListing, ...] = tuple(
    listing for listing in (*SHOP_LISTINGS, *SELL_BACK_LISTINGS) if listing.sellable
)


def listing_price_for_character(character: CharacterState, listing: ShopListing) -> int:
    flags = character.quest_flags
    if listing.key == HEALING_POTION_ITEM_KEY:
        return healing_potion_price_gp(flags)
    if listing.key == "shortsword_plus_1":
        return shortsword_plus_one_price_gp(flags)
    return listing.price_gp


_SHOP_PURCHASE_FLAG_BY_KEY: dict[str, str] = {
    HEALING_POTION_ITEM_KEY: FLAG_NIB_SHOP_HEALING_POTION_BOUGHT,
    "shortsword_plus_1": FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT,
}


def record_nib_shop_purchase(character: CharacterState, listing_key: str, price_gp: int) -> bool:
    """Set quest flag + campaign fact on first Nib shop buy (no parallel purchase memory)."""
    flag_name = _SHOP_PURCHASE_FLAG_BY_KEY.get(listing_key)
    if not flag_name or character.quest_flags.get(flag_name):
        return False
    character.quest_flags[flag_name] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, flag_name)
    return True


def listing_sellback_gp(listing: ShopListing) -> int | None:
    if not listing.sellable:
        return None
    if listing.key == HEALING_POTION_ITEM_KEY:
        return healing_potion_sellback_gp()
    return gear_sellback_gp(listing.inventory_label)


def _buy_action_for_listing(listing: ShopListing) -> str:
    if listing.key == "shortsword_plus_1":
        return "buy shortsword +1"
    return f"buy {listing.inventory_label}"


def nib_shop_offers_for_character(character: CharacterState) -> list[dict[str, object]]:
    """Read-only trade rows for Mini App UI — prices match ``listing_price_for_character``."""
    if character.in_combat or character.location != SHOP_LOCATION:
        return []
    inv_keys = {item.casefold().strip() for item in character.inventory}
    offers: list[dict[str, object]] = []
    for listing in SHOP_LISTINGS:
        if listing.inventory_label.casefold() in inv_keys:
            continue
        price_gp = listing_price_for_character(character, listing)
        offers.append(
            {
                "kind": "buy",
                "listing_key": listing.key,
                "action": _buy_action_for_listing(listing),
                "display_name": listing.shelf_name,
                "price_gp": price_gp,
                "afford": character.gold >= price_gp,
            }
        )
    for listing in _ALL_SELL_MATCH_LISTINGS:
        if listing.inventory_label.casefold() not in inv_keys:
            continue
        sell_gp = listing_sellback_gp(listing)
        if sell_gp is None:
            continue
        offers.append(
            {
                "kind": "sell",
                "listing_key": listing.key,
                "action": f"sell {listing.inventory_label}",
                "display_name": listing.shelf_name,
                "price_gp": sell_gp,
                "afford": True,
            }
        )
    return offers


def shop_catalog_message(character: CharacterState | None = None) -> str:
    lines = []
    for item in SHOP_LISTINGS:
        price = listing_price_for_character(character, item) if character else item.price_gp
        lines.append(f"{item.shelf_name} — {price} gp")
    sell_examples = []
    potion = next((item for item in SHOP_LISTINGS if item.key == HEALING_POTION_ITEM_KEY), None)
    if potion and potion.sellable:
        sell_examples.append(f"{potion.shelf_name} ({healing_potion_sellback_gp()} gp)")
    gear_example = next((item for item in SELL_BACK_LISTINGS if item.key == "shortsword"), None)
    if gear_example:
        gp = gear_sellback_gp(gear_example.inventory_label)
        if gp is not None:
            sell_examples.append(f"used gear such as {gear_example.shelf_name} ({gp} gp)")
    sell_line = ""
    if sell_examples:
        sell_line = f" Nib buys back: {'; '.join(sell_examples)}."
    return "Nib's wares: " + "; ".join(lines) + f". Say buy <item> or sell <item>.{sell_line}"


def _best_listing_match(
    text: str,
    verbs: tuple[str, ...],
    listings: tuple[ShopListing, ...],
) -> ShopListing | None:
    if not any(verb in text for verb in verbs):
        return None
    best: ShopListing | None = None
    best_len = 0
    for listing in listings:
        for alias in listing.aliases:
            if alias in text and len(alias) > best_len:
                best = listing
                best_len = len(alias)
    return best


def match_shop_listing(action: str) -> ShopListing | None:
    text = re.sub(r"\s+", " ", action.casefold().strip())
    return _best_listing_match(text, _BUY_VERBS, SHOP_LISTINGS)


def match_sell_listing(action: str) -> ShopListing | None:
    text = re.sub(r"\s+", " ", action.casefold().strip())
    buy_only = tuple(listing for listing in SHOP_LISTINGS if not listing.sellable)
    if _best_listing_match(text, _SELL_VERBS, buy_only) is not None:
        return None
    listing = _best_listing_match(text, _SELL_VERBS, _ALL_SELL_MATCH_LISTINGS)
    if listing is None or not listing.sellable:
        return None
    return listing