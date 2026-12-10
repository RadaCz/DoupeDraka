"""First cellar glance must carry class identity in scene facts (Play + reload)."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState
from app.engine.service import GameEngine


def test_each_class_sees_identity_fact_at_cellar_opening():
    game = GameEngine()
    expected = {
        "fighter": "as a fighter",
        "rogue": "as a rogue",
        "cleric": "as a cleric",
        "wizard": "as a wizard",
    }
    for klass, needle in expected.items():
        hero = game.create_character(10 + hash(klass) % 80, klass[:4], "human", klass)
        assert hero.location == "The Whispering Cellar"
        blob = " ".join(build_scene_package(hero)["description_facts"]).casefold()
        assert needle in blob
        assert "stone panel" in blob


def test_cellar_class_identity_survives_reload():
    game = GameEngine()
    hero = game.create_character(1, "Id", "human", "wizard")
    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    restored.location = "The Whispering Cellar"
    blob = " ".join(build_scene_package(restored)["description_facts"]).casefold()
    assert "as a wizard" in blob
