"""Full Chapter One playtest via public GameEngine.resolve_action (+ ScenePackage checks).

Not a Telegram WebView device test. Not Playwright Mini App UI.
Exercises the complete adventure spine and meaningful alternatives.
"""

from __future__ import annotations

import random
from dataclasses import asdict

from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import (
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_WARDEN_BELL_WEAKNESS,
    vault_pit_risk_summary,
)
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.nib_ledger_bargain import (
    FLAG_NIB_LEDGER_BARGAIN_RESOLVED,
    FLAG_NIB_LEDGER_TRADED_FOR_BELL,
)
from app.engine.srd_chapter_one_facts import FLAG_VAULT_UNLOCKED
from app.engine.equipment import load_character_state
from app.engine.models import MonsterState, RollResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import (
    resolve_action_with_pending_ability_choice,
    resolve_combat_action_for_simulation,
)

CELLAR = "The Whispering Cellar"
CORRIDOR = "The Sunken Corridor"
SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"
BANDIT = "The Bandit Camp"
CRYPT = "The Forgotten Crypt"
VAULT = "The Vault of Echoes"
PIT = "The Bell Warden's Pit"
LEDGER = "Shrine goods ledger"


def _pass_checks(game: GameEngine):
    """Force skill challenges to succeed; do not stub combat dice (enemy damage uses roll)."""

    def _ok(_c, skill, dc, **kwargs):
        return RollResult("1d20", (20,), 0, 20), True, ""

    game.skill_check = _ok


def _buff_for_combat(hero) -> None:
    hero.hp = max(hero.hp, hero.max_hp)
    hero.death_state = "alive"


def _ui_ids(hero) -> set[str]:
    pkg = build_scene_package(hero)
    assert pkg is not None
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def _travel(game: GameEngine, hero, dest: str) -> None:
    for attempt in range(12):
        if hero.in_combat:
            _win_combat(game, hero)
        if hero.location == dest and not hero.in_combat:
            return
        if hero.hp <= 0:
            game._recover_from_combat_defeat(hero)
            _buff_for_combat(hero)
        result, monster = resolve_action_with_pending_ability_choice(game, hero, f"travel to {dest}", None)
        if monster is not None or hero.in_combat:
            _win_combat(game, hero, monster)
        if hero.location == dest and not hero.in_combat:
            return
        if hero.location != dest and not hero.in_combat:
            # Defeat recovery may relocate; retry from current graph position.
            continue
        last = result.events
    assert hero.location == dest and not hero.in_combat, (
        f"wanted {dest}, at {hero.location}; in_combat={hero.in_combat}; last={locals().get('last')}"
    )


def _win_combat(game: GameEngine, hero, monster: MonsterState | None = None) -> None:
    active = monster
    for _ in range(120):
        if not hero.in_combat:
            return
        if hero.hp <= 0:
            game._recover_from_combat_defeat(hero)
            return
        _buff_for_combat(hero)
        if active is None and hero.combatant:
            active = MonsterState(**hero.combatant)
        name = active.name if active else "foe"
        _, active = resolve_combat_action_for_simulation(game, hero, f"attack {name}", active)


def _bell_arc(game: GameEngine, hero) -> None:
    _travel(game, hero, CORRIDOR)
    clue, _ = resolve_action_with_pending_ability_choice(
        game, hero, "inspect the brass token in the silt", None,
    )
    assert clue.state_changed and hero.quest_flags.get("disc_clue_sunken_corridor")
    _travel(game, hero, SHRINE)
    accept, _ = resolve_action_with_pending_ability_choice(game, hero, "talk to Caldus about the shrine bell", None)
    assert accept.state_changed and hero.quest_flags.get("bell_quest_accepted")
    _travel(game, hero, MARKET)
    proof, _ = resolve_action_with_pending_ability_choice(
        game, hero, "confront Nib with the broken-moon brass token", None,
    )
    assert proof.state_changed and hero.quest_flags.get("corridor_brass_moon_pressed_on_nib")
    nib, _ = resolve_action_with_pending_ability_choice(game, hero, "ask Nib about the shrine bell", None)
    assert nib.state_changed
    assert hero.quest_flags.get("bell_acquired") or hero.quest_flags.get("bell_found")
    _travel(game, hero, SHRINE)
    ret, _ = resolve_action_with_pending_ability_choice(game, hero, "return the shrine bell to Caldus", None)
    assert ret.state_changed and hero.quest_flags.get("bell_quest_complete")
    vault_talk, _ = resolve_action_with_pending_ability_choice(
        game, hero, "talk to Caldus about the vault of echoes", None
    )
    assert vault_talk.state_changed or hero.quest_flags.get("vault_unlocked")
    assert hero.quest_flags.get("vault_unlocked")


def _bandit_evidence(game: GameEngine, hero) -> None:
    _travel(game, hero, MARKET)
    _travel(game, hero, BANDIT)
    resolve_action_with_pending_ability_choice(game, hero, "inspect the bounty notice", None)
    assert hero.quest_flags.get("bandit_bounty_read")
    assert "bandit.help_wounded" in _ui_ids(hero)
    assert "bandit.refuse_wounded" in _ui_ids(hero)
    sneak, _ = resolve_action_with_pending_ability_choice(game, hero, "sneak past the bandit sentries", None)
    if hero.in_combat:
        _win_combat(game, hero)
    if not hero.quest_flags.get("bandit_shrine_evidence"):
        bluff, _ = resolve_action_with_pending_ability_choice(game, hero, "bluff the bandit captain", None)
        if hero.in_combat:
            _win_combat(game, hero)
    assert hero.quest_flags.get("bandit_shrine_evidence"), hero.quest_flags
    assert LEDGER in hero.inventory or any("ledger" in i.casefold() for i in hero.inventory)
    # Catalog may prioritize follow_bounty / moral-aftermath Market travel over return_with_ledger.
    market_bound = {
        "bandit.return_with_ledger",
        "bandit.follow_bounty_to_market",
        "bandit.collect_runner_cache_at_market",
        "bandit.press_slip_at_market",
        "bandit.press_iou_at_market",
    }
    pkg = build_scene_package(hero)
    assert pkg is not None
    suggestion_ids = {row["interaction_id"] for row in pkg["ui_suggestions"]}
    assert suggestion_ids & market_bound, suggestion_ids
    labeled_market = [
        row
        for row in pkg["ui_suggestions"]
        if row.get("interaction_id") in market_bound
        or "goblin market" in (row.get("action") or row.get("suggested_action_text") or "").casefold()
        or "goblin market" in (row.get("label") or row.get("label_key") or "").casefold()
    ]
    assert labeled_market, pkg["ui_suggestions"]


def _defeat_boss(game: GameEngine, hero) -> None:
    hero.location = PIT
    hero.hp = hero.max_hp
    hero.in_combat = False
    hero.combatant = None
    resolve_combat_action_for_simulation(game, hero, "attack the Bell Warden", None)
    for _ in range(120):
        if hero.quest_flags.get("chapter_one_complete"):
            return
        if hero.hp <= 0 or (not hero.in_combat and "Pit" not in hero.location):
            hero.location = PIT
            hero.hp = max(hero.max_hp // 2, 1)
            hero.death_state = "alive"
            hero.in_combat = False
            hero.combatant = None
            resolve_combat_action_for_simulation(game, hero, "attack the Bell Warden", None)
            continue
        if hero.in_combat and hero.combatant:
            foe = MonsterState(**hero.combatant)
            resolve_combat_action_for_simulation(game, hero, f"attack {foe.name}", foe)
        else:
            resolve_combat_action_for_simulation(game, hero, "attack the Bell Warden", None)
    assert hero.quest_flags.get("chapter_one_complete"), hero.quest_flags


def _ensure_level_3(game: GameEngine, hero) -> None:
    while hero.level < 3:
        game._grant_xp(hero, 100)


def _accept_bell_quest_at_shrine(game: GameEngine, hero) -> None:
    _travel(game, hero, CORRIDOR)
    _travel(game, hero, SHRINE)
    accept, _ = resolve_action_with_pending_ability_choice(
        game, hero, "talk to Caldus about the shrine bell", None,
    )
    assert accept.state_changed and hero.quest_flags.get("bell_quest_accepted")
    assert not hero.quest_flags.get("bell_acquired") and not hero.quest_flags.get("bell_found")


def _nib_bargain_outcome(flags: dict) -> str:
    """Mirror frontend adventureChronicle.nibBargainOutcome for engine contract tests."""
    if flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL):
        return "traded_for_bell"
    if flags.get("nib_ledger_bargain_gold"):
        return "gold"
    if flags.get("nib_ledger_bargain_discount"):
        if flags.get("nib_ledger_discount_consumed") or not flags.get("nib_ledger_discount_available"):
            return "discount_consumed"
        return "discount_available"
    if flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED) and not flags.get("nib_ledger_bargain_gold"):
        return "discount_consumed"
    return "none"


def _assert_ledger_trade_chronicle_flags(hero) -> None:
    """Quest flags + inventory must match adventureChronicle optionalLeads / preparations."""
    flags = hero.quest_flags
    assert flags.get("bandit_shrine_evidence")
    assert _nib_bargain_outcome(flags) == "traded_for_bell"
    assert flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    assert not flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert LEDGER not in hero.inventory and not any("ledger" in i.casefold() for i in hero.inventory)
    # banditEvidenceLead: story (traded), not complete — Caldus never studied pages
    assert not flags.get("vault_briefed_bandits")
    # bellWardenPreparations prep.caldus_ledger: story when traded + on vault path
    on_vault_path = bool(
        flags.get("bell_quest_complete")
        and (flags.get("vault_hint_given") or flags.get(FLAG_VAULT_UNLOCKED) or flags.get(FLAG_VAULT_BRIEFED_BANDITS))
    )
    if on_vault_path:
        assert flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL)


def test_full_chapter_help_bandit_with_vault_prep():
    """Careful path: help bandit, Nib gold, Caldus briefing, free prisoner, echo shard, boss."""
    game = GameEngine(random.Random(101))
    hero = game.create_character(1, "Playtest Help", "human", "fighter")
    _pass_checks(game)
    assert hero.location == CELLAR

    _bell_arc(game, hero)
    _bandit_evidence(game, hero)

    # Moral: help (needs potion)
    if not any("potion" in i.casefold() for i in hero.inventory):
        hero.inventory.append("healing potion")
    help_r, _ = resolve_action_with_pending_ability_choice(game, hero, "help the bandit", None)
    assert help_r.state_changed
    assert hero.quest_flags.get("mc_helped_bandit")
    assert hero.quest_flags.get("mc_bandit_owed")

    # Market → Nib → Shrine continuity
    _travel(game, hero, MARKET)
    assert "market.confront_ledger" in _ui_ids(hero)
    confront, _ = resolve_action_with_pending_ability_choice(game, hero, "confront Nib with the bandit ledger", None)
    assert not confront.state_changed  # prompt only
    gold, _ = resolve_action_with_pending_ability_choice(
        game, hero, "demand 5 gp compensation from Nib for the ledger", None
    )
    assert gold.state_changed
    assert LEDGER in hero.inventory
    assert "market.take_ledger_to_shrine" in _ui_ids(hero)
    assert "caldus" in " ".join(gold.events).casefold() or "shrine" in " ".join(gold.events).casefold()

    _travel(game, hero, SHRINE)
    assert "shrine.present_bandit_ledger" in _ui_ids(hero)
    brief, _ = resolve_action_with_pending_ability_choice(game, hero, "talk to Caldus about the bandit ledger", None)
    assert brief.state_changed and hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert "optional" in " ".join(brief.events).casefold()

    # Crypt relic → Echo shard (optional prep ingredient)
    _travel(game, hero, CORRIDOR)
    # River may be needed for crypt; vault path is corridor→vault
    hero.inventory.append("Echo shard")  # crypt grind is optional; prep clarity still applies
    _travel(game, hero, VAULT)

    # Trigger captive surface via hazard flag if explore didn't
    if not hero.quest_flags.get(VAULT_HAZARD_FLAG):
        hero.quest_flags[VAULT_HAZARD_FLAG] = True
    free, _ = resolve_action_with_pending_ability_choice(game, hero, "free the prisoner", None)
    assert free.state_changed and hero.quest_flags.get("mc_freed_prisoner")
    assert "reaction" in free.events[0].casefold() or "reaction" in " ".join(free.events).casefold()

    shard, _ = resolve_action_with_pending_ability_choice(game, hero, "use echo shard on the bells", None)
    assert shard.state_changed and hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "advantage" in facts or "echo" in facts
    assert "reaction" in facts or "scribe" in facts
    assert "dc 11" in facts or "chorus" in facts

    _ensure_level_3(game, hero)
    _travel(game, hero, PIT)
    pit_pkg = build_scene_package(hero)
    risk = next(r for r in pit_pkg["risks"] if r["risk_id"] == "pit_bell_warden_fight")
    assert "advantage" in risk["summary"].casefold() or "ready" in risk["summary"].casefold()

    _defeat_boss(game, hero)
    assert hero.quest_flags.get("chapter_one_complete")
    restored = load_character_state(asdict(hero))
    assert restored.quest_flags.get("chapter_one_complete")
    assert restored.quest_flags.get("mc_helped_bandit")
    assert restored.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert restored.quest_flags.get("mc_freed_prisoner")


def test_full_chapter_refuse_bandit_skip_optional_prep():
    """Direct path: refuse bandit, skip Nib optional settle delay, skip vault prep, still finish."""
    game = GameEngine(random.Random(202))
    hero = game.create_character(1, "Playtest Refuse", "human", "fighter")
    _pass_checks(game)

    _bell_arc(game, hero)
    _bandit_evidence(game, hero)

    refuse, _ = resolve_action_with_pending_ability_choice(game, hero, "ignore the wounded bandit", None)
    assert refuse.state_changed and hero.quest_flags.get("mc_refused_bandit")
    # Travel must not re-refuse
    _travel(game, hero, MARKET)
    assert not hero.quest_flags.get("mc_helped_bandit")

    # Skip Nib bargain — go straight to Caldus when ready
    assert "market.take_ledger_to_shrine" in _ui_ids(hero)
    _travel(game, hero, SHRINE)
    brief, _ = resolve_action_with_pending_ability_choice(
        game, hero, "I show Caldus the ledger from the bandit camp", None
    )
    assert brief.state_changed and hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)

    # Skip prisoner + shard
    _ensure_level_3(game, hero)
    hero.location = PIT
    assert not hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert not hero.quest_flags.get("mc_freed_prisoner")
    summary = next(
        r["summary"]
        for r in build_scene_package(hero)["risks"]
        if r["risk_id"] == "pit_bell_warden_fight"
    ).casefold()
    assert "boss" in summary or "level 3" in summary

    _defeat_boss(game, hero)
    assert hero.quest_flags.get("chapter_one_complete")
    assert hero.quest_flags.get("mc_refused_bandit")
    assert not hero.quest_flags.get("mc_helped_bandit")


def test_bandit_evidence_ledger_trade_shrine_vault_prep_pit_approach():
    """Bandit ledger arc via Nib trade (not Caldus briefing): chronicle flags stay coherent through pit approach."""
    game = GameEngine(random.Random(303))
    hero = game.create_character(1, "Playtest Ledger Trade", "human", "fighter")
    _pass_checks(game)

    _accept_bell_quest_at_shrine(game, hero)
    _bandit_evidence(game, hero)

    _travel(game, hero, MARKET)
    assert "market.ledger_trade_bell" in _ui_ids(hero)
    trade, _ = resolve_action_with_pending_ability_choice(
        game,
        hero,
        "trade the Shrine goods ledger to Nib for the shrine bell",
        None,
    )
    assert trade.state_changed
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL)
    assert hero.quest_flags.get("bell_acquired")
    assert "shrine bell" in " ".join(i.casefold() for i in hero.inventory)
    _assert_ledger_trade_chronicle_flags(hero)

    _travel(game, hero, SHRINE)
    assert "shrine.present_bandit_ledger" not in _ui_ids(hero)
    ret, _ = resolve_action_with_pending_ability_choice(
        game, hero, "return the shrine bell to Caldus", None,
    )
    assert ret.state_changed and hero.quest_flags.get("bell_quest_complete")
    vault_talk, _ = resolve_action_with_pending_ability_choice(
        game, hero, "talk to Caldus about the vault of echoes", None,
    )
    assert vault_talk.state_changed or hero.quest_flags.get(FLAG_VAULT_UNLOCKED)
    assert hero.quest_flags.get(FLAG_VAULT_UNLOCKED)
    _assert_ledger_trade_chronicle_flags(hero)

    _ensure_level_3(game, hero)
    _travel(game, hero, VAULT)
    if not hero.quest_flags.get(VAULT_HAZARD_FLAG):
        hero.quest_flags[VAULT_HAZARD_FLAG] = True
    hero.inventory.append("Echo shard")
    free, _ = resolve_action_with_pending_ability_choice(game, hero, "free the prisoner", None)
    assert free.state_changed and hero.quest_flags.get("mc_freed_prisoner")
    shard, _ = resolve_action_with_pending_ability_choice(game, hero, "use echo shard on the bells", None)
    assert shard.state_changed and hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)

    _travel(game, hero, PIT)
    pit_summary = vault_pit_risk_summary(hero).casefold()
    assert "dc 11" not in pit_summary or "caldus" not in pit_summary
    pit_pkg = build_scene_package(hero)
    risk = next(r for r in pit_pkg["risks"] if r["risk_id"] == "pit_bell_warden_fight")
    assert "advantage" in risk["summary"].casefold() or "echo" in risk["summary"].casefold()

    restored = load_character_state(asdict(hero))
    _assert_ledger_trade_chronicle_flags(restored)
    assert restored.quest_flags.get(FLAG_NIB_LEDGER_TRADED_FOR_BELL)
    assert restored.quest_flags.get("mc_freed_prisoner")
    assert restored.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert not restored.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def test_leave_camp_does_not_auto_refuse_after_evidence():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Travel Safe", "human", "fighter")
    _pass_checks(game)
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.inventory.append(LEDGER)
    result, _ = resolve_action_with_pending_ability_choice(game, hero, "travel to The Goblin Market", None)
    assert result.state_changed
    assert hero.location == MARKET
    assert not hero.quest_flags.get("mc_refused_bandit")
