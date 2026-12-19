"""Under-L3 XP prep chips must travel a legal first hop, not a dead non-adjacent route."""

from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def test_shrine_underlevel_xp_prep_uses_adjacent_first_hops():
    game = GameEngine()
    hero = game.create_character(1, "Route", "human", "fighter")
    hero.level = 2
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags.update(
        {
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
        }
    )
    pkg = build_scene_package(hero)
    ui_ids = [s["interaction_id"] for s in pkg.get("ui_suggestions", [])]
    assert "prep.seek_crypt_relic_via_route" in ui_ids
    assert "prep.seek_bandit_camp_via_route" in ui_ids
    by_id = {ix["interaction_id"]: ix for ix in pkg["interactions"]}
    crypt = by_id["prep.seek_crypt_relic_via_route"]
    bandit = by_id["prep.seek_bandit_camp_via_route"]
    assert crypt["suggested_action_text"] == "travel to The Vault of Echoes"
    assert bandit["suggested_action_text"] == "travel to The Goblin Market"

    result, _ = game.resolve_action(hero, crypt["suggested_action_text"], None)
    assert result.state_changed
    assert hero.location == "The Vault of Echoes"

    # Fresh hero — vault first descent may open combat and must not block the bandit hop proof.
    hero2 = game.create_character(2, "Route2", "human", "rogue")
    hero2.level = 2
    hero2.location = "The Shrine of the Forgotten"
    hero2.quest_flags.update(dict(hero.quest_flags))
    bandit_again = next(
        ix
        for ix in build_scene_package(hero2)["interactions"]
        if ix["interaction_id"] == "prep.seek_bandit_camp_via_route"
    )
    result, _ = game.resolve_action(hero2, bandit_again["suggested_action_text"], None)
    assert result.state_changed
    assert hero2.location == "The Goblin Market"
