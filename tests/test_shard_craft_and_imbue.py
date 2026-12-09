"""Five green shards craft one signed loot item; imbue flags that gear."""

from __future__ import annotations

import copy
import random
from collections import Counter

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import ECHO_SHARD_LABEL
from app.engine.equipment import (
    GREEN_SHARD_LABEL,
    INVENTORY_GEAR,
    item_attack_bonus,
    item_damage_bonus,
    set_equipped_weapon,
    sync_item_instances,
)
from app.engine.intent import CRAFT, IMBUE, REJECTED, parse_action_intent
from app.engine.item_crafting import GREEN_CRAFT_LOOT, REAGENT_LABEL
from app.engine.service import GameEngine

VAULT = "The Vault of Echoes"


def _hero(seed: int = 1):
    game = GameEngine(random.Random(seed))
    hero = game.create_character(1, "Smith", "human", "fighter")
    hero.location = VAULT
    return game, hero


def _gained_label(before: Counter, after: Counter) -> str:
    gained = [name for name in set(before) | set(after) if after[name] > before[name]]
    assert len(gained) == 1
    return gained[0]


@pytest.mark.parametrize(
    "phrase,kind",
    [
        ("fuse the white shards", CRAFT),
        ("dismantle the dagger", CRAFT),
        ("rozeber dagger", CRAFT),
        ("recombine the green shards", CRAFT),
        ("slouč zelené střepy", CRAFT),
        ("slož zelené střepy", CRAFT),
        ("imbue the longsword with magic weapon", IMBUE),
        ("očaruj longsword kouzlem magická zbraň", IMBUE),
        ("enchant the longsword with fire bolt", IMBUE),
    ],
)
def test_open_intent_craft_and_imbue_phrases(phrase, kind):
    assert parse_action_intent(phrase).kind == kind


def test_refused_dismantle_does_not_run():
    assert parse_action_intent("don't dismantle the dagger").kind == REJECTED


def test_echo_shard_use_is_not_craft_or_imbue():
    kind = parse_action_intent("use the echo shard on the bells").kind
    assert kind not in {CRAFT, IMBUE}


def test_rogue_dismantles_the_spare_dagger_and_spares_echo():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Nyx", "human", "rogue")
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)
    assert "dagger" in hero.inventory
    assert "shortsword" in hero.inventory
    before_echo = hero.inventory.count(ECHO_SHARD_LABEL)
    result, _ = game.resolve_action(hero, "dismantle the dagger", None)
    assert result.state_changed
    assert "dagger" not in hero.inventory
    assert "shortsword" in hero.inventory
    assert hero.inventory.count("White shard") == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == before_echo
    assert any(entry.get("shard_tier") == "white" for entry in hero.item_instances)
    worn, _ = game.resolve_action(hero, "dismantle the shortsword", None)
    assert not worn.state_changed
    assert "shortsword" in hero.inventory
    echo, _ = game.resolve_action(hero, "dismantle the echo shard", None)
    assert not echo.state_changed
    assert hero.inventory.count(ECHO_SHARD_LABEL) == before_echo
    assert hero.inventory.count("White shard") == 1


def test_five_white_shards_become_one_green_without_a_roll_or_echo():
    game, hero = _hero()
    hero.inventory.extend(["White shard"] * 5)
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)

    def _boom(_seq):
        raise AssertionError("white fuse must not roll")

    game.rng.choice = _boom
    result, _ = game.resolve_action(hero, "fuse the white shards", None)
    assert result.state_changed
    assert hero.inventory.count("White shard") == 0
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == 1
    short = list(hero.inventory)
    refused, _ = game.resolve_action(hero, "fuse the white shards", None)
    assert not refused.state_changed
    assert hero.inventory == short


def test_white_shard_can_join_a_green_fuse_and_echo_stays():
    game, hero = _hero(3)
    hero.inventory.extend(["White shard"] * 5)
    hero.inventory.extend([GREEN_SHARD_LABEL] * 4)
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)
    white, _ = game.resolve_action(hero, "fuse the white shards", None)
    assert white.state_changed
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 5
    fused, _ = game.resolve_action(hero, "fuse the green shards", None)
    assert fused.state_changed
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 0
    assert hero.inventory.count(ECHO_SHARD_LABEL) == 1
    gained = [
        entry for entry in hero.item_instances if entry.get("crafted_from_green")
    ]
    assert len(gained) == 1
    assert gained[0]["name"] in GREEN_CRAFT_LOOT
    kind = parse_action_intent("use the echo shard on the bells").kind
    assert kind not in {CRAFT, IMBUE}


def test_refused_fuse_does_not_craft():
    assert parse_action_intent("don't fuse the shards").kind == REJECTED


def test_lite_fuse_at_vault_stays_mechanical():
    _game, hero = _hero()
    package = build_scene_package(hero)
    proposal = lite_interpret("fuse the green shards", package, language="en")
    assert proposal is not None
    assert proposal.intent_kind == CRAFT
    assert not proposal.narrative_only
    assert proposal.interaction_id is None


def test_signed_loot_pool_is_mundane_catalog():
    assert "shortsword +1" not in GREEN_CRAFT_LOOT
    assert "healing potion" not in GREEN_CRAFT_LOOT
    assert ECHO_SHARD_LABEL.casefold() not in {item.casefold() for item in GREEN_CRAFT_LOOT}
    for label in GREEN_CRAFT_LOOT:
        assert label in INVENTORY_GEAR


def test_fuse_five_green_is_seeded_and_spares_echo():
    def rolled(seed: int) -> str:
        game, hero = _hero(seed)
        hero.inventory.extend([GREEN_SHARD_LABEL] * 5)
        hero.inventory.append(ECHO_SHARD_LABEL)
        sync_item_instances(hero)
        before = Counter(hero.inventory)
        result, _ = game.resolve_action(hero, "fuse the green shards", None)
        assert result.state_changed
        after = Counter(hero.inventory)
        assert after[ECHO_SHARD_LABEL] == before[ECHO_SHARD_LABEL] == 1
        assert after[GREEN_SHARD_LABEL] == 0
        label = _gained_label(before, after)
        assert label in GREEN_CRAFT_LOOT
        crafted = [
            entry
            for entry in hero.item_instances
            if entry.get("name") == label and entry.get("crafted_from_green")
        ]
        assert crafted
        return label

    assert rolled(11) == rolled(11)


def test_fuse_with_fewer_than_five_green_does_not_mutate():
    game, hero = _hero()
    hero.inventory.extend([GREEN_SHARD_LABEL] * 4)
    hero.inventory.append(ECHO_SHARD_LABEL)
    hero.inventory.append("dagger")
    sync_item_instances(hero)
    before_inv = list(hero.inventory)
    before_gold = hero.gold
    before_instances = copy.deepcopy(hero.item_instances)
    result, _ = game.resolve_action(hero, "recombine the green shards", None)
    assert not result.state_changed
    assert hero.inventory == before_inv
    assert hero.gold == before_gold
    assert hero.item_instances == before_instances
    assert ECHO_SHARD_LABEL in hero.inventory


def test_fuse_czech_and_combat_refusal():
    game, hero = _hero()
    hero.inventory.extend([GREEN_SHARD_LABEL] * 5)
    sync_item_instances(hero)
    hero.in_combat = True
    before = list(hero.inventory)
    result, _ = game.resolve_action(hero, "slouč zelené střepy", None)
    assert not result.state_changed
    assert hero.inventory == before


def test_imbue_magic_weapon_sets_bonus_and_survives_sync():
    game, hero = _hero()
    hero.inventory = ["longsword", GREEN_SHARD_LABEL, ECHO_SHARD_LABEL]
    sync_item_instances(hero)
    for entry in hero.item_instances:
        if str(entry.get("name", "")).casefold() == "longsword":
            entry["crafted_from_green"] = True
    result, _ = game.resolve_action(hero, "imbue the longsword with magic weapon", None)
    assert result.state_changed
    assert GREEN_SHARD_LABEL not in hero.inventory
    assert ECHO_SHARD_LABEL in hero.inventory
    enchanted = next(entry for entry in hero.item_instances if entry.get("name") == "longsword")
    assert enchanted["enchantment"]["spell"] == "magic weapon"
    assert enchanted["enchantment"]["attack_bonus"] == 1
    assert enchanted.get("crafted_from_green") is True
    set_equipped_weapon(hero, "longsword")
    assert item_attack_bonus(hero) == 1
    sync_item_instances(hero)
    assert item_attack_bonus(hero) == 1
    kept = next(entry for entry in hero.item_instances if entry.get("name") == "longsword")
    assert kept["enchantment"]["spell"] == "magic weapon"


def test_imbue_rejects_without_cost_and_spares_echo():
    game, hero = _hero()
    hero.inventory = ["longsword", ECHO_SHARD_LABEL]
    sync_item_instances(hero)
    for entry in hero.item_instances:
        if str(entry.get("name", "")).casefold() == "longsword":
            entry["crafted_from_green"] = True
    before_inv = list(hero.inventory)
    before_gold = hero.gold
    before_instances = copy.deepcopy(hero.item_instances)
    result, _ = game.resolve_action(hero, "imbue the longsword with magic weapon", None)
    assert not result.state_changed
    assert hero.inventory == before_inv
    assert hero.gold == before_gold
    assert hero.item_instances == before_instances


def test_imbue_does_not_enchant_or_spend_echo_shard():
    game, hero = _hero()
    hero.inventory = ["longsword", GREEN_SHARD_LABEL, ECHO_SHARD_LABEL]
    sync_item_instances(hero)
    for entry in hero.item_instances:
        if str(entry.get("name", "")).casefold() == "longsword":
            entry["crafted_from_green"] = True
    before = list(hero.inventory)
    result, _ = game.resolve_action(hero, "očaruj útržek echa kouzlem magická zbraň", None)
    assert not result.state_changed
    assert hero.inventory == before
    assert all(not entry.get("enchantment") for entry in hero.item_instances)


def test_imbue_can_pay_with_reagent_instead_of_shard():
    game, hero = _hero()
    hero.inventory = ["longsword", REAGENT_LABEL, ECHO_SHARD_LABEL]
    sync_item_instances(hero)
    for entry in hero.item_instances:
        if str(entry.get("name", "")).casefold() == "longsword":
            entry["crafted_from_green"] = True
    result, _ = game.resolve_action(hero, "enchant the longsword with fire bolt", None)
    assert result.state_changed
    assert REAGENT_LABEL not in hero.inventory
    assert ECHO_SHARD_LABEL in hero.inventory
    enchanted = next(entry for entry in hero.item_instances if entry.get("name") == "longsword")
    assert enchanted["enchantment"]["spell"] == "fire bolt"
    assert enchanted["enchantment"]["damage_dice"] == "1d4"
    assert enchanted["enchantment"]["damage_type"] == "fire"


def test_mundane_gear_is_not_an_imbue_target():
    game, hero = _hero()
    hero.inventory = ["longsword", GREEN_SHARD_LABEL, ECHO_SHARD_LABEL]
    sync_item_instances(hero)
    before = list(hero.inventory)
    result, _ = game.resolve_action(hero, "imbue the longsword with magic weapon", None)
    assert not result.state_changed
    assert hero.inventory == before


def test_first_road_bandit_leaves_one_crossbow_that_dismantles():
    from app.engine.encounters import build_monster

    game, hero = _hero()
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)
    hero.in_combat = True
    bandit = build_monster("normal", "bandit")
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, bandit, events)
    assert hero.inventory.count("light crossbow") == 1
    assert hero.inventory.count("scimitar") == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == 1
    assert any("scimitar" in line.casefold() and "spare gear" in line.casefold() for line in events)
    assert "shortsword" in hero.inventory

    again: list[str] = []
    hero.in_combat = True
    game._on_monster_killed_in_combat(hero, build_monster("normal", "bandit"), again)
    assert hero.inventory.count("light crossbow") == 1
    assert hero.inventory.count("scimitar") == 1
    assert not any("spare gear" in line.casefold() for line in again)

    goblin_events: list[str] = []
    hero.in_combat = True
    game._on_monster_killed_in_combat(hero, build_monster("normal", "goblin"), goblin_events)
    assert hero.inventory.count("light crossbow") == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == 1

    result, _ = game.resolve_action(hero, "dismantle the scimitar", None)
    assert result.state_changed
    assert "scimitar" not in hero.inventory
    assert hero.inventory.count("light crossbow") == 1
    assert hero.inventory.count("White shard") == 1
    assert "shortsword" in hero.inventory
    assert hero.inventory.count(ECHO_SHARD_LABEL) == 1


def test_dedicated_rogue_gathers_five_whites_and_one_green():
    """Dagger, bandit pair, market junk, and a crypt spear. Not five greens."""
    from app.engine.discoveries import try_chapter_spare_finds
    from app.engine.encounters import build_monster

    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Nyx", "human", "rogue")
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)
    echo = hero.inventory.count(ECHO_SHARD_LABEL)

    hero.location = "The Goblin Market"
    stall, _ = game.resolve_action(hero, "I'll inspect Nib's stall carefully.", None)
    assert "handaxe" not in [line.casefold() for line in stall.events]
    assert "handaxe" not in hero.inventory
    junk, _ = game.resolve_action(hero, "prohledej harampádí", None)
    assert junk.state_changed
    assert hero.inventory.count("handaxe") == 1
    again, _ = game.resolve_action(hero, "search the junk behind the stalls", None)
    assert not again.state_changed
    assert hero.inventory.count("handaxe") == 1

    hero.location = "The Whispering Cellar"
    assert try_chapter_spare_finds(hero, "search the junk") is None
    assert "spear" not in hero.inventory

    hero.location = "The Forgotten Crypt"
    relic, monster = game.resolve_action(hero, "I'll inspect the cracked sarcophagus.", None)
    assert relic.state_changed
    assert monster is None
    assert "spear" not in hero.inventory
    bier, _ = game.resolve_action(hero, "prohledej máry", None)
    assert bier.state_changed
    assert hero.inventory.count("spear") == 1
    bier_again, _ = game.resolve_action(hero, "search the collapsed biers", None)
    assert not bier_again.state_changed
    assert hero.inventory.count("spear") == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo

    hero.in_combat = True
    game._on_monster_killed_in_combat(hero, build_monster("normal", "bandit"), [])
    hero.in_combat = False
    for phrase in (
        "dismantle the dagger",
        "dismantle the scimitar",
        "dismantle the light crossbow",
        "dismantle the handaxe",
        "dismantle the spear",
    ):
        taken, _ = game.resolve_action(hero, phrase, None)
        assert taken.state_changed, phrase
    assert hero.inventory.count("White shard") == 5
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 0
    assert "shortsword" in hero.inventory
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo

    fused, _ = game.resolve_action(hero, "fuse the white shards", None)
    assert fused.state_changed
    assert hero.inventory.count("White shard") == 0
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo


def test_first_shadow_spark_and_one_green_imbue_the_worn_sword():
    """One shadow, once. The worn sword takes both that residue and one green."""
    from app.engine.encounters import build_monster

    game, hero = _hero()
    hero.inventory.append(ECHO_SHARD_LABEL)
    sync_item_instances(hero)
    echo = hero.inventory.count(ECHO_SHARD_LABEL)
    hero.in_combat = True
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, build_monster("normal", "shadow"), events)
    hero.in_combat = False
    assert hero.inventory.count(REAGENT_LABEL) == 1
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 0
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo
    assert any("spark residue" in line.casefold() for line in events)

    again: list[str] = []
    hero.in_combat = True
    game._on_monster_killed_in_combat(hero, build_monster("normal", "shadow"), again)
    assert hero.inventory.count(REAGENT_LABEL) == 1
    assert not any("spark residue" in line.casefold() for line in again)

    goblin_events: list[str] = []
    hero.in_combat = True
    game._on_monster_killed_in_combat(hero, build_monster("normal", "goblin"), goblin_events)
    hero.in_combat = False
    assert hero.inventory.count(REAGENT_LABEL) == 1
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo

    refused, _ = game.resolve_action(hero, "imbue the shortsword with magic weapon", None)
    assert not refused.state_changed
    assert hero.inventory.count(REAGENT_LABEL) == 1
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 0

    hero.inventory.append(GREEN_SHARD_LABEL)
    sync_item_instances(hero)
    imbued, _ = game.resolve_action(hero, "imbue the shortsword with magic weapon", None)
    assert imbued.state_changed
    assert hero.inventory.count(GREEN_SHARD_LABEL) == 0
    assert hero.inventory.count(REAGENT_LABEL) == 0
    assert hero.inventory.count(ECHO_SHARD_LABEL) == echo
    sword = next(entry for entry in hero.item_instances if entry.get("name") == "shortsword")
    assert sword["enchantment"]["spell"] == "magic weapon"
    assert sword["enchantment"]["attack_bonus"] == 1
    assert sword["enchantment"]["damage_bonus"] == 1
    assert not sword.get("crafted_from_green")
    assert item_attack_bonus(hero) == 1
    assert item_damage_bonus(hero) == 1

    from app.engine.class_features import mark_player_turn_start
    from app.engine.combat_positioning import ensure_encounter_distance

    goblin = build_monster("normal", "goblin")
    hero.location = "The Goblin Market"
    hero.in_combat = True
    hero.combat_turn = "player"
    mark_player_turn_start(hero)
    ensure_encounter_distance(hero, "goblin")
    swung, still = game.resolve_action(hero, "attack Goblin", goblin)
    assert still is not None or goblin.hp <= 0
    attack_beats = [
        beat for beat in (swung.resolution or {}).get("beats") or []
        if beat.get("kind") == "attack" and beat.get("actor") == "hero"
    ]
    assert attack_beats
    roll = attack_beats[0]["attack_roll"]
    assert attack_beats[0]["item_attack_bonus"] == 1
    if attack_beats[0]["outcome"] == "hit":
        assert attack_beats[0]["item_damage_bonus"] == 1
    assert roll["modifier"] > attack_beats[0]["item_attack_bonus"]
    assert any(f"(d20 +{roll['modifier']})" in line for line in swung.events)
