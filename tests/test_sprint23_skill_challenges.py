"""Sprint 23 — fail-closed resolution and Bandit Camp skill challenges."""

import random
from dataclasses import asdict

from app.engine.economy_balance import BANDIT_CAMP_EVIDENCE_GOLD_GP
from app.engine.equipment import load_character_state
from app.engine.models import MonsterState, RollResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_pending_ability_choice_for_test
from app.engine.skill_challenges import (
    BANDIT_CAMP,
    FLAG_EVIDENCE,
    FLAG_SOCIAL_DONE,
    FLAG_STEALTH_DONE,
)


def _camp_hero(klass: str = "rogue"):
    game = GameEngine(random.Random(23))
    hero = game.create_character(
        1,
        "Scout",
        "halfling" if klass == "rogue" else "human",
        klass,
        expertise_skills=["Stealth", "Deception"] if klass == "rogue" else None,
    )
    hero.location = BANDIT_CAMP
    return game, hero


def _snap(hero):
    return hero.gold, dict(hero.quest_flags), list(hero.inventory), hero.xp


def test_unknown_action_no_side_effects():
    game, hero = _camp_hero()
    before = _snap(hero)
    result, _ = game.resolve_action(hero, "dance the macarena wildly", None)
    assert not result.state_changed
    assert _snap(hero) == before


def test_talk_without_npc_no_check():
    game, hero = _camp_hero()
    before = hero.xp, hero.gold
    result, _ = game.resolve_action(hero, "talk to the empty air", None)
    assert not result.state_changed
    assert "Charisma check" not in " ".join(result.events)
    assert hero.xp == before[0] and hero.gold == before[1]


def test_bandit_stealth_success_awards_once(monkeypatch):  # noqa: ARG001
    from app.engine.chapter_one_progression import (
        BANDIT_EVIDENCE_STORY_XP,
        FLAG_BANDIT_EVIDENCE_XP,
    )

    game, hero = _camp_hero("rogue")

    def always_high(self, character, skill, dc):
        return RollResult("1d20", (18,), 5, 23), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_high)
    result, _ = game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert result.state_changed
    assert hero.quest_flags[FLAG_EVIDENCE]
    assert hero.quest_flags[FLAG_STEALTH_DONE]
    assert hero.quest_flags[FLAG_BANDIT_EVIDENCE_XP]
    assert hero.xp >= BANDIT_EVIDENCE_STORY_XP
    assert any("securing proof" in line.casefold() for line in result.events)
    gold = hero.gold
    xp_after = hero.xp
    again, _ = game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert not again.state_changed
    assert hero.gold == gold
    assert hero.xp == xp_after


def test_stealth_evidence_story_path_reaches_level_three_without_survey(monkeypatch):
    """Bell + vault route + evidence story XP + descent reaches L3 without vault search grind."""
    from app.engine.chapter_one_progression import FLAG_VAULT_DESCENT_STORY_XP
    from app.engine.quests import resolve_main_quest_step
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    game, hero = _camp_hero("rogue")

    def always_high(self, character, skill, dc):
        return RollResult("1d20", (18,), 5, 23), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_high)
    game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert hero.xp >= 50

    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["bell_found"] = True
    hero.quest_flags["bell_acquired"] = True
    if "Shrine bell" not in hero.inventory:
        hero.inventory.append("Shrine bell")
    resolve_main_quest_step(hero, "return", "return_bell", game._level_up)
    resolve_main_quest_step(hero, "talk", "accept_caldus", game._level_up)
    # 50 evidence + 30 bell + 50 vault route = 130 → L2 with 30 XP remaining
    assert hero.level >= 2
    assert hero.quest_flags.get("story_xp_vault_route_awarded")

    hero.location = "The Sunken Corridor"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_hint_given"] = True
    _, monster = game._travel(hero, "travel to The Vault of Echoes")
    while monster and monster.hp > 0:
        _, monster = resolve_combat_action_for_simulation(
            game, hero, f"attack {monster.name}", monster
        )
    assert hero.quest_flags[FLAG_VAULT_DESCENT_STORY_XP]
    assert hero.level >= 3


def test_intimidation_fighter_talk_chip_rolls_intimidation(monkeypatch):
    """When Deception is untrained but Intimidation is proficient, the talk chip must match."""
    from app.director.scene_package import build_scene_package
    from app.engine.skill_challenges import (
        preferred_bandit_social_action,
        preferred_bandit_social_skill,
    )

    game, hero = _camp_hero("fighter")
    hero.skill_proficiencies = ["Athletics", "Acrobatics", "Intimidation", "Survival"]
    assert preferred_bandit_social_action(hero) == "intimidate the bandit captain"
    assert preferred_bandit_social_skill(hero) == "Intimidation"

    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "bandit.bluff_captain"
    )
    assert chip["action"] == "intimidate the bandit captain"

    seen: list[str] = []

    def capture(self, character, skill, dc):
        seen.append(skill)
        return RollResult("1d20", (18,), 2, 20), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    result, _ = game.resolve_action(hero, chip["action"], None)
    assert result.state_changed
    assert seen == ["Intimidation"]
    assert hero.quest_flags[FLAG_EVIDENCE]
    assert hero.quest_flags[FLAG_SOCIAL_DONE]


def test_default_rogue_talk_chip_stays_deception():
    from app.director.scene_package import build_scene_package
    from app.engine.skill_challenges import preferred_bandit_social_action

    _, hero = _camp_hero("rogue")
    assert "Deception" in hero.skill_proficiencies
    assert preferred_bandit_social_action(hero) == "bluff the bandit captain"
    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "bandit.bluff_captain"
    )
    assert chip["action"] == "bluff the bandit captain"


def test_bandit_stealth_fail_allows_social_path(monkeypatch):
    game, hero = _camp_hero()

    def fail_then_pass(self, character, skill, dc):
        if skill == "Stealth":
            return RollResult("1d20", (3,), 0, 3), False, ""
        return RollResult("1d20", (17,), 2, 19), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", fail_then_pass)
    fail, _ = game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert fail.state_changed
    assert hero.quest_flags.get("bandit_camp_alerted")
    assert not hero.quest_flags.get(FLAG_EVIDENCE)
    ok, _ = game.resolve_action(hero, "bluff the bandit captain", None)
    assert ok.state_changed
    assert hero.quest_flags[FLAG_EVIDENCE]
    assert hero.quest_flags[FLAG_SOCIAL_DONE]


def test_bandit_captain_fail_forward_allows_level_one_attack():
    """Both skill paths spent → underleveled fail-forward starts the alerted captain."""
    from app.director.scene_package import build_scene_package
    from app.engine.encounters import MONSTERS, monster_allowed_for_character

    game, hero = _camp_hero("fighter")
    assert hero.level == 1
    hero.quest_flags[FLAG_STEALTH_DONE] = True
    hero.quest_flags[FLAG_SOCIAL_DONE] = True
    assert monster_allowed_for_character(hero, "bandit_captain")
    ids = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "bandit.attack_captain" in ids
    result, monster = game.resolve_action(hero, "attack the bandit captain", None)
    assert result.state_changed
    assert hero.in_combat
    assert monster is not None
    assert monster.template_key == "bandit_captain_alerted"
    assert monster.name == "Alerted bandit captain"
    assert monster.max_hp == 14
    assert monster.armor_class == 12
    assert monster.attack_bonus == 2
    assert monster.damage == "1d6"
    assert monster.reward_xp == 80
    assert MONSTERS["bandit_captain"].hp == 28
    assert MONSTERS["bandit_captain"].armor_class == 15
    assert any("rattled" in line.casefold() for line in result.events)


def test_voluntary_captain_fight_available_before_skill_paths():
    """Fighter steel is a real camp approach — no Stealth/Deception tax before the chip."""
    from app.director.scene_package import build_scene_package
    from app.engine.encounters import (
        bandit_camp_captain_fail_forward,
        bandit_camp_captain_fight_allowed,
        monster_allowed_for_character,
    )

    game, hero = _camp_hero("fighter")
    assert hero.level == 1
    assert not hero.quest_flags.get(FLAG_STEALTH_DONE)
    assert not hero.quest_flags.get(FLAG_SOCIAL_DONE)
    assert bandit_camp_captain_fight_allowed(hero)
    assert not bandit_camp_captain_fail_forward(hero)
    assert monster_allowed_for_character(hero, "bandit_captain")

    ordered = build_scene_package(hero)["ui_suggestions"]
    ids = [row["interaction_id"] for row in ordered]
    assert "bandit.attack_captain" in ids
    assert "bandit.sneak_sentries" in ids
    # Soft approaches stay ahead until spent; steel is available but not forced first.
    assert ids.index("bandit.sneak_sentries") < ids.index("bandit.attack_captain")

    result, monster = game.resolve_action(hero, "attack the bandit captain", None)
    assert result.state_changed
    assert hero.in_combat
    assert monster is not None
    assert monster.template_key == "bandit_captain_alerted"
    joined = " ".join(result.events).casefold()
    assert "force the fight" in joined
    assert "failed infiltration" not in joined

    from app.engine.skill_challenges import bandit_captain_defeat_rewards

    reward_lines = bandit_captain_defeat_rewards(hero, defeated_key="bandit_captain_alerted")
    assert reward_lines
    assert hero.quest_flags.get(FLAG_EVIDENCE)
    # Evidence already seized — camp waiver closes.
    hero.in_combat = False
    hero.combatant = None
    assert not monster_allowed_for_character(hero, "bandit_captain")

    hero.location = "The Whispering Cellar"
    assert not monster_allowed_for_character(hero, "bandit_captain")
    away, away_monster = game.resolve_action(hero, "attack the bandit captain", None)
    assert not away.state_changed
    assert away_monster is None


def test_bandit_fail_forward_still_requires_camp_for_waiver():
    from app.engine.encounters import monster_allowed_for_character

    game, hero = _camp_hero("fighter")
    hero.quest_flags[FLAG_STEALTH_DONE] = True
    hero.quest_flags[FLAG_SOCIAL_DONE] = True
    assert monster_allowed_for_character(hero, "bandit_captain")

    hero.location = "The Whispering Cellar"
    assert not monster_allowed_for_character(hero, "bandit_captain")
    away, away_monster = game.resolve_action(hero, "attack the bandit captain", None)
    assert not away.state_changed
    assert away_monster is None


def test_bandit_captain_fail_forward_uses_full_captain_at_tier_gate():
    game, hero = _camp_hero("fighter")
    hero.quest_flags[FLAG_STEALTH_DONE] = True
    hero.quest_flags[FLAG_SOCIAL_DONE] = True
    for _ in range(5):
        game._grant_xp(hero, 100)
    resolve_pending_ability_choice_for_test(game, hero)
    assert hero.level >= 3
    result, monster = game.resolve_action(hero, "attack the bandit captain", None)
    assert result.state_changed
    assert monster is not None
    assert monster.template_key == "bandit_captain"
    assert monster.name == "Bandit captain"
    assert monster.max_hp == 28
    assert monster.armor_class == 15
    assert monster.attack_bonus == 5
    assert monster.damage == "1d8+3"
    assert monster.reward_xp == 150


def test_bandit_captain_combat_awards_without_duplication():
    game, hero = _camp_hero("fighter")
    hero.quest_flags[FLAG_STEALTH_DONE] = True
    hero.quest_flags[FLAG_SOCIAL_DONE] = True
    for _ in range(3):
        game._grant_xp(hero, 100)
    # High d20 for player hits; minimal damage dice so the captain fight survives the sim loop.
    game.rng.randint = lambda a, b: 20 if a == 1 and b == 20 else a
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    _, captain = resolve_combat_action_for_simulation(game, hero, "attack the bandit captain", None)
    for _ in range(60):
        if not hero.in_combat and hero.quest_flags.get(FLAG_EVIDENCE):
            break
        if captain is None and not hero.in_combat:
            _, monster = resolve_combat_action_for_simulation(game, hero, "attack the bandit captain", None)
            captain = monster
            continue
        if captain is None:
            break
        if captain.hp <= 0:
            break
        _, captain = resolve_combat_action_for_simulation(game, hero, f"attack {captain.name}", captain)
    assert hero.quest_flags[FLAG_EVIDENCE]
    assert hero.gold >= BANDIT_CAMP_EVIDENCE_GOLD_GP
    before_gold = hero.gold
    # Simulate duplicate defeat hook
    from app.engine.skill_challenges import bandit_captain_defeat_rewards

    assert not bandit_captain_defeat_rewards(hero)
    assert hero.gold == before_gold


def test_alerted_captain_defeat_awards_evidence_once():
    from app.engine.chapter_one_progression import FLAG_BANDIT_EVIDENCE_XP
    from app.engine.encounters import build_monster
    from app.engine.skill_challenges import bandit_captain_defeat_rewards

    game, hero = _camp_hero("fighter")
    hero.quest_flags[FLAG_STEALTH_DONE] = True
    hero.quest_flags[FLAG_SOCIAL_DONE] = True
    hero.in_combat = True
    alerted = build_monster("normal", "bandit_captain_alerted")
    assert alerted.template_key == "bandit_captain_alerted"
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, alerted, events)
    assert hero.quest_flags[FLAG_EVIDENCE]
    assert hero.quest_flags[FLAG_BANDIT_EVIDENCE_XP]
    assert "Shrine goods ledger" in hero.inventory
    assert hero.gold >= BANDIT_CAMP_EVIDENCE_GOLD_GP
    assert any("bandit captain falls" in line.casefold() for line in events)
    assert any("securing proof" in line.casefold() for line in events)
    before_gold = hero.gold
    before_xp = hero.xp
    assert not bandit_captain_defeat_rewards(hero, defeated_key="bandit_captain_alerted")
    assert hero.gold == before_gold
    assert hero.xp == before_xp


def test_camp_bandit_kill_does_not_award_captain_evidence():
    """Any camp kill used to grant the ledger — only captain templates may."""
    from app.engine.encounters import build_monster
    from app.engine.skill_challenges import bandit_captain_defeat_rewards

    game, hero = _camp_hero("fighter")
    hero.in_combat = True
    bandit = build_monster("normal", "bandit")
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, bandit, events)
    assert not hero.quest_flags.get(FLAG_EVIDENCE)
    assert "Shrine goods ledger" not in hero.inventory
    assert "bandit captain falls" not in " ".join(events).casefold()
    assert not bandit_captain_defeat_rewards(hero, defeated_key="bandit")


def test_alerted_captain_fail_forward_fair_for_level_one_fighter():
    """Monte Carlo: L1 fighter should usually win the alerted fail-forward captain."""
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    wins = 0
    trials = 40
    for seed in range(trials):
        game = GameEngine(random.Random(seed))
        hero = game.create_character(1, "A", "human", "fighter")
        hero.location = BANDIT_CAMP
        hero.quest_flags[FLAG_STEALTH_DONE] = True
        hero.quest_flags[FLAG_SOCIAL_DONE] = True
        _, monster = resolve_combat_action_for_simulation(
            game, hero, "attack the bandit captain", None
        )
        if hero.quest_flags.get(FLAG_EVIDENCE) and hero.hp > 0:
            wins += 1
            continue
        assert hero.in_combat
        assert monster is not None
        assert monster.template_key == "bandit_captain_alerted"
        for _ in range(80):
            if not hero.in_combat or hero.location != BANDIT_CAMP or hero.hp <= 0:
                break
            mon = MonsterState(**hero.combatant) if hero.combatant else None
            if mon is None:
                break
            if hero.second_wind_available and hero.hp <= max(4, hero.max_hp // 2) and hero.combat_turn == "player":
                resolve_combat_action_for_simulation(game, hero, "use second wind", mon)
                if not hero.in_combat or hero.location != BANDIT_CAMP:
                    break
                mon = MonsterState(**hero.combatant) if hero.combatant else mon
            if (
                hero.hp <= 4
                and hero.combat_turn == "player"
                and any("potion" in item.casefold() for item in hero.inventory)
            ):
                resolve_combat_action_for_simulation(game, hero, "drink healing potion", mon)
                if not hero.in_combat or hero.location != BANDIT_CAMP:
                    break
                mon = MonsterState(**hero.combatant) if hero.combatant else mon
            if hero.combat_turn != "player":
                break
            resolve_combat_action_for_simulation(game, hero, f"attack {mon.name}", mon)
        if hero.quest_flags.get(FLAG_EVIDENCE) and hero.hp > 0:
            wins += 1
    assert wins >= 32, f"alerted captain too hard for L1 fighter: {wins}/{trials}"


def test_skill_challenge_evidence_survives_db_payload_roundtrip(monkeypatch):
    """MERGED item 7 master 23 — skill challenge outcomes survive API/DB payload reload."""
    from app.db import decode_character_state, encode_character_state
    from app.engine.chapter_one_progression import FLAG_BANDIT_EVIDENCE_XP
    from app.engine.economy_balance import BANDIT_CAMP_EVIDENCE_GOLD_GP

    game, hero = _camp_hero()
    gold_before = hero.gold

    def win(self, character, skill, dc):
        return RollResult("1d20", (16,), 3, 19), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", win)
    game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert hero.quest_flags[FLAG_STEALTH_DONE]
    assert hero.quest_flags[FLAG_BANDIT_EVIDENCE_XP]
    assert hero.gold == gold_before + BANDIT_CAMP_EVIDENCE_GOLD_GP

    payload = encode_character_state(asdict(hero))
    decoded = decode_character_state(payload)
    decoded["quest_flags"].pop(FLAG_EVIDENCE, None)
    restored = load_character_state(decoded)

    assert restored.quest_flags.get(FLAG_EVIDENCE)
    assert restored.quest_flags.get(FLAG_STEALTH_DONE)
    assert restored.quest_flags.get(FLAG_BANDIT_EVIDENCE_XP)
    assert restored.gold == hero.gold
    assert "Shrine goods ledger" in restored.inventory
    fact_ids = {str(row.get("fact_id")) for row in (restored.campaign_facts or [])}
    assert "evidence:hero:bandit_ledger_secured" in fact_ids

    again, _ = game.resolve_action(restored, "sneak past the bandit sentries", None)
    assert not again.state_changed
    assert any("secured proof" in line.casefold() for line in again.events)


def test_proficiency_raises_stealth_total(monkeypatch):
    game, hero = _camp_hero("rogue")
    captured = {}

    def capture(self, character, skill, dc):
        captured["mod"] = self.skill_modifier(character, skill)
        return RollResult("1d20", (10,), captured["mod"], 10 + captured["mod"]), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    game.resolve_action(hero, "sneak past the bandit sentries", None)
    game_plain = GameEngine(random.Random(1))
    plain = game_plain.create_character(1, "F", "human", "fighter")
    plain.location = BANDIT_CAMP
    mod_plain = game_plain.skill_modifier(plain, "Stealth")
    assert captured["mod"] > mod_plain
