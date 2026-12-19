"""Echo Ward — SRD-aligned Detect Magic, Guidance, tools, initiative, items."""

from __future__ import annotations

import random

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.concentration import EFFECT_GUIDANCE
from app.engine.echo_ward import (
    FLAG_FOUGHT,
    FLAG_ACCEPTED,
    FLAG_COMPLETE,
    FLAG_FIGHT_ENGAGED,
    FLAG_STUDIED,
    ITEM_MUTED_DUST,
    ITEM_WARNING_CHARM,
)
from app.engine.service import GameEngine


def _echo_hero(game: GameEngine, cls: str = "cleric"):
    hero = game.create_character(1, "Echo", "human", cls)
    hero.level = 3
    hero.location = "The Forgotten Crypt"
    hero.quest_flags = {
        "green_hand_campaign_complete": True,
        "echo_ward_quest_offered": True,
        FLAG_ACCEPTED: True,
    }
    return hero


def test_echo_ward_study_disarm_bind():
    game = GameEngine(random.Random(11))
    hero = _echo_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_STUDIED)
    game.resolve_action(hero, "disarm the glyph trap", None)
    assert hero.quest_flags.get("echo_ward_trap_disarmed")
    game.resolve_action(hero, "bind the Echo Ward", None)
    assert hero.quest_flags.get("echo_ward_bound")
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory


def test_accept_echo_ward_from_caldus():
    game = GameEngine(random.Random(2))
    hero = game.create_character(1, "Ask", "human", "wizard")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "green_hand_campaign_complete": True,
        "echo_ward_quest_offered": True,
    }
    game.resolve_action(hero, "talk to Caldus about the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_ACCEPTED)


def test_mention_detect_magic_without_knowing_does_not_study():
    game = GameEngine(random.Random(3))
    hero = _echo_hero(game, "fighter")
    hero.known_spells = []
    hero.prepared_spells = []
    hero.spell_slots = {1: 2}
    before_slots = dict(hero.spell_slots)
    result, _ = game.resolve_action(hero, "study the Echo Ward with Detect Magic", None)
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots == before_slots
    assert result.spell_facts or any(
        "not learned or prepared" in line.lower() or "do not know" in line.lower()
        for line in result.events
    )


def test_detect_magic_studies_and_spends_slot():
    game = GameEngine(random.Random(4))
    hero = _echo_hero(game, "wizard")
    if "Detect Magic" not in (hero.known_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Detect Magic"]
    if "Detect Magic" not in (hero.prepared_spells or []):
        hero.prepared_spells = list(hero.prepared_spells or []) + ["Detect Magic"]
    hero.spell_slots = {1: 2}
    pkg = build_scene_package(hero)
    assert "crypt.detect_magic_echo_ward" in {i["interaction_id"] for i in pkg["interactions"]}
    result, _ = game.resolve_action(hero, "reveal the Echo Ward with Detect Magic", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots.get(1, 0) == 1
    assert result.spell_facts and result.spell_facts.get("slot_consumed") is True


def test_prepared_caster_needs_detect_magic_prepared():
    game = GameEngine(random.Random(8))
    hero = _echo_hero(game, "cleric")
    # Known-only is illegal for prepared casters.
    hero.known_spells = ["Detect Magic"]
    hero.prepared_spells = [s for s in (hero.prepared_spells or []) if s.casefold() != "detect magic"]
    hero.spell_slots = {1: 2}
    result, _ = game.resolve_action(hero, "cast Detect Magic", None)
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert not result.state_changed
    assert hero.spell_slots.get(1, 0) == 2


def test_cast_detect_magic_studies_echo_ward():
    game = GameEngine(random.Random(7))
    hero = _echo_hero(game, "wizard")
    if "Detect Magic" not in (hero.known_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Detect Magic"]
    if "Detect Magic" not in (hero.prepared_spells or []):
        hero.prepared_spells = list(hero.prepared_spells or []) + ["Detect Magic"]
    hero.spell_slots = {1: 1}
    result, _ = game.resolve_action(hero, "cast Detect Magic", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots.get(1, 0) == 0
    assert result.spell_facts and result.spell_facts.get("slot_consumed") is True


def test_inquiry_does_not_study_or_disarm():
    game = GameEngine(random.Random(5))
    hero = _echo_hero(game)
    rolled = []

    def capture(character, skill, dc):
        rolled.append((skill, dc))
        return type("R", (), {"total": 20, "natural": 18, "modifier": 2})(), True, ""

    game.skill_check = capture
    game.resolve_action(hero, "what is the Echo Ward", None)
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert not rolled
    game.resolve_action(hero, "ask about the glyph trap", None)
    assert not hero.quest_flags.get("echo_ward_trap_disarmed")
    assert not rolled


def test_inquire_study_echo_does_not_roll_skill():
    game = GameEngine(random.Random(81))
    hero = _echo_hero(game)

    def capture(*_a, **_k):
        raise AssertionError("inquire must not roll Investigation or Arcana")

    game.skill_check = capture
    result, _ = game.resolve_action(hero, "can I investigate the Echo Ward glyphs", None)
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert "DC 13" in " ".join(result.events)


def test_inquire_disarm_trap_does_not_roll_skill():
    game = GameEngine(random.Random(82))
    hero = _echo_hero(game)

    def capture(*_a, **_k):
        raise AssertionError("inquire must not roll disarm check")

    game.skill_check = capture
    result, _ = game.resolve_action(hero, "how can I disarm the glyph trap", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("echo_ward_trap_disarmed")
    assert "DC 14" in " ".join(result.events)


def test_inquire_bind_echo_does_not_roll_skill():
    game = GameEngine(random.Random(83))
    hero = _echo_hero(game)

    def capture(*_a, **_k):
        raise AssertionError("inquire must not roll bind check")

    game.skill_check = capture
    result, _ = game.resolve_action(hero, "can I bind the echo ward", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("echo_ward_bound")
    assert not hero.quest_flags.get(FLAG_COMPLETE)
    text = " ".join(result.events)
    assert "DC 12" in text
    assert "Disarm the glyph trap first" in text


def test_inquire_silence_echo_does_not_roll_or_cast_guidance():
    game = GameEngine(random.Random(84))
    hero = _echo_hero(game, "cleric")
    before_slots = dict(hero.spell_slots)

    def capture(*_a, **_k):
        raise AssertionError("inquire must not roll silence check")

    game.skill_check = capture
    result, _ = game.resolve_action(hero, "how can I silence the echo", None)
    assert not result.state_changed
    assert not hero.quest_flags.get("echo_ward_silenced")
    assert hero.spell_slots == before_slots
    assert hero.concentration_effect != EFFECT_GUIDANCE
    assert "DC 12" in " ".join(result.events)


def test_inquire_fight_echo_does_not_start_combat():
    game = GameEngine(random.Random(85))
    hero = _echo_hero(game, "fighter")

    result, monster = game.resolve_action(hero, "can I fight the echo ward", None)
    assert monster is None
    assert not result.state_changed
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_FIGHT_ENGAGED)
    assert "attack or challenge the echo" in " ".join(result.events).casefold()
    assert "Disarm the glyph trap first" in " ".join(result.events)


def test_open_intent_inquiry_does_not_rewrite_to_disarm():
    game = GameEngine(random.Random(9))
    hero = _echo_hero(game, "wizard")
    pkg = build_scene_package(hero)
    for phrase in (
        "What is this glyph?",
        "How can I disarm the trap?",
        "Can I cast Detect Magic?",
    ):
        proposal = lite_interpret(phrase, pkg, language="en")
        assert proposal is not None, phrase
        assert proposal.needs_clarification, phrase
        assert proposal.interaction_id is None, phrase


def test_open_intent_disarm_attempt_binds():
    game = GameEngine(random.Random(10))
    hero = _echo_hero(game)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Disarm the glyph trap", pkg, language="en")
    assert proposal is not None
    assert proposal.interaction_id == "crypt.disarm_echo_glyph"
    assert proposal.needs_clarification is False


def test_guidance_uses_concentration_not_dc_cut():
    """Bind must spend live Guidance concentration via skill_check — not a DC-2 flag."""
    from app.engine.models import RollResult

    game = GameEngine(random.Random(12))
    hero = _echo_hero(game, "cleric")
    if "Guidance" not in (hero.prepared_spells or []):
        hero.prepared_spells = list(hero.prepared_spells or []) + ["Guidance"]

    def high_roll(dice: str, modifier: int = 0, critical: bool = False):
        return RollResult(dice=dice, values=(18,), modifier=modifier, total=18 + modifier)

    game.roll = high_roll
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    game.resolve_action(hero, "cast Guidance", None)
    assert hero.concentration_effect == EFFECT_GUIDANCE
    assert hero.concentration_bonus > 0
    guidance_bonus = int(hero.concentration_bonus)

    # Real skill_check path on bind (do not stub skill_check or pre-consume Guidance).
    result, _ = game.resolve_action(hero, "bind the Echo Ward", None)
    assert hero.quest_flags.get("echo_ward_bound")
    assert hero.concentration_effect != EFFECT_GUIDANCE
    assert hero.concentration_bonus == 0
    assert any(f"Guidance +{guidance_bonus}" in line for line in result.events)
    assert "echo_ward_guidance_bind_used" not in hero.quest_flags
    # Studied ward lowers DC by 1 only — never a Guidance DC-2 shortcut flag.
    skill = (result.save_facts or {}).get("skill") or {}
    assert skill.get("dc") == 11  # BIND_DC 12 - 1 studied


def test_silence_grants_dust_not_potion_heat():
    game = GameEngine(random.Random(6))
    hero = _echo_hero(game, "wizard")
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    from app.engine.economy_balance import healing_potion_price_gp

    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    before = healing_potion_price_gp(dict(hero.quest_flags))
    game.resolve_action(hero, "silence the Echo Ward", None)
    assert hero.quest_flags.get("echo_ward_silenced")
    assert ITEM_MUTED_DUST in hero.inventory
    assert healing_potion_price_gp(hero.quest_flags) == before


def test_muted_dust_use_grants_stealth_ready():
    game = GameEngine(random.Random(13))
    hero = _echo_hero(game)
    hero.inventory = list(hero.inventory or []) + [ITEM_MUTED_DUST]
    hero.quest_flags["echo_ward_silenced"] = True
    result, _ = game.resolve_action(hero, "use muted brass dust", None)
    assert result.state_changed
    assert hero.quest_flags.get("muted_brass_stealth_ready")
    assert ITEM_MUTED_DUST not in hero.inventory


def test_muted_dust_stealth_advantage_spent_on_bandit_stealth():
    """Pack dust → next real Stealth skill_check (Bandit Camp) consumes the ready flag."""
    from app.engine.chapter_one_srd_data import CHAPTER_ONE_BANDIT_CAMP_LOCATION

    game = GameEngine(random.Random(42))
    hero = game.create_character(1, "Scout", "human", "rogue")
    hero.abilities["dexterity"] = 14
    hero.location = CHAPTER_ONE_BANDIT_CAMP_LOCATION
    hero.inventory = list(hero.inventory or []) + [ITEM_MUTED_DUST]

    use, _ = game.resolve_action(hero, "use muted brass dust", None)
    assert use.state_changed
    assert hero.quest_flags.get("muted_brass_stealth_ready")

    rolls = iter([3, 18])

    def queued_randint(_a: int, _b: int) -> int:
        return next(rolls)

    game.rng.randint = queued_randint  # type: ignore[method-assign]

    sneak, _ = game.resolve_action(hero, "sneak past the bandit sentries", None)
    assert sneak.state_changed
    stealth_lines = [line for line in sneak.events if line.startswith("Stealth check:")]
    assert len(stealth_lines) == 1
    assert "Muted brass dust" in stealth_lines[0]
    assert "muted_brass_stealth_ready" not in hero.quest_flags


def test_echo_ward_silence_aftermath_at_shrine_and_market():
    from app.engine.green_hand_arc import MARKET, SHRINE

    game = GameEngine(random.Random(21))
    hero = _echo_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    game.resolve_action(hero, "silence the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True
    hero.quest_flags["bell_quest_complete"] = True

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "went dark" in shrine_text or "missing warning" in shrine_text
    assert "muted brass dust" in shrine_text or "silenced" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_silenced" in recall_ids

    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "went dark" in caldus or "emptier" in caldus or "missing warning" in caldus

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "mute" in market_text or "muted brass" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "mute" in nib_text or "muted brass" in nib_text


def test_echo_ward_fight_aftermath_at_shrine_and_market():
    from app.engine.green_hand_arc import MARKET, SHRINE

    game = GameEngine(random.Random(23))
    hero = _echo_hero(game, "fighter")
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    hero.hp = 30
    hero.max_hp = 30
    start, monster = game.resolve_action(hero, "attack the Echo Ward", None)
    assert monster is not None
    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_FOUGHT)
    assert not hero.quest_flags.get("echo_ward_silenced")
    hero.pending_ability_score_improvement = False
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True
    hero.quest_flags["bell_quest_complete"] = True

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "steel" in shrine_text or "blade" in shrine_text or "nick" in shrine_text
    assert "muted brass dust" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_fought" in recall_ids

    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "steel" in caldus or "gouge" in caldus or "blade" in caldus

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "steel" in market_text or "muted brass" in market_text or "scavenger" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "steel" in nib_text or "blade" in nib_text or "muted brass" in nib_text


def test_inquire_fight_echo_class_hint_cleric():
    game = GameEngine(random.Random(86))
    hero = _echo_hero(game, "cleric")
    result, monster = game.resolve_action(hero, "can I fight the echo ward", None)
    assert monster is None
    joined = " ".join(result.events).casefold()
    assert "binding" in joined or "blunt mercy" in joined


def test_inquire_fight_echo_class_hint_rogue():
    game = GameEngine(random.Random(87))
    hero = _echo_hero(game, "rogue")
    result, monster = game.resolve_action(hero, "can I fight the echo ward", None)
    assert monster is None
    joined = " ".join(result.events).casefold()
    assert "disarm" in joined or "sneak" in joined


def test_inquire_fight_echo_class_hint_fighter():
    game = GameEngine(random.Random(88))
    hero = _echo_hero(game, "fighter")
    result, monster = game.resolve_action(hero, "can I fight the echo ward", None)
    assert monster is None
    joined = " ".join(result.events).casefold()
    assert "martial" in joined or "challenge" in joined


def test_echo_ward_bind_aftermath_at_underground_river_and_mara():
    from app.director.chapter_one_catalog import CORRIDOR, RIVER

    game = GameEngine(random.Random(24))
    hero = _echo_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    game.resolve_action(hero, "bind the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True

    hero.location = RIVER
    pkg = build_scene_package(hero)
    river_text = " ".join(pkg["description_facts"]).casefold()
    assert "bound" in river_text or "brass hum" in river_text or "haunt" in river_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_bound" in recall_ids

    hero.location = CORRIDOR
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    mara = " ".join(talk.events).casefold()
    assert "bound" in mara or "brass hum" in mara or "warning" in mara


def test_echo_ward_bind_aftermath_at_shrine_and_market():
    from app.engine.green_hand_arc import MARKET, SHRINE

    game = GameEngine(random.Random(22))
    hero = _echo_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    game.resolve_action(hero, "bind the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True
    hero.quest_flags["bell_quest_complete"] = True

    hero.location = SHRINE
    pkg = build_scene_package(hero)
    shrine_text = " ".join(pkg["description_facts"]).casefold()
    assert "bound" in shrine_text or "warning" in shrine_text or "hum" in shrine_text
    assert "present the echo warning charm" in shrine_text
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_bound" in recall_ids

    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "bound" in caldus and ("warning" in caldus or "hum" in caldus or "charm" in caldus)

    hero.location = MARKET
    pkg_m = build_scene_package(hero)
    market_text = " ".join(pkg_m["description_facts"]).casefold()
    assert "warning" in market_text or "bound" in market_text or "charm" in market_text
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "bound" in nib_text or "warning charm" in nib_text


def test_present_echo_warning_charm_and_pilgrim_hush():
    from app.engine.green_hand_arc import SHRINE, SOFT_LEDGER

    game = GameEngine(random.Random(31))
    hero = _echo_hero(game)
    hero.location = SHRINE
    hero.inventory = list(hero.inventory or []) + [ITEM_WARNING_CHARM]
    hero.quest_flags["echo_ward_bound"] = True
    hero.quest_flags[FLAG_COMPLETE] = True

    result, _ = game.resolve_action(hero, "present the Echo warning charm", None)
    assert result.state_changed
    assert ITEM_WARNING_CHARM not in hero.inventory
    assert hero.quest_flags.get("echo_warning_charm_spent")
    assert hero.quest_flags.get("echo_charm_shrine_blessing")
    assert hero.quest_flags.get("echo_charm_wisdom_ready")

    hero.location = SOFT_LEDGER
    hush, _ = game.resolve_action(hero, "ask about the pilgrim hush", None)
    assert hush.state_changed
    assert hero.quest_flags.get("echo_pilgrim_hush_used")
    assert hero.quest_flags.get("soft_ledger_pilgrim_door")


def test_nib_talk_recalls_pilgrim_charm_standing_at_market():
    from app.engine.green_hand_arc import MARKET

    game = GameEngine(random.Random(41))
    hero = _echo_hero(game)
    hero.location = MARKET
    hero.quest_flags["green_hand_campaign_complete"] = True
    hero.quest_flags["green_hand_lasting_quiet_favor"] = True
    hero.quest_flags["echo_ward_bound"] = True
    hero.quest_flags["echo_charm_shrine_blessing"] = True
    hero.quest_flags["soft_ledger_pilgrim_door"] = True
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True

    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "hush" in nib_text or "pilgrim" in nib_text
    assert "discount" not in nib_text or "not" in nib_text or "does not" in nib_text


def test_echo_residue_chips_surface_in_scene_package():
    from app.engine.green_hand_arc import SHRINE, SOFT_LEDGER

    game = GameEngine(random.Random(9))
    hero = _echo_hero(game)
    hero.location = SHRINE
    hero.inventory = list(hero.inventory or []) + [ITEM_WARNING_CHARM]
    pkg = build_scene_package(hero)
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "shrine.present_echo_warning_charm" in ids

    hero.quest_flags["echo_charm_shrine_blessing"] = True
    hero.location = SOFT_LEDGER
    pkg2 = build_scene_package(hero)
    ids2 = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "soft_ledger.pilgrim_hush" in ids2

    hero.inventory = list(hero.inventory or []) + [ITEM_MUTED_DUST]
    pkg3 = build_scene_package(hero)
    ids3 = {i["interaction_id"] for i in pkg3["interactions"]}
    assert "echo.use_muted_brass_dust" in ids3

    from app.director.chapter_one_catalog import CORRIDOR

    hero.quest_flags["soft_ledger_pilgrim_door"] = True
    hero.location = CORRIDOR
    pkg4 = build_scene_package(hero)
    ids4 = {i["interaction_id"] for i in pkg4["interactions"]}
    assert "corridor.ask_mara_pilgrim_pier" in ids4


def test_mara_pilgrim_pier_tip_after_soft_ledger_hush_lowers_river_dc():
    """Bind payoff: Soft Ledger hush door → ask Mara about pilgrim pier → easier ferry DCs."""
    from app.director.chapter_one_catalog import CORRIDOR
    from app.engine.discoveries import RIVER_CHAIN_ATHLETICS_DC, clue_flag, location_slug
    from app.engine.green_hand_arc import SHRINE, SOFT_LEDGER
    from app.engine.models import RollResult
    from app.engine.waterway_arc import river_approach_dc

    game = GameEngine(random.Random(44))
    hero = _echo_hero(game)
    hero.location = SHRINE
    hero.inventory = list(hero.inventory or []) + [ITEM_WARNING_CHARM]
    hero.quest_flags["echo_ward_bound"] = True
    hero.quest_flags[FLAG_COMPLETE] = True

    game.resolve_action(hero, "present the Echo warning charm", None)
    assert hero.quest_flags.get("echo_charm_shrine_blessing")

    hero.location = SOFT_LEDGER
    game.resolve_action(hero, "ask about the pilgrim hush", None)
    assert hero.quest_flags.get("soft_ledger_pilgrim_door")
    assert not hero.quest_flags.get("mara_pilgrim_pier_tip")

    hero.location = CORRIDOR
    tip, _ = game.resolve_action(hero, "ask Mara about the pilgrim pier", None)
    assert tip.state_changed
    assert hero.quest_flags.get("mara_pilgrim_pier_tip")
    assert any("pilgrim pier tip" in line.casefold() for line in tip.events)

    assert river_approach_dc(hero.quest_flags, RIVER_CHAIN_ATHLETICS_DC) == RIVER_CHAIN_ATHLETICS_DC - 2

    hero.location = "The Underground River"
    hero.quest_flags[clue_flag(location_slug("The Underground River"))] = True
    seen: list[int] = []

    def fake_check(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        seen.append(dc)
        return RollResult("1d20", (14,), 2, 16), True, ""

    game.skill_check = fake_check  # type: ignore[method-assign]
    secure, _ = game.resolve_action(hero, "secure the ferry chain", None)
    assert secure.state_changed
    assert seen == [RIVER_CHAIN_ATHLETICS_DC - 2]
    joined = " ".join(secure.events).casefold()
    assert "pilgrim pier" in joined or "mara" in joined


def test_begin_story_combat_rolls_initiative():
    from app.engine.models import RollResult

    game = GameEngine(random.Random(1))
    hero = _echo_hero(game, "fighter")
    hero.quest_flags[FLAG_ACCEPTED] = True
    hero.quest_flags["echo_ward_trap_disarmed"] = True
    # Player wins initiative (20 then 1) so the enemy turn does not need further rolls.
    pool = [20, 1]

    def fake_roll(dice: str, modifier: int = 0, critical: bool = False):
        n = pool.pop(0) if pool else 10
        return RollResult(dice=dice, values=(n,), modifier=modifier, total=n + modifier)

    game.roll = fake_roll
    result, monster = game.resolve_action(hero, "attack the Echo Ward", None)
    assert monster is not None
    assert hero.in_combat
    assert any("Initiative:" in line for line in result.events)
    assert hero.combat_turn == "player"


def test_fight_echo_victory_grants_muted_dust_not_charm():
    game = GameEngine(random.Random(7))
    hero = _echo_hero(game, "fighter")
    hero.hp = 30
    hero.max_hp = 30

    start, monster = game.resolve_action(hero, "attack the Echo Ward", None)
    assert start.state_changed
    assert hero.in_combat
    assert monster is not None
    assert hero.quest_flags.get(FLAG_FIGHT_ENGAGED)

    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get("echo_ward_complete")
    assert hero.quest_flags.get(FLAG_FOUGHT)
    assert not hero.quest_flags.get("echo_ward_silenced")
    assert not hero.quest_flags.get("echo_ward_bound")
    assert not hero.quest_flags.get(FLAG_FIGHT_ENGAGED)
    assert ITEM_MUTED_DUST in hero.inventory
    assert ITEM_WARNING_CHARM not in hero.inventory
    assert any("brass-fed shadow" in line.casefold() for line in events)


def test_green_hand_level_ups_do_not_grant_wizard_guidance():
    from app.engine.spells import _normalize_spell_name, spell_is_castable

    game = GameEngine(random.Random(21))
    game.rng.randint = lambda low, high: high
    hero = game.create_character(1, "Rite", "elf", "wizard")
    hero.quest_flags["green_hand_quest_accepted"] = True
    for _ in range(3):
        hero.xp = 100
        game._level_up(hero)
    assert hero.level == 4
    assert spell_is_castable(hero, "Mage Hand")
    assert not spell_is_castable(hero, "Guidance")
    known_norms = {_normalize_spell_name(s) for s in (hero.known_spells or [])}
    prepared_norms = {_normalize_spell_name(s) for s in (hero.prepared_spells or [])}
    assert _normalize_spell_name("Guidance") not in known_norms
    assert _normalize_spell_name("Guidance") not in prepared_norms


def test_green_hand_level_ups_keep_cleric_guidance_without_forcing_detect_magic():
    from app.engine.spells import spell_is_castable

    game = GameEngine(random.Random(22))
    game.rng.randint = lambda low, high: high
    hero = game.create_character(1, "Rite", "human", "cleric")
    hero.quest_flags["green_hand_quest_accepted"] = True
    for _ in range(3):
        hero.xp = 100
        game._level_up(hero)
    assert hero.level == 4
    assert spell_is_castable(hero, "Guidance")
    assert spell_is_castable(hero, "Cure Wounds")
