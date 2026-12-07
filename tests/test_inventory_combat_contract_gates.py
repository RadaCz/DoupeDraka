"""CI contract gates: inventory verbs, equip parity, sell policy (fail on known product gaps)."""

from __future__ import annotations

import pytest

from app.engine.chapter_one_prep import ECHO_SHARD_LABEL, try_echo_shard_vault
from app.engine.equipment import (
    INVENTORY_GEAR,
    WEAPONS,
    default_item_instances,
    equip_item_from_query,
    item_kind,
    sync_item_instances,
    weapon_for_inventory_label,
    weapon_proficiency,
)
from app.engine.intent import EQUIP, SHOP, USE_ITEM, parse_action_intent
from app.engine.models import CharacterState
from app.engine.reference import CLASS_SPECS
from app.engine.service import GameEngine
from app.engine.shop import SHOP_LISTINGS, SELL_BACK_LISTINGS, match_sell_listing

MVP_CLASSES = ("fighter", "rogue", "cleric", "wizard")

CH1_QUEST_UI_LABELS = (
    "traveler's clothes",
    "Shrine bell",
    "Shrine goods ledger",
    ECHO_SHARD_LABEL,
)

pytestmark = pytest.mark.regress


def _first_mvp_class_proficient_in_weapon(weapon_key: str) -> str:
    game = GameEngine()
    for cls in MVP_CLASSES:
        hero = game.create_character(1, "Gate", "human", cls)
        if weapon_proficiency(hero, weapon_key):
            return cls
    raise AssertionError(f"No MVP four class is proficient with weapon key {weapon_key!r}")


def _verb_paths_for_label(label: str) -> set[str]:
    paths: set[str] = set()
    key = label.casefold().strip()
    kind = item_kind(label)
    if kind in {"weapon", "armor", "shield"}:
        paths.add("equip")
    if "potion" in key:
        paths.add("use")
    if match_sell_listing(f"sell {label}"):
        paths.add("sell")
    if "arrow" in key:
        paths.add("combat_ammunition")
    if key == "traveler's clothes":
        paths.add("sheet_display")
    if "shrine bell" in key:
        paths.add("quest_return")
    if "goods ledger" in key:
        paths.add("quest_present")
    if key == ECHO_SHARD_LABEL.casefold():
        paths.add("quest_use")
    return paths


def _engine_equip_succeeds(label: str) -> bool:
    weapon = weapon_for_inventory_label(label)
    if weapon is not None:
        cls = _first_mvp_class_proficient_in_weapon(weapon.key)
    else:
        kind = item_kind(label)
        if kind == "armor":
            cls = "fighter" if "chain" in label or "scale" in label else "rogue"
        elif kind == "shield":
            cls = "fighter"
        else:
            return False
    game = GameEngine()
    hero = game.create_character(1, "Equip", "human", cls)
    hero.inventory = [label]
    sync_item_instances(hero)
    ok, _ = equip_item_from_query(hero, label)
    return ok


@pytest.mark.parametrize(
    "label",
    sorted(set(INVENTORY_GEAR.keys()) | set(CH1_QUEST_UI_LABELS)),
    ids=lambda label: label.replace(" ", "_"),
)
def test_ch1_inventory_label_has_at_least_one_player_verb_path(label: str):
    paths = _verb_paths_for_label(label)
    assert paths, f"Dead inventory item — no equip/use/sell/quest/sheet path: {label!r}"

    if "equip" in paths:
        assert _engine_equip_succeeds(label), f"Equip path advertised but engine rejected: {label!r}"

    if "use" in paths:
        intent = parse_action_intent(f"drink {label}")
        assert intent.kind == USE_ITEM

    if "quest_use" in paths:
        hero = CharacterState(
            id="1",
            owner_id=1,
            name="Shard",
            race="human",
            character_class="fighter",
            inventory=[ECHO_SHARD_LABEL],
            location="The Vault of Echoes",
        )
        result = try_echo_shard_vault(hero, "use echo shard on the bells")
        assert result is not None and result.state_changed


WEAPON_INVENTORY_LABELS = sorted(
    label
    for label, mapped in INVENTORY_GEAR.items()
    if mapped[0] and mapped[0] in WEAPONS
)


@pytest.mark.parametrize("label", WEAPON_INVENTORY_LABELS, ids=lambda label: label.replace(" ", "_"))
def test_weapon_inventory_label_equippable_for_proficient_mvp_class(label: str):
    weapon_key = INVENTORY_GEAR[label][0]
    assert weapon_key is not None
    cls = _first_mvp_class_proficient_in_weapon(weapon_key)
    game = GameEngine()
    hero = game.create_character(1, "Wield", "human", cls)
    hero.inventory = [label]
    hero.item_instances = default_item_instances(hero.inventory, hero)
    result, _ = game.resolve_action(hero, f"equip {label}", None)
    assert result.state_changed, (
        f"Engine equip failed for {label!r} on proficient {cls}: {result.events}"
    )


# Owner-visible exceptions — must stay explicit so CI does not silently accept dead economy paths.
INTENTIONAL_NO_SELL_BACK: dict[str, str] = {
    "shortsword +1": "Nib shop SKU is buy-only (+1 weapon); sell-back not offered.",
    "scimitar": "The first road bandit's blade is spare gear to dismantle, not a Nib SKU.",
}

PLAYER_OWNABLE_INVENTORY_GEAR = tuple(
    label
    for label, (def_key, _bonus) in INVENTORY_GEAR.items()
    if def_key and item_kind(label) in {"weapon", "armor", "shield"}
)


def test_shop_sell_back_covers_ownable_gear_or_fails_until_product_catches_up():
    sellable_labels = {
        listing.inventory_label.casefold()
        for listing in (*SHOP_LISTINGS, *SELL_BACK_LISTINGS)
        if listing.sellable
    }
    missing = [
        label
        for label in PLAYER_OWNABLE_INVENTORY_GEAR
        if label.casefold() not in sellable_labels
        and label.casefold() not in {k.casefold() for k in INTENTIONAL_NO_SELL_BACK}
    ]
    assert not missing, (
        "Ownable gear missing Nib sell-back listing (extend SELL_BACK_LISTINGS). "
        f"Missing: {missing}. Documented exceptions: {INTENTIONAL_NO_SELL_BACK}"
    )


def test_parse_supported_ch1_inventory_phrases_map_to_engine_kinds():
    samples = [
        ("equip longsword", EQUIP),
        ("sell healing potion to Nib", SHOP),
        ("use potion", USE_ITEM),
    ]
    for phrase, kind in samples:
        assert parse_action_intent(phrase).kind == kind


def test_mvp_four_class_specs_present_for_equip_gates():
    for cls in MVP_CLASSES:
        assert cls in CLASS_SPECS