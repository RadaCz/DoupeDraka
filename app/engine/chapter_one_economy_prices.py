"""Chapter One economy catalog — paper ceník rows (Ekonomika krok 2).

Authoritative list prices for armor, potions, and market services from
``docs/ECONOMY_CHAPTER_ONE.md``. Runtime surcharges (bandit owed, altar heat, …)
stay in ``economy_balance.healing_potion_price_gp``; this module holds static gp.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

CatalogCategory = Literal["armor", "potion", "service"]

CHAPTER_ONE_ECONOMY_CATALOG_ENTRY_COUNT = 18


@dataclass(frozen=True)
class ChapterOnePriceRow:
    id: str
    name: str
    list_price_gp: int
    category: CatalogCategory
    srd_pin: str | None = None
    inventory_label: str | None = None


CHAPTER_ONE_ECONOMY_CATALOG: tuple[ChapterOnePriceRow, ...] = (
    # --- Zbroj (10) ---
    ChapterOnePriceRow("padded_armor", "Padded armor", 5, "armor", "padded-armor", "padded armor"),
    ChapterOnePriceRow("leather_armor", "Leather armor", 10, "armor", "leather-armor", "leather armor"),
    ChapterOnePriceRow(
        "studded_leather",
        "Studded leather",
        45,
        "armor",
        "studded-leather-armor",
        "studded leather",
    ),
    ChapterOnePriceRow("hide_armor", "Hide armor", 10, "armor", "hide-armor", "hide armor"),
    ChapterOnePriceRow("chain_shirt", "Chain shirt", 50, "armor", "chain-shirt", "chain shirt"),
    ChapterOnePriceRow("scale_mail", "Scale mail", 50, "armor", "scale-mail", "scale mail"),
    ChapterOnePriceRow("ring_mail", "Ring mail", 30, "armor", "ring-mail", "ring mail"),
    ChapterOnePriceRow("chain_mail", "Chain mail", 75, "armor", "chain-mail", "chain mail"),
    ChapterOnePriceRow("splint_armor", "Splint armor", 200, "armor", "splint-armor", "splint armor"),
    ChapterOnePriceRow("shield", "Shield", 10, "armor", "shield", "shield"),
    # --- Lektvary (5) ---
    ChapterOnePriceRow(
        "healing_potion",
        "Potion of healing",
        45,
        "potion",
        "potion-of-healing-common",
        "healing potion",
    ),
    ChapterOnePriceRow(
        "greater_healing",
        "Potion of greater healing",
        150,
        "potion",
        "potion-of-healing-greater",
        "greater healing",
    ),
    ChapterOnePriceRow(
        "superior_healing",
        "Potion of superior healing",
        450,
        "potion",
        "potion-of-healing-superior",
        "superior healing",
    ),
    ChapterOnePriceRow(
        "supreme_healing",
        "Potion of supreme healing",
        1350,
        "potion",
        "potion-of-healing-supreme",
        "supreme healing",
    ),
    ChapterOnePriceRow("antitoxin", "Antitoxin", 50, "potion", "antitoxin", "antitoxin"),
    # --- Služby (3) ---
    ChapterOnePriceRow(
        "market.wash_pilgrim_coins",
        "Wash pilgrim-marked altar coins",
        5,
        "service",
    ),
    ChapterOnePriceRow(
        "market.nib_ledger_bargain_gold",
        "Shrine goods ledger — hush compensation",
        5,
        "service",
    ),
    ChapterOnePriceRow(
        "market.nib_ledger_bargain_discount",
        "Shrine goods ledger — one-time potion markdown",
        -5,
        "service",
    ),
)

_CATALOG_BY_ID: dict[str, ChapterOnePriceRow] = {row.id: row for row in CHAPTER_ONE_ECONOMY_CATALOG}
assert len(_CATALOG_BY_ID) == CHAPTER_ONE_ECONOMY_CATALOG_ENTRY_COUNT


def chapter_one_economy_catalog() -> tuple[ChapterOnePriceRow, ...]:
    return CHAPTER_ONE_ECONOMY_CATALOG


def catalog_row(entry_id: str) -> ChapterOnePriceRow | None:
    return _CATALOG_BY_ID.get(entry_id)


def list_price_gp(entry_id: str) -> int:
    row = catalog_row(entry_id)
    if row is None:
        raise KeyError(entry_id)
    return row.list_price_gp


def afford_catalog_list_price(gold: int, entry_id: str, *, price_gp: int | None = None) -> bool:
    """True when the hero can pay the catalog (or override) list price for a buy."""
    amount = list_price_gp(entry_id) if price_gp is None else price_gp
    if amount < 0:
        return True
    return gold >= amount


def chapter_one_economy_catalog_summary() -> dict[str, object]:
    return {
        "entry_count": len(CHAPTER_ONE_ECONOMY_CATALOG),
        "armor_ids": [r.id for r in CHAPTER_ONE_ECONOMY_CATALOG if r.category == "armor"],
        "potion_ids": [r.id for r in CHAPTER_ONE_ECONOMY_CATALOG if r.category == "potion"],
        "service_ids": [r.id for r in CHAPTER_ONE_ECONOMY_CATALOG if r.category == "service"],
    }