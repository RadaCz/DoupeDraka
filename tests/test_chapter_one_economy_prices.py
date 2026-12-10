"""Chapter One economy catalog (paper ceník → engine constants)."""

from __future__ import annotations

import pytest

from app.engine.chapter_one_economy_prices import (
    CHAPTER_ONE_ECONOMY_CATALOG,
    CHAPTER_ONE_ECONOMY_CATALOG_ENTRY_COUNT,
    afford_catalog_list_price,
    catalog_row,
    chapter_one_economy_catalog_summary,
    list_price_gp,
)
from app.engine.economy_balance import (
    ALTAR_COIN_WASH_COST_GP,
    HEALING_POTION_PRICE_GP,
)
from app.engine.nib_ledger_bargain import (
    NIB_LEDGER_COMPENSATION_GP,
    NIB_LEDGER_POTION_DISCOUNT_GP,
)
from app.engine.shop import SHOP_LISTINGS

# Expected gp from docs/ECONOMY_CHAPTER_ONE.md (krok 1)
_PAPER_GP: dict[str, int] = {
    "padded_armor": 5,
    "leather_armor": 10,
    "studded_leather": 45,
    "hide_armor": 10,
    "chain_shirt": 50,
    "scale_mail": 50,
    "ring_mail": 30,
    "chain_mail": 75,
    "splint_armor": 200,
    "shield": 10,
    "healing_potion": 45,
    "greater_healing": 150,
    "superior_healing": 450,
    "supreme_healing": 1350,
    "antitoxin": 50,
    "market.wash_pilgrim_coins": 5,
    "market.nib_ledger_bargain_gold": 5,
    "market.nib_ledger_bargain_discount": -5,
}


def test_catalog_has_eighteen_rows():
    assert len(CHAPTER_ONE_ECONOMY_CATALOG) == CHAPTER_ONE_ECONOMY_CATALOG_ENTRY_COUNT == 18
    summary = chapter_one_economy_catalog_summary()
    assert summary["entry_count"] == 18
    assert len(summary["armor_ids"]) == 10
    assert len(summary["potion_ids"]) == 5
    assert len(summary["service_ids"]) == 3


@pytest.mark.parametrize("entry_id,expected_gp", list(_PAPER_GP.items()))
def test_list_prices_match_paper_doc(entry_id: str, expected_gp: int):
    assert list_price_gp(entry_id) == expected_gp
    row = catalog_row(entry_id)
    assert row is not None
    assert row.list_price_gp == expected_gp


def test_afford_helper_static_list_prices():
    assert afford_catalog_list_price(10, "leather_armor")
    assert not afford_catalog_list_price(9, "leather_armor")
    assert afford_catalog_list_price(0, "market.nib_ledger_bargain_discount")
    assert afford_catalog_list_price(44, "healing_potion") is False
    assert afford_catalog_list_price(45, "healing_potion")
    assert afford_catalog_list_price(40, "healing_potion", price_gp=40)


def test_shop_healing_potion_uses_catalog_base():
    potion = next(item for item in SHOP_LISTINGS if item.key == "healing_potion")
    assert potion.price_gp == list_price_gp("healing_potion")
    assert potion.price_gp == HEALING_POTION_PRICE_GP


def test_service_prices_wired_from_catalog():
    assert HEALING_POTION_PRICE_GP == list_price_gp("healing_potion")
    assert ALTAR_COIN_WASH_COST_GP == list_price_gp("market.wash_pilgrim_coins")
    assert NIB_LEDGER_COMPENSATION_GP == list_price_gp("market.nib_ledger_bargain_gold")
    assert NIB_LEDGER_POTION_DISCOUNT_GP == abs(list_price_gp("market.nib_ledger_bargain_discount"))