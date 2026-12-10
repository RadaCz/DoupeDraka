"""Bandit Camp survey bounty → Market confront OPTIONS (survey is not a flavor dead end)."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.equipment import load_character_state
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_combat_action_for_simulation, sync_combatant


def _finish_open_combat(game: GameEngine, hero, monster: MonsterState | None) -> None:
    """Resolve an exploration-triggered encounter through the combat engine — no manual clear."""
    active = monster
    if active is None and hero.combatant:
        active = MonsterState(**hero.combatant)
    sync_combatant(hero, active)
    for _ in range(120):
        if not hero.in_combat:
            return
        if hero.hp <= 0:
            game._recover_from_combat_defeat(hero)
            hero.hp = max(hero.max_hp // 2, 1)
            hero.death_state = "alive"
            return
        hero.hp = max(hero.hp, hero.max_hp)
        if active is None and hero.combatant:
            active = MonsterState(**hero.combatant)
        name = active.name if active else "foe"
        _, active = resolve_combat_action_for_simulation(game, hero, f"attack {name}", active)
        sync_combatant(hero, active)


def test_bandit_survey_bounty_opens_follow_market_chip_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Bounty", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.quest_flags["vault_unlocked"] = True
    slug = location_slug(hero.location)
    hero.quest_flags[track_flag(slug)] = True

    result, monster = game.resolve_action(hero, "search The Bandit Camp", None)
    assert result.state_changed
    # Survey may roll into a random encounter — finish it via combat, then continue.
    if hero.in_combat or monster is not None:
        _finish_open_combat(game, hero, monster)
        assert not hero.in_combat

    assert hero.quest_flags.get(clue_flag(slug))
    assert hero.quest_flags.get("bandit_bounty_read")

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "bandit.follow_bounty_to_market" in ix_ids
    assert "bandit.read_bounty" not in ix_ids

    follow = next(
        row for row in pkg["interactions"] if row["interaction_id"] == "bandit.follow_bounty_to_market"
    )
    travel_text = follow.get("suggested_action_text") or "travel to The Goblin Market"
    travel, travel_monster = game.resolve_action(hero, travel_text, None)
    if hero.in_combat or travel_monster is not None:
        _finish_open_combat(game, hero, travel_monster)
    assert hero.location == "The Goblin Market", (
        f"expected Market after labeled follow travel; at {hero.location}; events={travel.events}"
    )

    market = build_scene_package(hero)
    assert market is not None
    assert "market.press_camp_bounty" in {row["interaction_id"] for row in market["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("bandit_bounty_read")
    assert restored.quest_flags.get(clue_flag(slug))
    assert restored.location == "The Goblin Market"
