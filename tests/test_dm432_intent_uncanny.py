"""DM-4.3.2 — clause-aware negation + Uncanny Dodge resolution integrity."""

from __future__ import annotations

import random

from app.engine.combat_action_economy import FLAG_REACTION_USED
from app.engine.discoveries import clue_flag, location_slug
from app.engine.equipment import refresh_armor_class
from app.engine.intent import keyword_handler_gate, AMBIGUOUS, REJECTED
from app.engine.models import MonsterState, RollResult
from app.engine.reactive_spells import (
    PENDING_SHIELD_VS_ATTACK,
    PENDING_UNCANNY_DODGE,
    apply_pending_attack_damage,
    build_pending_attack_payload,
    has_pending_reaction,
)
from app.engine.service import GameEngine
from tests.test_spells import create_hero

RIVER = "The Underground River"


def _river_hero():
    game = GameEngine()
    hero = game.create_character(1, "Fixer", "human", "fighter")
    hero.location = RIVER
    hero.quest_flags[clue_flag(location_slug(RIVER))] = True
    return game, hero


def _orc() -> MonsterState:
    return MonsterState(
        name="Orc",
        hp=20,
        max_hp=20,
        armor_class=12,
        attack_bonus=3,
        damage="1d8+2",
        template_key="goblin",
    )


def _rogue(*, level: int = 5):
    game = GameEngine(random.Random(11))
    hero = create_hero("rogue", dexterity=16)
    hero.level = level
    hero.uncanny_dodge_available = level >= 5
    refresh_armor_class(hero)
    hero.in_combat = True
    hero.hp = 20
    hero.max_hp = 20
    return game, hero


def _pending_hit(**overrides):
    base = {
        "kind": PENDING_UNCANNY_DODGE,
        "monster_name": "Orc",
        "monster_key": "goblin",
        "label": "attack",
        "melee": True,
        "natural": 18,
        "attack_total": 22,
        "critical": False,
        "damage_dice": "1d8",
        "damage_bonus": 2,
    }
    base.update(overrides)
    return base


# --- Intent / negation -------------------------------------------------------


def test_same_family_contradiction_asks_clarification():
    for phrase in (
        "Don't secure the chain, but secure the chain",
        "Nechci použít úlomek, ale chci ho použít",
    ):
        gate = keyword_handler_gate(phrase)
        assert gate is not None and gate.kind == AMBIGUOUS, phrase


def test_refusal_then_alternate_asks_clarification():
    for phrase in (
        "Don't secure the chain, but inspect it",
        "Don't use the shard, but inspect the chain",
    ):
        gate = keyword_handler_gate(phrase)
        assert gate is not None and gate.kind == AMBIGUOUS, phrase
        game, hero = _river_hero()
        hero.inventory.append("Echo shard")
        before = dict(hero.quest_flags)
        inv = list(hero.inventory)
        result, _ = game.resolve_action(hero, phrase, None)
        assert not result.state_changed
        assert hero.quest_flags == before
        assert hero.inventory == inv


def test_pure_refusal_rejects_without_mutation():
    game, hero = _river_hero()
    result, _ = game.resolve_action(hero, "Don't secure the chain", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("river_chain_secured")
    assert keyword_handler_gate("Don't secure the chain").kind == REJECTED

    game2, hero2 = GameEngine(), GameEngine().create_character(1, "P", "human", "fighter")
    hero2.location = "The Whispering Cellar"
    hero2.quest_flags["cellar_panel_marked"] = True
    result2, _ = game2.resolve_action(hero2, "Nechci otevřít panel", None)
    assert not result2.state_changed
    assert not hero2.quest_flags.get("cellar_panel_opened")


def test_positive_secure_still_works():
    game, hero = _river_hero()

    def _pass(_c, skill, dc, **kwargs):
        return game.roll("1d20", 10), True, ""

    game.skill_check = _pass
    result, _ = game.resolve_action(hero, "Secure the chain", None)
    assert result.state_changed
    assert hero.quest_flags.get("river_chain_secured")


def test_inspect_with_trailing_secure_refusal_inspects_only():
    game, hero = _river_hero()
    result, _ = game.resolve_action(hero, "Inspect the chain, but don't secure it", None)
    assert not hero.quest_flags.get("river_chain_secured")
    joined = " ".join(result.events).casefold()
    assert "clar" not in joined and "mix" not in joined and "refusal" not in joined
    assert "chain" in joined or "ferry" in joined or "secure" in joined


# --- Uncanny damage beats ----------------------------------------------------


def test_uncanny_halves_even_and_odd_with_applied_beat():
    for raw, expected in ((8, 4), (7, 3)):
        game, hero = _rogue()
        hero.combat_turn = "reaction"
        monster = _orc()
        pending = _pending_hit()
        hero.combat_reaction_pending = dict(pending)

        def _fixed(dice, modifier=0, critical=False, _raw=raw):
            return RollResult(dice, (_raw - modifier,), modifier, _raw)

        game.roll = _fixed
        result, _ = game.resolve_action(hero, "uncanny dodge", monster)
        result = game._finalize_turn_result(result, character=hero, monster=monster)
        assert hero.hp == 20 - expected
        dmg_beat = next(b for b in result.resolution["beats"] if b.get("kind") == "attack" and b.get("damage"))
        assert dmg_beat["damage"]["total"] == raw
        assert dmg_beat["damage"]["applied"] == expected
        uncanny = next(b for b in result.resolution["beats"] if b.get("name") == "uncanny_dodge")
        assert uncanny["used"] is True
        assert uncanny["damage_rolled"] == raw
        assert uncanny["damage_applied"] == expected


def test_decline_uncanny_applies_full_damage():
    game, hero = _rogue()
    hero.combat_turn = "reaction"
    hero.combat_reaction_pending = _pending_hit()
    monster = _orc()

    def _fixed(dice, modifier=0, critical=False):
        return RollResult(dice, (6,), modifier, 6 + modifier)

    game.roll = _fixed
    hp_before = hero.hp
    result, _ = game.resolve_action(hero, "decline reaction", monster)
    result = game._finalize_turn_result(result, character=hero, monster=monster)
    assert hero.hp == hp_before - 8  # 6 + 2 bonus
    assert not has_pending_reaction(hero)
    uncanny = next(b for b in result.resolution["beats"] if b.get("name") == "uncanny_dodge")
    assert uncanny["declined"] is True


def test_rogue_below_5_and_non_rogue_cannot_uncanny():
    game, young = _rogue(level=4)
    young.uncanny_dodge_available = False
    events = game._resolve_enemy_hit_on_player(
        young, _orc(), "goblin", label="attack", melee=True,
        natural=17, attack_total=20, attack_advantage=False, attack_disadvantage=False,
    )
    assert not any("uncanny" in e.casefold() for e in events)
    assert young.combat_reaction_pending.get("kind") != PENDING_UNCANNY_DODGE

    game2 = GameEngine(random.Random(2))
    fighter = create_hero("fighter")
    fighter.level = 5
    fighter.uncanny_dodge_available = True
    fighter.in_combat = True
    fighter.combat_turn = "reaction"
    fighter.combat_reaction_pending = _pending_hit()
    result, _ = game2.resolve_action(fighter, "uncanny dodge", _orc())
    assert not result.state_changed


def test_uncanny_spends_reaction_and_blocks_second_use():
    game, hero = _rogue()
    hero.combat_turn = "reaction"
    hero.combat_reaction_pending = _pending_hit()
    monster = _orc()
    game.roll = lambda dice, modifier=0, critical=False: RollResult(dice, (4,), modifier, 4 + modifier)
    result, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert result.state_changed
    # After resolution the enemy turn completes into a fresh player turn (reaction refreshed).
    # Same-window double-spend: reopen pending with reaction already marked used.
    hero.combat_turn = "reaction"
    hero.combat_reaction_pending = _pending_hit()
    hero.combat_flags[FLAG_REACTION_USED] = True
    hp_before = hero.hp
    denied, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert not denied.state_changed
    assert hero.hp == hp_before


def test_pending_blocks_unrelated_and_enemy_turn_completes_once():
    game, hero = _rogue()
    hero.combat_turn = "reaction"
    hero.combat_reaction_pending = _pending_hit()
    monster = _orc()
    blocked, _ = game.resolve_action(hero, "attack the orc", monster)
    assert not blocked.state_changed
    assert has_pending_reaction(hero)

    game.roll = lambda dice, modifier=0, critical=False: RollResult(dice, (4,), modifier, 4 + modifier)
    result, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert result.state_changed
    assert not has_pending_reaction(hero)
    assert hero.combat_turn == "player"
    # One completion advances into the next player turn without double-applying the hit.
    assert hero.hp == 20 - 3  # (4+2)//2


def test_shield_decline_opens_uncanny_without_double_damage():
    game, hero = _rogue()
    hero.combat_turn = "reaction"
    pending = build_pending_attack_payload(
        monster=_orc(),
        monster_key="goblin",
        label="attack",
        melee=True,
        natural=18,
        attack_total=22,
        critical=False,
        damage_dice="1d8",
        damage_bonus=2,
    )
    pending["kind"] = PENDING_SHIELD_VS_ATTACK
    hero.combat_reaction_pending = pending
    monster = _orc()
    hp_before = hero.hp
    decline, _ = game.resolve_action(hero, "decline reaction", monster)
    assert decline.state_changed
    assert hero.hp == hp_before
    assert hero.combat_reaction_pending.get("kind") == PENDING_UNCANNY_DODGE

    game.roll = lambda dice, modifier=0, critical=False: RollResult(dice, (5,), modifier, 5 + modifier)
    result, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert result.state_changed
    assert hero.hp == hp_before - 3  # (5+2)//2 once — never full then half
    assert not has_pending_reaction(hero)


def test_rogue_l5_window_only_on_hit():
    game, hero = _rogue()
    monster = _orc()
    miss_events = game._resolve_enemy_hit_on_player(
        hero, monster, "goblin", label="attack", melee=True,
        natural=2, attack_total=5, attack_advantage=False, attack_disadvantage=False,
    )
    assert not has_pending_reaction(hero)
    assert not any("uncanny" in e.casefold() for e in miss_events)

    hit_events = game._resolve_enemy_hit_on_player(
        hero, monster, "goblin", label="attack", melee=True,
        natural=18, attack_total=22, attack_advantage=False, attack_disadvantage=False,
    )
    assert has_pending_reaction(hero)
    assert hero.combat_reaction_pending.get("kind") == PENDING_UNCANNY_DODGE
    assert any("uncanny" in e.casefold() for e in hit_events)
