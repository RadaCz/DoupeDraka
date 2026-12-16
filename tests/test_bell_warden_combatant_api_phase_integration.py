"""API payload must expose boss_phase after Bell Warden crosses half HP (integration)."""

import random
from dataclasses import asdict

from app.api import character_api_payload
from app.engine.bell_warden_boss import BELL_CHORUS_DC
from app.engine.encounters import build_monster
from app.engine.models import MonsterState
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_pending_ability_choice_for_test


def _warden_fight_l5(game: GameEngine):
    hero = game.create_character(1, "Phase API", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True}
    hero.location = "The Bell Warden's Pit"
    for _ in range(3):
        game._grant_xp(hero, 100)
    resolve_pending_ability_choice_for_test(game, hero)
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = asdict(monster)
    hero.combat_turn = "player"
    return hero, monster


def _mock_wis_save_success():
    return SavingThrowResult(
        ability="wisdom",
        dc=BELL_CHORUS_DC,
        d20_roll=14,
        second_d20=None,
        ability_modifier=0,
        proficiency_bonus=2,
        proficient=False,
        total=14,
        modifier=0,
        success=True,
        advantage=False,
        disadvantage=False,
        source="monster ability",
        source_id="bell_warden_bell_chorus",
        lucky_note="",
        natural_1=False,
        natural_20=False,
    )


def test_bell_warden_combatant_carries_boss_phase_two_after_half_hp_hit(monkeypatch):
    """Mirrors chapter-one path: Warden at 26 HP, one hit to 14 HP sets phase II in API combatant."""
    game = GameEngine(random.Random(9))
    hero, monster = _warden_fight_l5(game)
    monster.hp = 26
    monster.armor_class = 5
    monkeypatch.setattr(game, "resolve_saving_throw", lambda _c, _r: _mock_wis_save_success())

    def fake_d20(_char, mod):
        from app.engine.models import RollResult

        return RollResult("1d20", (18,), mod, 18 + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)

    def fake_roll(expr, mod, critical=False):
        from app.engine.models import RollResult

        sides = 12 if "d12" in expr else 8
        return RollResult(expr, (sides,), mod, sides + mod)

    monkeypatch.setattr(game, "roll", fake_roll)

    result, active = game.resolve_action(hero, "attack", monster)
    assert any("Bell Chorus" in line or "Combat shift" in line for line in result.events), result.events

    assert hero.in_combat is True
    assert active is not None
    assert active.hp <= active.max_hp // 2
    assert active.boss_phase == 2
    assert hero.combat_flags.get("bell_warden_chorus_triggered")

    payload = character_api_payload(hero)
    combatant = payload["combatant"]
    assert combatant is not None
    assert combatant["boss_phase"] == 2
    assert combatant.get("template_key") == "bell_warden"
