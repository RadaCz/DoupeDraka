"""Post–Bell Warden report-back: reason to continue after Chapter One."""

import random

from app.director.scene_package import build_scene_package
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.npc_interactions import FLAG_CALDUS_WARDEN_REPORT
from app.engine.service import GameEngine


def _shrine_after_victory(**extra_flags):
    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Closer", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "bell_quest_complete": True,
        "vault_unlocked": True,
        "vault_hint_given": True,
        "chapter_one_complete": True,
        **extra_flags,
    }
    return game, hero


def test_caldus_no_longer_claims_warden_still_waits_after_victory():
    game, hero = _shrine_after_victory()
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "still waits" not in joined
    assert hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT]
    assert "green hand" in joined or "moonbroken" in joined
    assert result.state_changed

    again, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    assert not again.state_changed
    assert "already knows" in " ".join(again.events).casefold()
    assert "green hand" in " ".join(again.events).casefold() or "moonbroken" in " ".join(
        again.events
    ).casefold()


def test_caldus_ending_echoes_refuse_bandit_and_freed_prisoner():
    game, hero = _shrine_after_victory(
        mc_refused_bandit=True,
        mc_freed_prisoner=True,
        mc_respected_altar=True,
    )
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "hard justice" in joined
    assert "debt trail" in joined or "nib" in joined
    assert "scribe" in joined or "prisoner" in joined or "freeing" in joined
    assert "offering" in joined or "altar" in joined
    assert hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT]

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "hard justice" in facts
    assert "scribe" in facts or "prisoner" in facts
    assert "green hand" in facts or "moonbroken" in facts or "false toll" in facts

    again, _ = game.resolve_action(hero, "talk to Caldus", None)
    again_joined = " ".join(again.events).casefold()
    assert "already knows" in again_joined
    assert "choices that shaped" in again_joined or "measures your path" in again_joined


def test_caldus_ending_echoes_echo_shard_bell_weakness():
    """Optional Echo vault prep must be recalled when Caldus hears the Warden fell."""
    game, hero = _shrine_after_victory(warden_bell_weakness=True, mc_freed_prisoner=True)
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "echo shard" in joined or "echo" in joined
    assert "bell" in joined
    assert "first strike" in joined
    assert "without spending that insight" in joined
    assert "you used that insight" not in joined
    assert hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT]

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "echo" in facts
    assert "bell" in facts


def test_caldus_midchapter_senses_mapped_bell_flaw():
    game = GameEngine()
    hero = game.create_character(1, "Prep", "human", "wizard")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags.update(
        {
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "warden_bell_weakness": True,
        }
    )
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    joined = " ".join(result.events).casefold()
    assert "flaw" in joined or "echo" in joined
    assert "first strike" in joined


def test_caldus_ending_echoes_refuse_iou_hush_gold():
    """Primary refuse path: IOU hush gold must own the bandit echo (not bare debt-trail)."""
    game, hero = _shrine_after_victory(
        mc_refused_bandit=True,
        mc_bandit_refuse_iou_collected=True,
    )
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "hush gold" in joined
    assert "iou" in joined
    assert "paper trail" in joined or "refused the wounded" in joined
    assert "debt trail" not in joined  # IOU path replaces the bare refuse line
    assert hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT]

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "hush" in facts or "iou" in facts
    assert "hard justice" in facts or "paper trail" in facts


def test_caldus_ending_echoes_helped_bandit_abandon_and_ledger_hush():
    game, hero = _shrine_after_victory(
        mc_helped_bandit=True,
        mc_abandoned_prisoner=True,
        mc_took_altar_gold=True,
        nib_ledger_bargain_gold=True,
    )
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "spared" in joined or "mercy" in joined
    assert "leaving the chained" in joined or "guilt" in joined
    assert "hush gold" in joined and "ledger" in joined
    assert "offering bowl" in joined or "coldness" in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "mercy" in facts
    assert "prisoner" in facts or "guilt" in facts


def test_boss_reward_points_player_to_caldus_report():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Boss", "human", "fighter")
    hero.level = 3
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags["vault_unlocked"] = True
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    assert hero.quest_flags["chapter_one_complete"]
    assert any("caldus" in line.casefold() for line in lines)
    assert any("warden" in line.casefold() for line in lines)


def test_shrine_chip_and_atmosphere_for_warden_report():
    _, hero = _shrine_after_victory()
    ids = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.report_warden_victory" in ids
    # Ending beat must not be buried under unresolved altar moral chips.
    assert "shrine.altar_respect" not in ids
    assert "shrine.altar_take" not in ids
    atmosphere = location_arrival_atmosphere(hero)
    assert "waits to hear" in atmosphere.casefold()

    hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT] = True
    ids_after = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.report_warden_victory" not in ids_after


def _market_after_victory(**extra_flags):
    game = GameEngine(random.Random(17))
    hero = game.create_character(1, "Fence", "human", "rogue")
    hero.location = "The Goblin Market"
    hero.quest_flags = {
        "bell_quest_complete": True,
        "vault_unlocked": True,
        "chapter_one_complete": True,
        **extra_flags,
    }
    return game, hero


def test_nib_chapter_coda_echoes_ledger_hush_and_freed_scribe():
    game, hero = _market_after_victory(
        caldus_warden_victory_reported=True,
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_gold=True,
        mc_freed_prisoner=True,
    )
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert talk is not None
    assert not talk.state_changed
    joined = " ".join(talk.events).casefold()
    assert "caldus" in joined and "warden" in joined
    assert "hush gold" in joined and "ledger" in joined
    assert "scribe" in joined or "witness" in joined
    assert "shrine bell affair is closed" not in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "hush" in facts or "ledger" in facts
    assert "scribe" in facts or "witness" in facts
    atmosphere = location_arrival_atmosphere(hero)
    assert "hush gold" in atmosphere.casefold() or "ledger" in atmosphere.casefold()

    again, _ = game.resolve_action(hero, "talk to Nib", None)
    assert not again.state_changed
    assert "hush gold" in " ".join(again.events).casefold()


def test_nib_chapter_coda_echoes_discount_and_abandoned_prisoner():
    game, hero = _market_after_victory(
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_discount=True,
        nib_ledger_discount_consumed=True,
        mc_abandoned_prisoner=True,
    )
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    joined = " ".join(talk.events).casefold()
    assert "caldus still waits" in joined or "warden fell" in joined
    assert "discount" in joined and ("spent" in joined or "closed" in joined)
    assert "abandoned" in joined or "chain" in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "discount" in facts or "ledger" in facts
    assert "abandoned" in facts or "chain" in facts


def test_nib_chapter_coda_stacks_ledger_prisoner_and_bandit_mercy():
    """Ledger bargain, vault prisoner, and camp mercy must all remain readable (no elif discard)."""
    game, hero = _market_after_victory(
        caldus_warden_victory_reported=True,
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_gold=True,
        mc_freed_prisoner=True,
        mc_helped_bandit=True,
        mc_bandit_slip_pressed=True,
    )
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert talk is not None
    assert not talk.state_changed
    joined = " ".join(talk.events).casefold()
    assert "hush gold" in joined and "ledger" in joined
    assert "scribe" in joined or "witness" in joined
    assert "green-hand" in joined or "mercy" in joined
    assert "trust has not returned" in joined or "surcharge" in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "hush" in facts or "ledger" in facts
    assert "scribe" in facts or "witness" in facts
    assert "mercy" in facts or "green-hand" in facts


def test_nib_chapter_coda_stacks_discount_abandon_and_refuse_iou():
    """Discount path + abandoned prisoner + refuse IOU must stack; refuse must not hide behind chains."""
    game, hero = _market_after_victory(
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_discount=True,
        nib_ledger_discount_available=True,
        mc_abandoned_prisoner=True,
        mc_refused_bandit=True,
        mc_bandit_refuse_iou_collected=True,
    )
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    joined = " ".join(talk.events).casefold()
    assert "discount" in joined
    assert "abandoned" in joined or "chain" in joined
    assert "iou" in joined or "bloodstained" in joined
    assert "hard justice" not in joined  # IOU path owns the refuse echo

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "discount" in facts or "markdown" in facts
    assert "abandoned" in facts or "chain" in facts
    assert "iou" in facts or "hush" in facts


def test_nib_chapter_coda_persists_after_reload():
    from dataclasses import asdict

    from app.db import decode_character_state, encode_character_state
    from app.engine.equipment import load_character_state

    game, hero = _market_after_victory(
        caldus_warden_victory_reported=True,
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_gold=True,
        mc_helped_bandit=True,
    )
    first, _ = game.resolve_action(hero, "talk to Nib", None)
    restored = load_character_state(decode_character_state(encode_character_state(asdict(hero))))
    again, _ = game.resolve_action(restored, "talk to Nib", None)
    assert "hush gold" in " ".join(first.events).casefold()
    assert "hush gold" in " ".join(again.events).casefold()
    assert restored.quest_flags.get("nib_ledger_bargain_gold")
    assert not again.state_changed
