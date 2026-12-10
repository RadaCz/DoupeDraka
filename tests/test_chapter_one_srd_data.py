"""Chapter One P0 SRD data catalog (vertical slice #2) — keys only, no moral flow."""

from __future__ import annotations

from app.engine.chapter_one_srd_data import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS,
    CHAPTER_ONE_BANDIT_MONSTER_KEYS,
    CHAPTER_ONE_HEALING_POTION_ECONOMY,
    CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG,
    CHAPTER_ONE_MVP_CLASS_KEYS,
    FLAG_MC_BANDIT_OWED,
    FLAG_MC_REFUSED_BANDIT,
    HEALING_POTION_ITEM_KEY,
    MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS,
    MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS,
    MORAL_WOUNDED_BANDIT_PREFIX,
    MORAL_WOUNDED_BANDIT_PREFIX_FLAGS,
    MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS,
    MORAL_WOUNDED_BANDIT_SEEN_FLAG,
    chapter_one_mvp_class_playable,
    chapter_one_p0_monsters_registered,
    chapter_one_p0_summary,
    is_bandit_camp_social_skill,
    is_moral_wounded_bandit_quest_flag,
    normalize_chapter_one_mvp_class_key,
)
from app.engine.economy_balance import (
    ALTAR_COIN_HEAT_SURCHARGE_GP,
    BANDIT_OWED_POTION_SURCHARGE_GP,
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    FLAG_MC_BANDIT_OWED as ECON_FLAG_MC_BANDIT_OWED,
    HEALING_POTION_PRICE_GP,
    MARKET_BRASS_RUMOR_SURCHARGE_GP,
    VAULT_ABANDON_HEAT_SURCHARGE_GP,
)
from app.engine.encounters import BANDIT_CAPTAIN_TEMPLATE_KEYS
from app.engine.ruleset_v1 import MVP_CLASSES
from app.engine.skill_challenges import FLAG_EVIDENCE, SOCIAL_DC, STEALTH_DC


def test_skill_challenges_imports_p0_dcs_and_evidence_flag():
    assert STEALTH_DC == BANDIT_CAMP_STEALTH_DC
    assert SOCIAL_DC == BANDIT_CAMP_SOCIAL_DC
    assert FLAG_EVIDENCE == BANDIT_SHRINE_EVIDENCE_FLAG


def test_mvp_class_keys_match_ruleset_v1():
    assert CHAPTER_ONE_MVP_CLASS_KEYS == MVP_CLASSES
    assert CHAPTER_ONE_MVP_CLASS_KEYS == frozenset({"fighter", "rogue", "cleric", "wizard"})
    for key in ("Fighter", " ROGUE ", "wizard"):
        assert chapter_one_mvp_class_playable(normalize_chapter_one_mvp_class_key(key)) == (
            normalize_chapter_one_mvp_class_key(key) in MVP_CLASSES
        )
    assert not chapter_one_mvp_class_playable("barbarian")


def test_bandit_monsters_registered_and_dc_centralized():
    assert chapter_one_p0_monsters_registered()
    assert CHAPTER_ONE_BANDIT_MONSTER_KEYS == frozenset(
        {"bandit", "bandit_captain", "bandit_captain_alerted"}
    )
    assert CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS == BANDIT_CAPTAIN_TEMPLATE_KEYS
    assert BANDIT_CAMP_STEALTH_DC == 13
    assert BANDIT_CAMP_SOCIAL_DC == 14
    assert BANDIT_CAMP_STEALTH_SKILL_KEY == "Stealth"
    assert BANDIT_CAMP_SOCIAL_SKILL_KEYS == ("Persuasion", "Deception", "Intimidation")
    for skill in BANDIT_CAMP_SOCIAL_SKILL_KEYS:
        assert is_bandit_camp_social_skill(skill)
    assert not is_bandit_camp_social_skill("Stealth")


def test_healing_potion_and_moral_flag_catalog():
    eco = CHAPTER_ONE_HEALING_POTION_ECONOMY
    assert HEALING_POTION_ITEM_KEY == "healing_potion"
    assert eco["base_price_gp"] == HEALING_POTION_PRICE_GP
    assert eco["owed_flag"] == FLAG_MC_BANDIT_OWED == ECON_FLAG_MC_BANDIT_OWED == "mc_bandit_owed"
    assert eco["owed_surcharge_gp"] == BANDIT_OWED_POTION_SURCHARGE_GP
    assert eco["refuse_surcharge_gp"] == BANDIT_REFUSE_POTION_SURCHARGE_GP
    assert len(CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG) == 5
    surcharge_by_id = {row["id"]: row for row in CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG}
    assert surcharge_by_id["bandit_owed"]["gp"] == BANDIT_OWED_POTION_SURCHARGE_GP
    assert surcharge_by_id["bandit_refuse_heat"]["when_flag"] == FLAG_MC_REFUSED_BANDIT
    assert surcharge_by_id["altar_coin_heat"]["gp"] == ALTAR_COIN_HEAT_SURCHARGE_GP
    assert surcharge_by_id["vault_abandon_heat"]["gp"] == VAULT_ABANDON_HEAT_SURCHARGE_GP
    assert surcharge_by_id["market_brass_rumor_heat"]["gp"] == MARKET_BRASS_RUMOR_SURCHARGE_GP
    assert MORAL_WOUNDED_BANDIT_SEEN_FLAG == "mc_wounded_bandit_seen"
    assert MORAL_WOUNDED_BANDIT_SEEN_FLAG.startswith(MORAL_WOUNDED_BANDIT_PREFIX)
    assert MORAL_WOUNDED_BANDIT_PREFIX_FLAGS == frozenset({MORAL_WOUNDED_BANDIT_SEEN_FLAG})
    assert MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS == frozenset(
        {"mc_helped_bandit", "mc_refused_bandit"}
    )
    assert "mc_bandit_refuse_iou_collected" in MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS
    assert is_moral_wounded_bandit_quest_flag(MORAL_WOUNDED_BANDIT_SEEN_FLAG)
    assert is_moral_wounded_bandit_quest_flag("mc_bandit_slip_pressed")
    assert not is_moral_wounded_bandit_quest_flag("mc_altar_seen")
    assert BANDIT_SHRINE_EVIDENCE_FLAG == "bandit_shrine_evidence"
    summary = chapter_one_p0_summary()
    assert summary["bandit_camp_stealth_dc"] == 13
    assert set(summary["mvp_classes"]) == set(MVP_CLASSES)
    assert summary["healing_potion_surcharge_ids"] == [
        "bandit_owed",
        "bandit_refuse_heat",
        "altar_coin_heat",
        "vault_abandon_heat",
        "market_brass_rumor_heat",
    ]
    assert summary["moral_wounded_bandit_all_flags"] == sorted(MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS)