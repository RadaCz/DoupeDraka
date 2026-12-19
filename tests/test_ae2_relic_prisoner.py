"""Sprint AE-2 — crypt relic chain, echo shard, vault prisoner payoff."""

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.engine.chapter_one_prep import (
    COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE,
    FLAG_WARDEN_BELL_WEAKNESS,
    FLAG_WARDEN_WEAKNESS_SPENT,
    apply_bell_warden_weakness_advantage,
    consume_bell_warden_weakness,
    try_echo_shard_vault,
)
from app.engine.combat_effects import try_vault_hazard, VAULT_HAZARD_FLAG
from app.engine.combat_reactions import spend_enemy_reaction
from app.engine.crypt_relic import (
    FLAG_CLAIMED,
    FLAG_SARCOPHAGUS_INSPECTED,
    FLAG_SHADOW_SPAWNED,
    preferred_relic_study_action,
    preferred_relic_study_skill,
    try_crypt_relic_action,
)
from app.engine.encounters import build_monster, monster_template_key
from app.engine.models import CharacterState
from app.engine.moral_choices import try_moral_choice
from app.engine.service import GameEngine


def test_crypt_inspect_sets_flag():
    game = GameEngine()
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Forgotten Crypt"
    result, _ = try_crypt_relic_action(game, hero, "inspect the cracked sarcophagus", game._level_up)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SARCOPHAGUS_INSPECTED)
    assert not hero.quest_flags.get(FLAG_CLAIMED)


def test_crypt_inspect_after_echo_silence_does_not_reopen_relic_hunt():
    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags["echo_ward_complete"] = True
    hero.quest_flags["echo_ward_silenced"] = True
    result, monster = try_crypt_relic_action(
        game, hero, "inspect the cracked sarcophagus", game._level_up
    )
    assert monster is None
    assert result.state_changed
    joined = " ".join(result.events).casefold()
    assert "echo shard glows" not in joined
    assert "study the relic" not in joined
    assert "empty" in joined or "gone" in joined
    assert not hero.quest_flags.get(FLAG_CLAIMED)


def test_crypt_ui_suggestions_after_echo_silence_omit_relic_hunt():
    from app.director.chapter_one_scenes import suggestions_for_crypt
    from app.director.scene_package import build_scene_package

    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags.update(
        {
            "echo_ward_complete": True,
            "echo_ward_silenced": True,
            "crypt_sarcophagus_inspected": True,
            "chapter_one_complete": True,
        }
    )
    iids = {chip.interaction_id for chip in suggestions_for_crypt(hero)}
    assert "crypt.investigate_relic" not in iids
    assert "crypt.revisit_claw_marks_after_echo" in iids
    assert "crypt.revisit_sarcophagus_after_echo" in iids
    pkg = build_scene_package(hero)
    ui = {row["interaction_id"] for row in pkg["ui_suggestions"]}
    assert "crypt.investigate_relic" not in ui


def test_crypt_scene_after_echo_silence_does_not_advertise_relic_hunt():
    from app.director.chapter_one_catalog import build_available_interactions, build_description_facts
    from app.director.scene_package import build_scene_package

    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags.update(
        {
            "echo_ward_complete": True,
            "echo_ward_silenced": True,
            "crypt_sarcophagus_inspected": True,
            "chapter_one_complete": True,
        }
    )
    facts = " ".join(build_description_facts(hero)).casefold()
    assert "echo shard glows" not in facts
    assert "study them before taking" not in facts
    assert "empty" in facts or "gone" in facts or "spent" in facts
    labels = {row["label"] for row in build_available_interactions(hero)}
    assert "Study the echo relic" not in labels
    assert "Study the claw marks on the lid" in labels
    pkg = build_scene_package(hero)
    assert pkg is not None
    sarc = next(o for o in pkg["objects"] if o["object_id"] == "crypt_sarcophagus")
    assert sarc["state"] == "spent"


def test_crypt_skill_success_grants_rewards():
    game = GameEngine()
    hero = game.create_character(1, "Sage", "human", "wizard")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] = True
    start_gold = hero.gold
    monkey = game.skill_check

    def always_pass(char, skill, dc, **kw):
        from app.engine.models import RollResult

        return RollResult("1d20", (20,), 0, 20 + game.skill_modifier(char, skill)), True, ""

    game.skill_check = always_pass  # type: ignore[method-assign]
    result, monster = try_crypt_relic_action(game, hero, "investigate the relic", game._level_up)
    game.skill_check = monkey  # type: ignore[method-assign]
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_CLAIMED)
    assert hero.gold == start_gold + 15
    assert hero.xp == 10
    assert any("Echo shard" in item for item in hero.inventory)


def test_cleric_relic_chip_rolls_history_not_investigation():
    """Default cleric is History-trained, not Investigation — the study chip must match."""
    from app.director.scene_package import build_scene_package

    game = GameEngine()
    hero = game.create_character(1, "Sera", "human", "cleric")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] = True
    assert "History" in hero.skill_proficiencies
    assert "Investigation" not in hero.skill_proficiencies
    assert preferred_relic_study_action(hero) == "recall the relic's history"
    assert preferred_relic_study_skill(hero) == "History"

    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "crypt.investigate_relic"
    )
    assert chip["action"] == "recall the relic's history"

    seen: list[str] = []

    def capture_check(char, skill, dc, **kw):
        from app.engine.models import RollResult

        seen.append(skill)
        return RollResult("1d20", (20,), 0, 20 + game.skill_modifier(char, skill)), True, ""

    monkeypatch_skill = game.skill_check
    game.skill_check = capture_check  # type: ignore[method-assign]
    result, monster = try_crypt_relic_action(game, hero, chip["action"], game._level_up)
    game.skill_check = monkeypatch_skill  # type: ignore[method-assign]
    assert monster is None
    assert result.state_changed
    assert seen == ["History"]
    assert hero.quest_flags.get(FLAG_CLAIMED)


def test_crypt_fail_spawns_shadow_once(monkeypatch):
    """One shadow spawn per save; after defeat or relocation player can retry skill at the crypt."""
    game = GameEngine(random.Random(28))
    hero = game.create_character(1, "F", "human", "fighter")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] = True

    def always_fail(char, skill, dc, **kw):
        from app.engine.models import RollResult

        return RollResult("1d20", (1,), 0, 1), False, ""

    monkeypatch.setattr(game, "skill_check", always_fail)
    result, monster = try_crypt_relic_action(game, hero, "investigate the relic", game._level_up)
    assert result.state_changed
    assert monster is not None
    assert monster_template_key(monster) == "shadow"
    assert hero.quest_flags.get(FLAG_SHADOW_SPAWNED)
    assert not hero.quest_flags.get(FLAG_CLAIMED)

    # Initiative-backed open can wound or relocate before the player clears combat.
    hero.in_combat = False
    hero.combatant = None
    if hero.location != "The Forgotten Crypt":
        hero.location = "The Forgotten Crypt"
    result2, monster2 = try_crypt_relic_action(game, hero, "investigate the relic", game._level_up)
    assert result2 is not None
    assert monster2 is None
    assert "try the skill challenge again" in result2.events[1].casefold()


def test_echo_shard_use_without_item_rejected():
    game = GameEngine()
    hero = game.create_character(1, "H", "human", "fighter")
    hero.location = "The Vault of Echoes"
    result = try_echo_shard_vault(hero, "use echo shard on the bells")
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)


def test_echo_shard_consumed_and_weakness_flag():
    from app.campaign_facts import fact_recall_line

    game = GameEngine()
    hero = game.create_character(1, "H", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.inventory.append("Echo shard")
    result = try_echo_shard_vault(hero, "use echo shard on the bells")
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert "Echo shard" not in hero.inventory
    fact_ids = {row.get("fact_id") for row in (hero.campaign_facts or [])}
    assert "prep:vault:echo_shard_bell_weakness" in fact_ids
    assert any("echo shard" in (fact_recall_line(row) or "").casefold() for row in hero.campaign_facts)


def test_bell_warden_first_attack_advantage(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = {"name": monster.name, "template_key": "bell_warden"}

    rolls = [1, 18]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    events, _ = game.attack(hero, monster)
    assert hero.quest_flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
    assert any("advantage" in line.casefold() or "hit" in line.casefold() for line in events)

    rolls2 = [10, 10]
    rolls = rolls2

    def fake2(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake2)
    hero.combat_flags.pop(COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE, None)
    game.attack(hero, monster)
    assert rolls2  # single die — weakness already spent


def test_bell_weakness_uses_dedicated_combat_flag():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    hero.combat_flags["attack_advantage"] = True
    hero.combat_flags["hidden"] = True
    applied = apply_bell_warden_weakness_advantage(hero, "bell_warden")
    assert applied
    assert hero.combat_flags.get(COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE)
    assert hero.combat_flags.get("attack_advantage") is True


def test_goblin_attack_does_not_consume_bell_weakness_combat_flag(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "R", "human", "rogue")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    hero.combat_flags["hidden"] = True
    hero.combat_flags["attack_advantage"] = True
    monster = build_monster("normal", "goblin")

    rolls = [3, 17]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    game.attack(hero, monster)
    assert not hero.quest_flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
    assert not hero.combat_flags.get(COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE)


def test_bell_weakness_advantage_outcome_on_first_hit(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = {"name": monster.name, "template_key": "bell_warden"}
    monster.armor_class = 5

    rolls = [4, 18]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    game._begin_turn_resolution()
    events, _ = game.attack(hero, monster)
    assert hero.quest_flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
    joined = " ".join(events).casefold()
    assert "hit" in joined and "advantage" in joined
    assert rolls == []
    attack_beats = [b for b in game._resolution_beats if b.get("kind") == "attack"]
    assert attack_beats, "first Warden strike must record an attack beat"
    roll = attack_beats[0]["attack_roll"]
    assert roll.get("advantage") is True
    assert roll.get("natural") == 18
    assert roll.get("second_d20") == 4
    assert attack_beats[0].get("advantage_sources") == ["bell_weakness"]


def test_bell_weakness_advantage_visible_on_miss_beat(monkeypatch):
    """Optional Echo spend still surfaces structured advantage when the first strike misses."""
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = {"name": monster.name, "template_key": "bell_warden"}
    monster.armor_class = 30

    rolls = [2, 5]

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        v = rolls.pop(0)
        return RollResult("1d20", (v,), mod, v + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    game._begin_turn_resolution()
    events, _ = game.attack(hero, monster)
    assert hero.quest_flags.get(FLAG_WARDEN_WEAKNESS_SPENT)
    assert any("miss" in line.casefold() for line in events)
    attack_beats = [b for b in game._resolution_beats if b.get("kind") == "attack"]
    assert attack_beats
    roll = attack_beats[0]["attack_roll"]
    assert roll.get("advantage") is True
    assert roll.get("second_d20") == 2
    assert attack_beats[0].get("advantage_sources") == ["bell_weakness"]


def test_consume_bell_weakness_only_clears_bell_flag():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "rogue")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    hero.combat_flags[COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE] = True
    hero.combat_flags["attack_advantage"] = True
    consume_bell_warden_weakness(hero, "bell_warden")
    assert hero.combat_flags.get("attack_advantage") is True
    assert COMBAT_FLAG_BELL_WARDEN_WEAKNESS_ADVANTAGE not in hero.combat_flags


def test_weakness_not_on_goblin(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    monster = build_monster("normal", "goblin")

    def fake_d20(char, mod):
        from app.engine.models import RollResult

        return RollResult("1d20", (10,), mod, 10 + mod), ""

    monkeypatch.setattr(game, "_d20_check", fake_d20)
    game.attack(hero, monster)
    assert not hero.quest_flags.get(FLAG_WARDEN_WEAKNESS_SPENT)


def test_prisoner_freed_persists_and_blocks_round_one_after_save():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.location = "The Vault of Echoes"
    try_moral_choice(hero, "free the prisoner")
    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    blob = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(blob))
    restored.combat_round = 1
    restored.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, msg = spend_enemy_reaction(restored)
    assert not ok
    assert msg
    restored.combat_round = 2
    ok2, _ = spend_enemy_reaction(restored)
    assert ok2


def test_prisoner_freed_blocks_reaction_round_one():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags["mc_freed_prisoner"] = True
    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, msg = spend_enemy_reaction(hero)
    assert not ok
    assert "scribe" in msg.casefold()
    hero.combat_round = 2
    ok2, _ = spend_enemy_reaction(hero)
    assert ok2


def test_abandoned_prisoner_raises_vault_hazard_dc(monkeypatch):
    """Captive chips require first stones first — abandon's DC+2 lands on the guilt tremor."""
    from app.engine.combat_effects import VAULT_GUILT_HAZARD_FLAG

    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "F", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags.pop(VAULT_HAZARD_FLAG, None)
    hero.quest_flags.pop(VAULT_GUILT_HAZARD_FLAG, None)

    captured: dict = {}
    real_resolve = __import__("app.engine.combat_effects", fromlist=["resolve_save_effect"]).resolve_save_effect

    def spy_resolve(engine, character, definition):
        captured["dc"] = definition.dc
        captured["source_id"] = definition.source_id
        return real_resolve(engine, character, definition)

    monkeypatch.setattr("app.engine.combat_effects.resolve_save_effect", spy_resolve)

    first = try_vault_hazard(game, hero, "search the vault")
    assert first is not None
    assert hero.quest_flags.get(VAULT_HAZARD_FLAG)
    assert captured["dc"] == 13
    assert captured["source_id"] == "vault_falling_stones"

    hero.quest_flags["mc_abandoned_prisoner"] = True
    guilt = try_vault_hazard(game, hero, "search the vault")
    assert guilt is not None
    assert hero.quest_flags.get(VAULT_GUILT_HAZARD_FLAG)
    assert captured["dc"] == 15
    assert captured["source_id"] == "vault_guilt_stones"
    assert any("prisoner" in line.casefold() for line in guilt[0])
    assert any("dc increased" in line.casefold() for line in guilt[0])


def test_moral_prisoner_branches_exclusive():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.location = "The Vault of Echoes"
    try_moral_choice(hero, "free the prisoner")
    assert hero.quest_flags.get("mc_freed_prisoner")
    assert not hero.quest_flags.get("mc_abandoned_prisoner")


def test_ae2_flags_encode_decode():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.quest_flags.update(
        {
            FLAG_WARDEN_BELL_WEAKNESS: True,
            FLAG_WARDEN_WEAKNESS_SPENT: True,
            "mc_freed_prisoner": True,
            FLAG_SARCOPHAGUS_INSPECTED: True,
        }
    )
    blob = encode_character_state(asdict(hero))
    restored = decode_character_state(blob)
    for key in (
        FLAG_WARDEN_BELL_WEAKNESS,
        FLAG_WARDEN_WEAKNESS_SPENT,
        "mc_freed_prisoner",
        FLAG_SARCOPHAGUS_INSPECTED,
    ):
        assert restored["quest_flags"].get(key)