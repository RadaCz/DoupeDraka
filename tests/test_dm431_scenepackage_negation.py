"""DM-4.3.1 — ScenePackage special-location merge + keyword negation hardening."""

from __future__ import annotations

from app.director.chapter_one_scenes import CRYPT, SHRINE, VAULT
from app.director.scene_package import build_scene_package
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.service import GameEngine

BANDIT = "The Bandit Camp"


def _hero(location: str):
    game = GameEngine()
    hero = game.create_character(1, "Fixer", "human", "fighter")
    hero.location = location
    return game, hero


def _exhaust(hero, location: str | None = None):
    loc = location or hero.location
    slug = location_slug(loc)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True


def _suggestion_actions(pkg) -> list[str]:
    return [s["action"] for s in pkg["ui_suggestions"]]


def test_exhausted_shrine_keeps_special_chips_and_adds_travel():
    _, hero = _hero(SHRINE)
    _exhaust(hero)
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    actions = _suggestion_actions(pkg)
    ids = {s["interaction_id"] for s in pkg["ui_suggestions"]}
    assert "shrine.speak_caldus" in ids or any("Caldus" in a for a in actions)
    assert any("Sunken Corridor" in a or "Goblin Market" in a for a in actions)
    survey = next(s for s in pkg["ui_suggestions"] if s["interaction_id"] == "explore.survey")
    forward = [s for s in pkg["ui_suggestions"] if s["interaction_id"] != "explore.survey"]
    assert forward
    assert max(s["priority"] for s in forward) > survey["priority"]


def test_vault_travel_respects_unlock_gate():
    _, locked = _hero(VAULT)
    # Player somehow in vault without unlock should still not offer Pit if locked —
    # visible_connections filters by vault_unlocked for destinations.
    locked.quest_flags["vault_unlocked"] = False
    pkg_locked = build_scene_package(locked)
    actions_locked = _suggestion_actions(pkg_locked)
    assert not any("Bell Warden" in a for a in actions_locked)

    _, open_vault = _hero(VAULT)
    open_vault.quest_flags["vault_unlocked"] = True
    _exhaust(open_vault)
    pkg = build_scene_package(open_vault)
    actions = _suggestion_actions(pkg)
    assert any("Sunken Corridor" in a for a in actions)
    assert any("Bell Warden" in a or "Forgotten Crypt" in a for a in actions)
    # Specialized survey demoted when travel exists
    survey = next(s for s in pkg["ui_suggestions"] if s["interaction_id"] == "explore.survey")
    assert any(s["priority"] > survey["priority"] for s in pkg["ui_suggestions"] if s["interaction_id"] != "explore.survey")


def test_crypt_after_relic_offers_travel_not_only_survey():
    _, hero = _hero(CRYPT)
    _exhaust(hero)
    hero.quest_flags["crypt_relic_claimed"] = True
    pkg = build_scene_package(hero)
    actions = _suggestion_actions(pkg)
    assert any("Vault of Echoes" in a or "Underground River" in a for a in actions)
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert any(i.startswith("travel.to_") for i in ids)


def test_bandit_still_has_dm43_travel():
    _, hero = _hero(BANDIT)
    _exhaust(hero)
    pkg = build_scene_package(hero)
    assert any("Goblin Market" in s["action"] for s in pkg["ui_suggestions"])


def test_negation_english_and_czech_refusals():
    game, hero = _hero("The Underground River")
    hero.quest_flags[clue_flag(location_slug("The Underground River"))] = True
    hero.inventory.append("Echo shard")

    for phrase in (
        "don't secure the ferry chain",
        "I don't want to use the Echo shard",
        "Nechci použít úlomek",
    ):
        before = dict(hero.quest_flags)
        inv_before = list(hero.inventory)
        result, _ = game.resolve_action(hero, phrase, None)
        assert not result.state_changed, phrase
        assert hero.quest_flags == before
        assert hero.inventory == inv_before


def test_negation_panel_czech():
    game, hero = _hero("The Whispering Cellar")
    hero.quest_flags["cellar_panel_marked"] = True
    result, _ = game.resolve_action(hero, "Nechci otevřít panel", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("cellar_panel_opened")


def test_contradictory_refusal_and_request_asks_clarification():
    game, hero = _hero("The Underground River")
    hero.quest_flags[clue_flag(location_slug("The Underground River"))] = True
    hero.inventory.append("Echo shard")
    result, _ = game.resolve_action(
        hero, "Don't use the shard, but inspect the chain", None
    )
    assert not result.state_changed
    joined = " ".join(result.events).casefold()
    assert "refusal" in joined or "one clear" in joined or "mix" in joined
    assert "Echo shard" in hero.inventory
    assert not hero.quest_flags.get("river_shard_parted")
    assert not hero.quest_flags.get("river_chain_secured")


def test_positive_secure_still_works():
    game, hero = _hero("The Underground River")
    hero.quest_flags[clue_flag(location_slug("The Underground River"))] = True

    def _pass(_c, skill, dc, **kwargs):
        return game.roll("1d20", 10), True, ""

    game.skill_check = _pass
    result, _ = game.resolve_action(hero, "secure the ferry chain", None)
    assert result.state_changed
    assert hero.quest_flags.get("river_chain_secured")
