"""Chapter One places always expose scene furniture — not plate+verbs alone."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import build_scene_objects, build_scene_risks
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str, **flags):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_cellar_shows_sealed_panel_before_any_inspect():
    _game, hero = _hero("The Whispering Cellar")
    objs = build_scene_objects(hero)
    panel = next(o for o in objs if o["object_id"] == "cellar_stone_panel")
    assert panel["state"] == "sealed"
    assert panel["inspectable"] is True
    risks = build_scene_risks(hero)
    assert any(r["risk_id"] == "cellar_panel_sealed_draft" for r in risks)
    pkg = build_scene_package(hero)
    assert any(o["object_id"] == "cellar_stone_panel" for o in pkg["objects"])


def test_cellar_panel_state_tracks_mark_and_open():
    _game, hero = _hero("The Whispering Cellar", cellar_panel_marked=True)
    assert build_scene_objects(hero)[0]["state"] == "marked"
    hero.quest_flags["cellar_panel_opened"] = True
    panel = build_scene_objects(hero)[0]
    assert panel["state"] == "open"
    assert panel["inspectable"] is False


def test_shrine_offering_bowl_always_present():
    _game, hero = _hero("The Shrine of the Forgotten")
    objs = build_scene_objects(hero)
    bowl = next(o for o in objs if o["object_id"] == "shrine_offering_bowl")
    assert bowl["state"] == "full"
    assert bowl["inspectable"] is True


def test_market_stall_always_present():
    _game, hero = _hero("The Goblin Market")
    objs = build_scene_objects(hero)
    assert any(o["object_id"] == "market_nib_stall" for o in objs)


def test_bandit_camp_shows_bounty_and_wounded_furniture():
    _game, hero = _hero("The Bandit Camp")
    ids = {o["object_id"] for o in build_scene_objects(hero)}
    assert "bandit_bounty_notice" in ids
    assert "bandit_wounded_runner" in ids


def test_corridor_shows_wet_tracks_before_vault_fork():
    _game, hero = _hero("The Sunken Corridor")
    objs = build_scene_objects(hero)
    tracks = next(o for o in objs if o["object_id"] == "corridor_wet_tracks")
    assert tracks["state"] == "fresh"
    assert tracks["inspectable"] is True


def test_river_ferry_chain_visible_on_arrival():
    _game, hero = _hero("The Underground River")
    objs = build_scene_objects(hero)
    assert any(o["object_id"] == "river_ferry_chain" for o in objs)


def test_vault_shows_shrine_tag_keyring_before_study():
    _game, hero = _hero("The Vault of Echoes", vault_unlocked=True)
    objs = build_scene_objects(hero)
    keyring = next(o for o in objs if o["object_id"] == "vault_shrine_tag_keyring")
    assert keyring["state"] == "ominous"
    assert keyring["inspectable"] is True
    hero.quest_flags["disc_clue_vault_of_echoes"] = True
    studied = next(o for o in build_scene_objects(hero) if o["object_id"] == "vault_shrine_tag_keyring")
    assert studied["state"] == "studied"
    assert studied["inspectable"] is False


def test_environment_objects_survive_reload():
    _game, hero = _hero("The Whispering Cellar")
    before = build_scene_objects(hero)
    restored = decode_character_state(encode_character_state(asdict(hero)))
    game = GameEngine()
    again = game.create_character(2, "Reload", "human", "rogue")
    again.location = restored["location"]
    again.quest_flags.update(restored["quest_flags"])
    after = build_scene_objects(again)
    assert before[0]["object_id"] == after[0]["object_id"]
    assert before[0]["state"] == after[0]["state"]
