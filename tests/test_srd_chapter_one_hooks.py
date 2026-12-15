"""CI kotva: Chapter One hooks JSON ↔ engine constants (no dual authority on spine keys)."""

from __future__ import annotations

import inspect
import json
import random
import re
from pathlib import Path

from app.engine.character_creation import SKILL_ABILITIES
from app.engine.chapter_one_srd_data import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT,
    CHAPTER_ONE_BANDIT_MONSTER_KEYS,
    CHAPTER_ONE_MVP_CLASS_KEYS,
    FLAG_BANDIT_CAMP_ALERTED,
    FLAG_BANDIT_CAPTAIN_STASH_LOOTED,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
    HEALING_POTION_ITEM_KEY,
)
from app.engine.models import RollResult
from app.engine.service import GameEngine
from app.engine import skill_challenges as skill_challenges_module
from app.engine.srd_chapter_one_facts import (
    BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS,
    BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS,
    BANDIT_CAPTAIN_FULL_TEMPLATE_KEY,
    BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    NIB_BELL_SOCIAL_DC,
    hooks_flag_keys_match_python_constants,
)

REPO = Path(__file__).resolve().parents[1]
HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"
ABILITY_SCORES_PATH = REPO / "data" / "srd" / "srd51_ability_scores.json"
SRD_SKILLS_PATH = REPO / "data" / "srd" / "srd51_skills.json"
_SRD_SKILL_ABILITY_RE = re.compile(
    r"\b(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)\s*\(",
    re.IGNORECASE,
)


def _srd_skill_bullets_for_ability(entry_key: str) -> set[str]:
    payload = json.loads(ABILITY_SCORES_PATH.read_text(encoding="utf-8"))
    body = payload["entries"][entry_key]["body"]
    if entry_key == "charisma":
        # PDF extract runs skill bullets into following prose; keep only the skill list preamble.
        body = body.partition("Sometimes")[0]
    return {part.strip() for part in body.replace("•", "\n").split("\n") if part.strip()}


def _srd_pin_ability_for_skill(skill_name: str) -> str | None:
    skills = json.loads(SRD_SKILLS_PATH.read_text(encoding="utf-8"))["skills"]
    slug = skill_name.casefold()
    match = _SRD_SKILL_ABILITY_RE.search(skills[slug]["description"])
    return match.group(1).casefold() if match else None


def _bandit_camp_hero(dex_score: int) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(101))
    hero = game.create_character(1, "Scout", "human", "fighter")
    hero.abilities["dexterity"] = dex_score
    hero.abilities["charisma"] = 10
    hero.skill_proficiencies = []
    hero.location = CHAPTER_ONE_BANDIT_CAMP_LOCATION
    return game, hero


def test_chapter_one_hooks_json_exists_and_schema():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "chapter_one_engine_hooks_v1"
    assert HOOKS_PATH.stat().st_size > 200


def test_bandit_camp_hooks_match_engine_constants():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["bandit_camp"]
    assert data["location"] == CHAPTER_ONE_BANDIT_CAMP_LOCATION
    assert data["stealth_dc"] == BANDIT_CAMP_STEALTH_DC == 13
    assert data["social_dc"] == BANDIT_CAMP_SOCIAL_DC == 14
    assert tuple(data["social_skills"]) == BANDIT_CAMP_SOCIAL_SKILL_KEYS
    assert data["stealth_skill"] == BANDIT_CAMP_STEALTH_SKILL_KEY
    assert data["evidence_flag"] == BANDIT_SHRINE_EVIDENCE_FLAG
    assert data["stealth_done_flag"] == FLAG_BANDIT_STEALTH_CHALLENGE_DONE
    assert data["social_done_flag"] == FLAG_BANDIT_SOCIAL_CHALLENGE_DONE
    assert data["alerted_flag"] == FLAG_BANDIT_CAMP_ALERTED
    assert data["captain_stash_looted_flag"] == FLAG_BANDIT_CAPTAIN_STASH_LOOTED


def test_goblin_market_bell_check_uses_its_own_scene_dc():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["goblin_market"]
    assert data["nib_bell_social_dc"] == NIB_BELL_SOCIAL_DC == 12


def test_bandit_captain_combat_hooks_match_encounters_catalog():
    combat = CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT
    assert combat["full_template_key"] == BANDIT_CAPTAIN_FULL_TEMPLATE_KEY == "bandit_captain"
    assert combat["underlevel_template_key"] == BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY
    assert frozenset(combat["fail_forward_done_flags"]) == BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS
    assert BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS == frozenset(
        {FLAG_BANDIT_STEALTH_CHALLENGE_DONE, FLAG_BANDIT_SOCIAL_CHALLENGE_DONE}
    )


def test_p0_bandit_monsters_and_mvp_classes_from_hooks():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))
    assert frozenset(data["p0_bandit_monsters"]) == CHAPTER_ONE_BANDIT_MONSTER_KEYS
    assert frozenset(data["mvp_classes"]) == CHAPTER_ONE_MVP_CLASS_KEYS


def test_healing_potion_item_key_hooks():
    potion = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["healing_potion"]
    assert potion["item_key"] == HEALING_POTION_ITEM_KEY == "healing_potion"
    assert potion["pin_equipment_index"] == "potion-of-healing"


def test_economy_surcharge_flag_vocabulary_matches_python():
    assert hooks_flag_keys_match_python_constants()


def test_bandit_camp_skill_mechanics_skeleton_enforced():
    """Hooks, chapter_one_srd_data, and skill_challenges must stay one SRD spine (DCs, skills, abilities)."""
    hooks = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["bandit_camp"]
    assert hooks["stealth_dc"] == skill_challenges_module.STEALTH_DC == BANDIT_CAMP_STEALTH_DC == 13
    assert hooks["social_dc"] == skill_challenges_module.SOCIAL_DC == BANDIT_CAMP_SOCIAL_DC == 14
    assert hooks["social_dc_alerted_bonus"] == BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS == 2
    assert BANDIT_CAMP_STEALTH_SKILL_KEY == hooks["stealth_skill"] == "Stealth"
    assert BANDIT_CAMP_SOCIAL_SKILL_KEYS == tuple(hooks["social_skills"])
    assert skill_challenges_module.FLAG_STEALTH_DONE == hooks["stealth_done_flag"]
    assert skill_challenges_module.FLAG_SOCIAL_DONE == hooks["social_done_flag"]

    dex_skills = _srd_skill_bullets_for_ability("dexterity")
    assert BANDIT_CAMP_STEALTH_SKILL_KEY in dex_skills
    assert SKILL_ABILITIES[BANDIT_CAMP_STEALTH_SKILL_KEY] == "dexterity"
    cha_skills = _srd_skill_bullets_for_ability("charisma")
    assert set(BANDIT_CAMP_SOCIAL_SKILL_KEYS) <= cha_skills
    for social in BANDIT_CAMP_SOCIAL_SKILL_KEYS:
        assert SKILL_ABILITIES[social] == "charisma"
        pin_ability = _srd_pin_ability_for_skill(social)
        assert pin_ability in (None, "charisma")

    resolver_src = inspect.getsource(skill_challenges_module.try_skill_challenge)
    assert "engine.skill_check" in resolver_src
    assert ".roll(" not in resolver_src


def test_bandit_camp_stealth_uses_d20_plus_modifier_not_flat_d20(monkeypatch):
    """Bandit stealth must route through skill_check (d20 + ability/proficiency), not a flat d20 total."""
    roll_modifiers: list[int] = []
    check_lines: list[str] = []

    def fixed_d20_roll(self, expr, mod, critical=False):
        assert expr == "1d20"
        roll_modifiers.append(mod)
        natural = 12
        return RollResult(expr, (natural,), mod, natural + mod)

    monkeypatch.setattr(GameEngine, "roll", fixed_d20_roll)

    low_game, low_hero = _bandit_camp_hero(8)
    low_result, _ = low_game.resolve_action(low_hero, "sneak past the bandit sentries", None)
    high_game, high_hero = _bandit_camp_hero(18)
    high_result, _ = high_game.resolve_action(high_hero, "sneak past the bandit sentries", None)

    check_lines.extend(line for line in low_result.events if line.startswith("Stealth check:"))
    check_lines.extend(line for line in high_result.events if line.startswith("Stealth check:"))
    assert len(check_lines) == 2
    assert "vs DC 13" in check_lines[0]
    assert "vs DC 13" in check_lines[1]

    low_mod = low_game._checks.skill_modifier(low_hero, "Stealth")
    high_mod = high_game._checks.skill_modifier(high_hero, "Stealth")
    assert roll_modifiers[:2] == [low_mod, high_mod]
    assert high_mod > low_mod
    assert f"Stealth check: {12 + low_mod} vs DC 13" in check_lines[0]
    assert f"Stealth check: {12 + high_mod} vs DC 13" in check_lines[1]
