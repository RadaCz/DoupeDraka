"""Action-outcome envelope: every public resolve path carries structured status."""

from app.engine.action_outcome import (
    STATUS_REJECTED,
    STATUS_RESOLVED,
    attach_action_outcome,
    infer_reason_code,
)
from app.engine.class_features import mark_player_turn_start
from app.engine.encounters import build_monster
from app.engine.models import TurnResult
from app.engine.service import GameEngine
import random


def test_infer_range_denied_reason():
    assert (
        infer_reason_code("Shortsword cannot reach — 60 ft away (melee reach 5 ft). Move closer first.")
        == "range_denied"
    )


def test_range_denial_has_structured_outcome_not_empty_resolution():
    game = GameEngine(random.Random(4))
    game.rng.randint = lambda a, b: 18 if b == 20 else 3
    hero = game.create_character(1, "V", "human", "fighter")
    monster = build_monster("normal", "goblin")
    hero.in_combat = True
    hero.combat_turn = "player"
    mark_player_turn_start(hero)
    hero.combat_distance_ft = 60
    result, out = game.resolve_action(hero, "attack", monster)
    assert result.action_rejected is True
    assert result.state_changed is False
    assert out is not None and out.hp == monster.hp
    assert result.resolution
    assert result.resolution.get("schema_version") == 1
    assert result.resolution.get("status") == STATUS_REJECTED
    assert result.resolution.get("reason_code") == "range_denied"
    assert result.resolution.get("player_message")
    beats = result.resolution.get("beats") or []
    assert beats and beats[0].get("kind") == "action_denied"


def test_hit_outcome_keeps_beats_and_resolved_status():
    game = GameEngine(random.Random(2))
    game.rng.randint = lambda a, b: 18 if b == 20 else 3
    hero = game.create_character(1, "V", "human", "fighter")
    monster = build_monster("normal", "goblin")
    starting_hp = monster.hp
    hero.in_combat = True
    hero.combat_turn = "player"
    mark_player_turn_start(hero)
    hero.combat_distance_ft = 0
    result, out = game.resolve_action(hero, "attack", monster)
    assert result.action_rejected is False
    assert result.resolution.get("status") == STATUS_RESOLVED
    assert result.resolution.get("schema_version") == 1
    beats = result.resolution.get("beats") or []
    assert any(beat.get("kind") == "attack" and beat.get("outcome") == "hit" for beat in beats)
    damaged_hp = out.hp if out is not None else monster.hp
    assert damaged_hp < starting_hp


def test_action_economy_denial_is_rejected_with_reason():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "V", "human", "fighter")
    monster = build_monster("normal", "goblin")
    hero.in_combat = True
    hero.combat_turn = "player"
    mark_player_turn_start(hero)
    hero.combat_distance_ft = 0
    # Spend the main action first, then try another attack.
    first, _ = game.resolve_action(hero, "attack", monster)
    assert first.action_rejected is False
    second, _ = game.resolve_action(hero, "attack", monster)
    assert second.action_rejected is True
    assert second.resolution.get("status") == STATUS_REJECTED
    assert second.resolution.get("reason_code") in {
        "action_already_used",
        "action_denied",
        "not_your_turn",
    }
    assert second.resolution.get("beats")


def test_attach_preserves_existing_dm_interpretation():
    result = TurnResult(
        "look around carefully?",
        ["Which direction do you search?"],
        False,
        action_rejected=True,
        resolution={"dm_interpretation": "clarification", "status": "clarification"},
    )
    attach_action_outcome(result, reason_code="needs_clarification")
    assert result.resolution["dm_interpretation"] == "clarification"
    assert result.resolution["status"] == "clarification"
    assert result.resolution["schema_version"] == 1


def test_skill_challenge_failure_emits_check_beat():
    """Failed skill checks are resolved outcomes with structured beats — not rejects."""
    from app.engine.turn_resolution import finalize_turn_resolution

    result = TurnResult(
        "sneak past the sentries",
        ["Stealth check: 8 vs DC 13 — failure.", "A sentry shouts."],
        True,
        save_facts={
            "skill": {
                "challenge_id": "bandit_stealth",
                "skill": "Stealth",
                "dc": 13,
                "total": 8,
                "success": False,
            }
        },
    )
    finalized = finalize_turn_resolution(result, [], character=None, monster=None)
    assert finalized.action_rejected is False
    assert finalized.resolution.get("status") == STATUS_RESOLVED
    beats = finalized.resolution.get("beats") or []
    assert any(
        beat.get("kind") == "check"
        and beat.get("skill") == "Stealth"
        and beat.get("success") is False
        for beat in beats
    )
