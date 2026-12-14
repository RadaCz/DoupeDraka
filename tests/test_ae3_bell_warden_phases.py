"""Sprint AE-3 — Bell Warden two-phase boss and Bell Chorus."""

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.engine.bell_warden_boss import (
    BELL_CHORUS_DC,
    COMBAT_FLAG_CHORUS_TRIGGERED,
    clear_bell_warden_combat_state,
    maybe_bell_warden_phase_transition,
)
from app.engine.chapter_one_prep import (
    COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE,
    FLAG_WARDEN_BELL_WEAKNESS,
    apply_bell_warden_weakness_advantage,
)
from app.engine.combat_reactions import spend_enemy_reaction
from app.engine.conditions import (
    DAZED_ID,
    apply_dazed_on_failed_save,
    has_condition,
    player_action_blocked,
    player_dazed,
)
from app.engine.encounters import build_monster
from app.engine.models import CharacterState, MonsterState
from app.engine.moral_choices import try_moral_choice
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_pending_ability_choice_for_test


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


def _warden_fight_setup():
    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True}
    hero.location = "The Bell Warden's Pit"
    for _ in range(3):
        game._grant_xp(hero, 100)
    resolve_pending_ability_choice_for_test(game, hero)
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = asdict(monster)
    return game, hero, monster


def test_phase_one_no_chorus_above_half_hp():
    game, hero, monster = _warden_fight_setup()
    monster.hp = 20
    events, facts = maybe_bell_warden_phase_transition(game, hero, monster)
    assert not events
    assert not facts
    assert not hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)


def test_chorus_triggers_once_at_half_hp(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.hp = 19
    monkeypatch.setattr(game, "resolve_saving_throw", lambda c, r: _mock_wis_save_success())
    events1, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    assert events1
    assert hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)
    assert monster.boss_phase == 2
    events2, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    assert not events2


def test_sage_lore_telegraphs_chorus(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    hero.quest_flags["sage_vault_toll_lore"] = True
    monster.hp = 19
    monkeypatch.setattr(game, "resolve_saving_throw", lambda c, r: _mock_wis_save_success())
    events, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    joined = " ".join(events).casefold()
    assert "vault lore" in joined or "chorus" in joined


def test_attack_triggers_chorus_at_half_hp(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.armor_class = 5
    monster.hp = 19
    hero.combat_turn = "player"
    monkeypatch.setattr(game, "resolve_saving_throw", lambda c, r: _mock_wis_save_success())

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        return RollResult("1d20", (15,), mod, 15 + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)

    def fake_roll(expr, mod, critical=False):
        from app.engine.models import RollResult

        return RollResult(expr, (1,), mod, max(1, 1 + mod))

    monkeypatch.setattr(game, "roll", fake_roll)
    events, _ = game.attack(hero, monster)
    assert hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)
    assert any("bell chorus" in line.casefold() for line in events)


def test_chorus_wis_save_dc_and_dazed_on_fail(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.hp = 19
    captured = {}

    def fake_save(_char, request):
        captured["ability"] = request.ability
        captured["dc"] = request.dc
        from app.engine.saving_throws import SavingThrowResult

        return SavingThrowResult(
            ability=request.ability,
            dc=request.dc,
            d20_roll=5,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=5,
            modifier=0,
            success=False,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", fake_save)
    events, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    assert captured["ability"] == "wisdom"
    assert captured["dc"] == BELL_CHORUS_DC
    assert player_dazed(hero)
    assert has_condition(hero, DAZED_ID)
    assert any("dazed" in line.casefold() for line in events)


def test_chorus_persists_after_encode_decode(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.hp = 18
    monkeypatch.setattr(game, "resolve_saving_throw", lambda c, r: _mock_wis_save_success())
    maybe_bell_warden_phase_transition(game, hero, monster)
    hero.combatant = asdict(monster)
    blob = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(blob))
    monster2 = MonsterState(**restored.combatant)
    events, _ = maybe_bell_warden_phase_transition(game, restored, monster2)
    assert not events
    assert restored.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)


def test_second_encounter_resets_chorus_and_phase_i(monkeypatch):
    """After a full kill, the next Bell Warden starts phase I and chorus can fire again."""
    game, hero, monster = _warden_fight_setup()
    monster.hp = 19
    monkeypatch.setattr(game, "resolve_saving_throw", lambda c, r: _mock_wis_save_success())
    maybe_bell_warden_phase_transition(game, hero, monster)
    assert monster.boss_phase == 2
    assert hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)
    game._on_monster_killed_in_combat(hero, monster, [])
    assert not hero.in_combat
    assert not hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)
    hero.combatant = None

    _result, monster2 = game.resolve_action(hero, "attack the Bell Warden", None)
    assert monster2 is not None
    assert monster2.boss_phase == 1
    assert not hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)
    monster2.hp = 19
    events, _ = maybe_bell_warden_phase_transition(game, hero, monster2)
    assert events
    assert monster2.boss_phase == 2


def test_clear_on_combat_end():
    game, hero, _monster = _warden_fight_setup()
    hero.combat_flags[COMBAT_FLAG_CHORUS_TRIGGERED] = True
    game._exit_combat(hero)
    assert not hero.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED)


def test_dazed_lasts_two_player_turn_closes():
    game, hero, _monster = _warden_fight_setup()
    hero.in_combat = True
    apply_dazed_on_failed_save(hero, "bell_warden_bell_chorus")
    assert hero.conditions[0]["duration_rounds"] == 2
    assert player_dazed(hero)
    assert not player_action_blocked(hero)
    game._close_player_combat_turn(hero)
    assert player_dazed(hero)
    assert hero.conditions[0]["duration_rounds"] == 1
    game._close_player_combat_turn(hero)
    assert not player_dazed(hero)
    assert not has_condition(hero, DAZED_ID)


def test_dazed_duration_survives_encode_decode():
    game, hero, _ = _warden_fight_setup()
    hero.in_combat = True
    apply_dazed_on_failed_save(hero, "test")
    game._close_player_combat_turn(hero)
    blob = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(blob))
    assert player_dazed(restored)
    assert restored.conditions[0]["duration_rounds"] == 1
    GameEngine(random.Random(1))._close_player_combat_turn(restored)
    assert not player_dazed(restored)


def test_dazed_gives_attack_disadvantage(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.armor_class = 30
    from app.engine.conditions import apply_dazed_on_failed_save

    apply_dazed_on_failed_save(hero, "bell_warden_bell_chorus")

    rolls = [18, 3]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    events, _ = game.attack(hero, monster)
    joined = " ".join(events).casefold()
    assert "disadvantage" in joined or rolls == []


def test_prep_echo_shard_first_attack_only(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True

    rolls = [2, 15]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    apply_bell_warden_weakness_advantage(hero, "bell_warden")
    assert hero.combat_flags.get(COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE)
    game.attack(hero, monster)
    assert hero.quest_flags.get("warden_bell_weakness_spent")


def test_prep_prisoner_blocks_reaction_round_one():
    game, hero, _ = _warden_fight_setup()
    hero.location = "The Vault of Echoes"
    try_moral_choice(hero, "free the prisoner")
    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, msg = spend_enemy_reaction(hero)
    assert not ok
    hero.combat_round = 2
    ok2, _ = spend_enemy_reaction(hero)
    assert ok2


def test_chapter_one_complete_after_boss(monkeypatch):
    game, hero, monster = _warden_fight_setup()
    monster.armor_class = 5
    monster.hp = 1
    hero.combat_turn = "player"

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        return RollResult("1d20", (20,), mod, 20 + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    events, _ = game.attack(hero, monster)
    assert monster.hp <= 0
    game._on_monster_killed_in_combat(hero, monster, list(events))
    assert hero.quest_flags.get("chapter_one_complete")
