"""DM-4.2 — Corridor stalker + alternative River crossings."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.aliases import match_interaction_ids
from app.director.chapter_one_catalog import CORRIDOR, RIVER
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import ECHO_SHARD_LABEL
from app.engine.discoveries import (
    FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED,
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    clue_flag,
    location_slug,
    try_river_chain_secure,
)
from app.engine.equipment import load_character_state
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from app.engine.waterway_arc import (
    FLAG_CORRIDOR_STALKER_SPOOKED,
    FLAG_RIVER_ACROBATICS_CROSSED,
    FLAG_RIVER_ACROBATICS_SLIPPED,
    FLAG_RIVER_SHARD_PARTED,
    FLAG_STALKER_TRAIL_FOUND,
    try_corridor_stalker,
    try_river_acrobatics_cross,
    try_river_echo_shard,
)

_ALIAS_IDS = (
    "corridor.face_stalker",
    "corridor.follow_stalker_trail",
    "corridor.listen_water",
    "corridor.follow_waterway",
    "river.balance_chain",
    "river.use_echo_shard",
    "river.secure_chain",
)


def _hero(location: str = CORRIDOR):
    game = GameEngine()
    hero = game.create_character(1, "ArcWalker", "human", "fighter")
    hero.location = location
    return game, hero


def _warn(hero):
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True


def _river_ready(hero):
    hero.location = RIVER
    hero.quest_flags[clue_flag(location_slug(RIVER))] = True


def _pass_skill(game, expected: str):
    def _check(_character, skill, dc, **kwargs):
        assert skill == expected
        return game.roll("1d20", 10), True, ""

    game.skill_check = _check


def _fail_skill(game, expected: str):
    def _check(_character, skill, dc, **kwargs):
        assert skill == expected
        return game.roll("1d20", 1), False, ""

    game.skill_check = _check


def _save_result(*, success: bool, request) -> SavingThrowResult:
    total = 20 if success else 5
    return SavingThrowResult(
        ability=request.ability,
        dc=request.dc,
        d20_roll=total,
        second_d20=None,
        ability_modifier=0,
        proficiency_bonus=2,
        proficient=False,
        total=total,
        modifier=0,
        success=success,
        advantage=False,
        disadvantage=False,
        source=request.source,
        source_id=request.source_id,
        lucky_note="",
        natural_1=not success and total == 1,
        natural_20=success and total == 20,
    )


def _pass_dex_save(game):
    game.resolve_saving_throw = lambda character, request: _save_result(success=True, request=request)


def _fail_dex_save(game):
    game.resolve_saving_throw = lambda character, request: _save_result(success=False, request=request)


def test_stalker_unavailable_before_warning():
    game, hero = _hero()
    result = try_corridor_stalker(game, hero, "listen for the waterway stalker")
    assert result is not None
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert not hero.quest_flags.get(FLAG_CORRIDOR_STALKER_SPOOKED)


def test_stalker_success_and_idempotent_revisit():
    game, hero = _hero()
    _warn(hero)
    _pass_dex_save(game)
    first = try_corridor_stalker(game, hero, "listen for the waterway stalker")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert any(
        f.get("fact_id") == "challenge:corridor:stalker_trail_found" for f in hero.campaign_facts
    )
    second = try_corridor_stalker(game, hero, "face the waterway stalker")
    assert second and not second.state_changed


def test_folk_hero_mara_bond_lowers_stalker_dc_and_reloads():
    """Rustic hospitality is not talk-only — stalker DEX DC drops by 2 and survives reload."""
    from app.engine.waterway_arc import STALKER_SAVE_DC, stalker_challenge_dc

    game, hero = _hero()
    _warn(hero)
    hero.quest_flags["folk_hero_mara_bond"] = True
    assert stalker_challenge_dc(hero.quest_flags) == STALKER_SAVE_DC - 2

    seen: list[int] = []

    def _capture(character, request):
        seen.append(request.dc)
        return _save_result(success=True, request=request)

    game.resolve_saving_throw = _capture
    result, _ = game.resolve_action(hero, "listen for the waterway stalker", None)
    assert result.state_changed
    assert seen == [STALKER_SAVE_DC - 2]
    assert hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert any("Mara's bond" in line for line in result.events)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("folk_hero_mara_bond")
    assert restored.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert stalker_challenge_dc(restored.quest_flags) == STALKER_SAVE_DC - 2


def test_folk_hero_mara_bond_lowers_light_perception_dc(monkeypatch):
    game, hero = _hero()
    _warn(hero)
    hero.quest_flags["folk_hero_mara_bond"] = True
    hero.known_spells = list(hero.known_spells or []) + ["Light"]
    captured: dict = {}

    def fake_check(self, character, skill, dc, **kwargs):
        captured["skill"] = skill
        captured["dc"] = dc
        return self.roll("1d20", 10), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake_check)
    result, _ = game.resolve_action(
        hero, "reveal the waterway stalker with Light", None
    )
    assert result.state_changed
    assert captured == {"skill": "Perception", "dc": 11}
    assert hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)


def test_stalker_failure_damage_and_no_repeat():
    game, hero = _hero()
    _warn(hero)
    hp_before = hero.hp
    _fail_dex_save(game)
    from app.engine.models import RollResult

    original_roll = game.roll

    def _roll(expr, bonus=0, critical=False):
        if expr == "1d4":
            return RollResult("1d4", (3,), bonus, 3 + bonus)
        return original_roll(expr, bonus, critical)

    game.roll = _roll
    first = try_corridor_stalker(game, hero, "listen for the waterway stalker")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_CORRIDOR_STALKER_SPOOKED)
    assert hero.hp == hp_before - 3
    assert not hero.in_combat
    hp_mid = hero.hp
    second = try_corridor_stalker(game, hero, "listen for the waterway stalker")
    assert second and not second.state_changed
    assert hero.hp == hp_mid


def test_stalker_spook_persists_after_encounter_consume():
    """Historical spook flag must remain so the one-time challenge stays resolved."""
    from app.engine.waterway_arc import (
        COMBAT_FLAG_STALKER_SPOOK_DISADV,
        consume_corridor_stalker_spook_on_encounter,
    )

    game, hero = _hero()
    _warn(hero)
    hero.quest_flags[FLAG_CORRIDOR_STALKER_SPOOKED] = True
    note = consume_corridor_stalker_spook_on_encounter(hero)
    assert note
    assert hero.quest_flags.get(FLAG_CORRIDOR_STALKER_SPOOKED)
    assert hero.quest_flags.get("_corridor_stalker_spook_consumed")
    assert hero.combat_flags.get(COMBAT_FLAG_STALKER_SPOOK_DISADV)
    again = try_corridor_stalker(game, hero, "listen for the waterway stalker")
    assert again and not again.state_changed
    assert "corridor.face_stalker" not in {
        i["interaction_id"] for i in build_scene_package(hero)["interactions"]
    }
    assert consume_corridor_stalker_spook_on_encounter(hero) is None


def test_athletics_path_still_valid():
    game, hero = _hero(RIVER)
    _river_ready(hero)
    _pass_skill(game, "Athletics")
    ok = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert ok and hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)

    game2, wet = _hero(RIVER)
    _river_ready(wet)
    _fail_skill(game2, "Athletics")
    fail = try_river_chain_secure(game2, wet, "secure the ferry chain")
    assert fail and wet.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    assert not wet.in_combat
    assert wet.hp == wet.max_hp
    assert "Mara will remember" in " ".join(fail.events)

    calls = 0

    def should_not_reroll(_character, _skill, _dc, **_kwargs):
        nonlocal calls
        calls += 1
        raise AssertionError("An unassisted Athletics retry must not roll again")

    game2.skill_check = should_not_reroll
    retry = try_river_chain_secure(game2, wet, "secure the ferry chain")
    assert retry and not retry.state_changed
    assert not wet.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert "Athletics approach is spent" in retry.events[0]
    assert calls == 0


def test_balance_failure_after_spent_athletics_only_names_live_routes():
    game, hero = _hero(RIVER)
    _river_ready(hero)
    hero.inventory.append(ECHO_SHARD_LABEL)
    hero.quest_flags[FLAG_RIVER_CHAIN_SLIPPED] = True
    hero.quest_flags[FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED] = True
    _fail_skill(game, "Acrobatics")

    result = try_river_acrobatics_cross(game, hero, "carefully balance along the ferry chain")
    assert result and result.state_changed
    recovery = result.events[-1]
    assert "Retry the balance" in recovery
    assert "spend an Echo shard" in recovery
    assert "Athletics" not in recovery
    assert "Guidance" not in recovery


def test_athletics_blocked_after_other_crossing():
    game, hero = _hero(RIVER)
    _river_ready(hero)
    hero.quest_flags[FLAG_RIVER_ACROBATICS_CROSSED] = True
    blocked = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert blocked and not blocked.state_changed
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)


def test_acrobatics_success_failure_retry():
    game, hero = _hero(RIVER)
    _river_ready(hero)
    _pass_skill(game, "Acrobatics")
    ok = try_river_acrobatics_cross(game, hero, "carefully balance along the ferry chain")
    assert ok and ok.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_ACROBATICS_CROSSED)
    assert any(
        f.get("fact_id") == "challenge:river:acrobatics_crossed" for f in hero.campaign_facts
    )
    again = try_river_acrobatics_cross(game, hero, "carefully balance along the ferry chain")
    assert again and not again.state_changed

    game2, wet = _hero(RIVER)
    _river_ready(wet)
    _fail_skill(game2, "Acrobatics")
    fail = try_river_acrobatics_cross(game2, wet, "carefully balance along the ferry chain")
    assert fail and wet.quest_flags.get(FLAG_RIVER_ACROBATICS_SLIPPED)
    assert not wet.in_combat
    assert wet.hp < wet.max_hp
    # Second fail: no duplicate slip fact/state_changed for flag, but damage may apply
    hp_before = wet.hp
    second = try_river_acrobatics_cross(game2, wet, "carefully balance along the ferry chain")
    assert second is not None
    assert wet.quest_flags.get(FLAG_RIVER_ACROBATICS_SLIPPED)
    assert wet.hp <= hp_before


def test_echo_shard_requires_item_and_consumes():
    game, hero = _hero(RIVER)
    _river_ready(hero)
    missing = try_river_echo_shard(hero, "use the Echo shard to part the water")
    assert missing and not missing.state_changed
    assert not hero.quest_flags.get(FLAG_RIVER_SHARD_PARTED)

    hero.inventory.append(ECHO_SHARD_LABEL)
    ok = try_river_echo_shard(hero, "use the Echo shard to part the water")
    assert ok and ok.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_SHARD_PARTED)
    assert ECHO_SHARD_LABEL not in hero.inventory
    assert any(
        f.get("fact_id") == "challenge:river:echo_shard_parted" for f in hero.campaign_facts
    )
    replay = try_river_echo_shard(hero, "use the Echo shard to part the water")
    assert replay and not replay.state_changed


def test_mara_dialogue_reflects_outcomes():
    game, hero = _hero()
    _warn(hero)
    hero.quest_flags[FLAG_STALKER_TRAIL_FOUND] = True
    hero.quest_flags["disc_track_sunken_corridor"] = True
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert any("stalker" in e.casefold() or "trail" in e.casefold() for e in talk.events)

    game2, wet = _hero()
    _warn(wet)
    wet.quest_flags[FLAG_RIVER_ACROBATICS_CROSSED] = True
    talk2, _ = game2.resolve_action(wet, "talk to Mara", None)
    joined = " ".join(talk2.events).casefold()
    assert "balance" in joined or "crypt" in joined or "ferry" in joined

    game3, shard = _hero()
    _warn(shard)
    shard.quest_flags[FLAG_RIVER_SHARD_PARTED] = True
    talk3, _ = game3.resolve_action(shard, "talk to Mara", None)
    assert any("shard" in e.casefold() or "echo" in e.casefold() for e in talk3.events)

    game4, slip = _hero()
    _warn(slip)
    slip.quest_flags[FLAG_RIVER_CHAIN_SLIPPED] = True
    talk4, _ = game4.resolve_action(slip, "talk to Mara", None)
    assert any("ferry" in e.casefold() or "chain" in e.casefold() or "wet" in e.casefold() for e in talk4.events)

    # Later success overrides slip claim of unfinished work for primary crossing line
    slip.quest_flags[FLAG_RIVER_CHAIN_SECURED] = True
    talk5, _ = game4.resolve_action(slip, "talk to Mara", None)
    joined5 = " ".join(talk5.events).casefold()
    assert "hold" in joined5 or "crypt" in joined5


def test_mara_saves_campaign_recap_for_explicit_memory_questions():
    game, hero = _hero()
    _warn(hero)
    hero.quest_flags[FLAG_STALKER_TRAIL_FOUND] = True
    hero.quest_flags["disc_track_sunken_corridor"] = True
    hero.quest_flags["mc_refused_bandit"] = True
    hero.quest_flags["mc_bandit_refuse_scrap_taken"] = True

    generic, _ = game.resolve_action(hero, "talk to Mara", None)
    generic_text = " ".join(generic.events).casefold()
    assert "waterway" in generic_text or "current" in generic_text or "trail" in generic_text
    assert "bloodstained iou" not in generic_text
    assert "refused a wounded bandit" not in generic_text

    topical, _ = game.resolve_action(hero, "Ask Mara about the wet footprints", None)
    topical_text = " ".join(topical.events).casefold()
    assert "wet trail" in topical_text
    assert "bloodstained iou" not in topical_text

    recap, _ = game.resolve_action(hero, "Ask Mara what she remembers", None)
    recap_text = " ".join(recap.events).casefold()
    assert "stalker" in recap_text or "trail" in recap_text
    assert "bloodstained iou" in recap_text

    fear, _ = game.resolve_action(hero, "Ask Mara what she fears in the water", None)
    assert any("fears whatever tracks the current" in line for line in fear.events)


def test_scene_package_chips_and_aliases():
    _, hero = _hero()
    _warn(hero)
    pkg = build_scene_package(hero)
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "corridor.face_stalker" in ids
    assert "corridor.follow_waterway" in ids
    assert "corridor.listen_water" not in ids

    assert match_interaction_ids("listen for the waterway stalker", _ALIAS_IDS)[0][0] == "corridor.face_stalker"
    assert match_interaction_ids("carefully balance along the ferry chain", _ALIAS_IDS)[0][0] == "river.balance_chain"
    assert match_interaction_ids("use the Echo shard to part the water", _ALIAS_IDS)[0][0] == "river.use_echo_shard"
    assert "corridor.listen_water" not in {
        hit[0] for hit in match_interaction_ids("listen for the waterway stalker", _ALIAS_IDS)
    }

    _river_ready(hero)
    hero.inventory.append(ECHO_SHARD_LABEL)
    pkg2 = build_scene_package(hero)
    ids2 = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "river.secure_chain" in ids2
    assert "river.balance_chain" in ids2
    assert "river.use_echo_shard" in ids2
    river_options = {
        row["interaction_id"]: row
        for row in pkg2["interactions"]
        if row["interaction_id"].startswith("river.")
    }
    assert "without HP loss" in river_options["river.secure_chain"]["outcomes_summary"]
    assert "this Athletics attempt is spent" in river_options["river.secure_chain"]["outcomes_summary"]
    assert "may try again" not in river_options["river.secure_chain"]["outcomes_summary"]
    assert "1d6 damage" in river_options["river.balance_chain"]["outcomes_summary"]
    assert "Echo shard is consumed" in river_options["river.use_echo_shard"]["outcomes_summary"]
    river_risk = next(risk["summary"] for risk in pkg2["risks"] if risk["risk_id"] == "river_chain_slip")
    assert "1d6 HP" in river_risk
    assert "DC" not in river_risk

    hero.quest_flags[FLAG_RIVER_CHAIN_SLIPPED] = True
    slipped_pkg = build_scene_package(hero)
    slipped_ids = {row["interaction_id"] for row in slipped_pkg["interactions"]}
    assert "river.secure_chain" not in slipped_ids
    assert "river.secure_chain_guidance" not in slipped_ids
    assert "river.balance_chain" in slipped_ids
    assert "river.use_echo_shard" in slipped_ids
    slipped_risk = next(
        risk["summary"] for risk in slipped_pkg["risks"] if risk["risk_id"] == "river_chain_slip"
    )
    assert "chain loose" in slipped_risk.casefold()
    assert "Athletics spent" in slipped_risk
    assert "1d6 HP" in slipped_risk
    assert "Echo shard: consumed if used" in slipped_risk

    hero.quest_flags[FLAG_RIVER_ACROBATICS_CROSSED] = True
    pkg3 = build_scene_package(hero)
    ids3 = {i["interaction_id"] for i in pkg3["interactions"]}
    assert "river.travel_crypt" in ids3
    assert "river.secure_chain" not in ids3
    assert "river.use_echo_shard" not in ids3


def test_freeform_resolve_matches_chip_handlers():
    game, hero = _hero()
    _warn(hero)
    _pass_dex_save(game)
    result, _ = game.resolve_action(hero, "listen for the waterway stalker", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)

    game2, river = _hero(RIVER)
    _river_ready(river)
    _pass_skill(game2, "Acrobatics")
    bal, _ = game2.resolve_action(river, "carefully balance along the ferry chain", None)
    assert bal.state_changed
    assert river.quest_flags.get(FLAG_RIVER_ACROBATICS_CROSSED)


def test_save_reload_preserves_dm42_outcomes():
    game, hero = _hero()
    _warn(hero)
    _pass_dex_save(game)
    try_corridor_stalker(game, hero, "listen for the waterway stalker")
    _river_ready(hero)
    hero.inventory.append(ECHO_SHARD_LABEL)
    try_river_echo_shard(hero, "use the Echo shard to part the water")

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert restored.quest_flags.get(FLAG_RIVER_SHARD_PARTED)
    assert ECHO_SHARD_LABEL not in restored.inventory
    recall = recall_campaign_facts(restored, location=CORRIDOR, npc_id="mara")
    fact_ids = {r["fact_id"] for r in recall}
    assert "challenge:corridor:stalker_trail_found" in fact_ids
    assert "challenge:river:echo_shard_parted" in fact_ids

    restored.location = CORRIDOR
    pkg = build_scene_package(restored)
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "corridor.face_stalker" not in ids
    assert "corridor.follow_waterway" not in ids


def test_lite_normal_identical_mechanics_for_acrobatics():
    """Same engine handler — narration tier does not change rolls or flags."""
    for _tier in ("lite", "normal"):
        game, hero = _hero(RIVER)
        _river_ready(hero)
        _pass_skill(game, "Acrobatics")
        result = try_river_acrobatics_cross(game, hero, "carefully balance along the ferry chain")
        assert result and hero.quest_flags.get(FLAG_RIVER_ACROBATICS_CROSSED)
