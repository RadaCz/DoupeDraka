"""World continuity — Mara warning must shape the next river scene + survive reload."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import CORRIDOR, RIVER
from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine


def test_mara_warning_shapes_river_scene_after_travel_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Continuity", "human", "fighter")
    hero.location = CORRIDOR

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk.state_changed
    assert hero.quest_flags.get("mara_warned")
    assert any(
        row.get("fact_id") == "warning:mara:waterway_danger" for row in hero.campaign_facts
    )

    travel, _ = game.resolve_action(hero, "travel to The Underground River", None)
    assert travel.state_changed or hero.location == RIVER
    assert hero.location == RIVER

    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "mara" in facts and ("warning" in facts or "track" in facts or "flood" in facts)
    recall = pkg.get("campaign_recall") or []
    assert any(row.get("fact_id") == "warning:mara:waterway_danger" for row in recall)
    assert any("mara" in str(row.get("summary", "")).casefold() for row in recall)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("mara_warned")
    assert restored.location == RIVER
    restored_pkg = build_scene_package(restored)
    assert restored_pkg is not None
    restored_facts = " ".join(restored_pkg["description_facts"]).casefold()
    assert "mara" in restored_facts
    assert any(
        row.get("fact_id") == "warning:mara:waterway_danger"
        for row in recall_campaign_facts(restored, location=RIVER)
    )

    # Return to Mara — she remembers the warning (no second first-warn mutation).
    restored.location = CORRIDOR
    again, _ = game.resolve_action(restored, "talk to Mara", None)
    assert again is not None
    assert restored.quest_flags.get("mara_warned")
    joined = " ".join(again.events).casefold()
    assert "water" in joined or "river" in joined or "ferry" in joined or "stalk" in joined
