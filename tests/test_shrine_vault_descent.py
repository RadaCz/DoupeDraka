"""After vault unlock, shrine Play/Map/Quests agree on a labeled Vault descent."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.locations import LOCATIONS, travel_allowed, visible_connections
from app.engine.models import CharacterState
from app.engine.service import GameEngine


def _shrine_vault_unlocked(*, level: int = 3):
    game = GameEngine()
    hero = game.create_character(1, "Descend", "human", "fighter")
    hero.level = level
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags.update(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
        }
    )
    return game, hero


def test_shrine_vault_graph_opens_only_when_unlocked():
    shrine = LOCATIONS["The Shrine of the Forgotten"]
    vault = LOCATIONS["The Vault of Echoes"]
    assert "The Vault of Echoes" in shrine.connections
    assert "The Shrine of the Forgotten" in vault.connections
    assert "The Vault of Echoes" not in visible_connections(
        "The Shrine of the Forgotten", {}
    )
    assert "The Vault of Echoes" in visible_connections(
        "The Shrine of the Forgotten", {"vault_unlocked": True}
    )
    assert travel_allowed("The Vault of Echoes", {"vault_unlocked": True})


def test_shrine_labeled_descent_matches_quests_and_lands_in_vault():
    game, hero = _shrine_vault_unlocked()
    pkg = build_scene_package(hero)
    descent = next(
        ix for ix in pkg["interactions"] if ix["interaction_id"] == "shrine.descend_to_vault"
    )
    assert descent["suggested_action_text"] == "travel to The Vault of Echoes"
    assert descent["label"] == "Descend into the Vault of Echoes"
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "descend" in blob and "vault" in blob
    assert pkg["quest_context"]["main_quest_step_id"] == "vault_first_descent"

    result, _ = game.resolve_action(hero, descent["suggested_action_text"], None)
    assert result.state_changed
    assert hero.location == "The Vault of Echoes"


def test_shrine_vault_descent_survives_reload():
    _game, hero = _shrine_vault_unlocked()
    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    restored.location = "The Shrine of the Forgotten"
    pkg = build_scene_package(restored)
    ids = {ix["interaction_id"] for ix in pkg["interactions"]}
    assert "shrine.descend_to_vault" in ids
    assert "The Vault of Echoes" in visible_connections(
        restored.location, restored.quest_flags
    )
