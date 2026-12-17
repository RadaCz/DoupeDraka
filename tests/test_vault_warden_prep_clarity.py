"""Vault approach / Bell Warden prep clarity — guidance without new combat math."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import (
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_WARDEN_BELL_WEAKNESS,
    vault_approach_prep_facts,
    vault_pit_risk_summary,
)
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.discoveries import clue_flag, exhausted_revisit_guidance, location_slug, track_flag
from app.engine.moral_choices import try_moral_choice
from app.engine.service import GameEngine

VAULT = "The Vault of Echoes"
PIT = "The Bell Warden's Pit"
SHRINE = "The Shrine of the Forgotten"


def _hero(location: str = VAULT, **flags):
    game = GameEngine()
    hero = game.create_character(1, "Prep", "human", "fighter")
    hero.level = 3
    hero.location = location
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_prep_facts_name_ready_and_optional_options():
    _, hero = _hero(
        vault_briefed_bandits=True,
        **{VAULT_HAZARD_FLAG: True},
    )
    hero.inventory.append("Echo shard")
    facts = vault_approach_prep_facts(hero)
    blob = " ".join(facts).casefold()
    assert "dc 11" in blob
    assert "echo shard" in blob
    assert "optional" in blob
    assert "captive" in blob or "prisoner" in blob or "free" in blob


def test_freeing_prisoner_message_names_warden_reaction():
    _, hero = _hero(**{VAULT_HAZARD_FLAG: True})
    outcome = try_moral_choice(hero, "free the prisoner")
    assert outcome and outcome[0] is True
    assert "reaction" in outcome[1].casefold()
    assert hero.quest_flags.get("mc_freed_prisoner")


def test_abandon_prisoner_message_names_hazard_penalty():
    _, hero = _hero(**{VAULT_HAZARD_FLAG: True})
    outcome = try_moral_choice(hero, "leave them")
    assert outcome and outcome[0] is False
    assert "dc" in outcome[1].casefold() or "+2" in outcome[1]
    assert hero.quest_flags.get("mc_abandoned_prisoner")


def test_pit_scene_risk_and_attack_chip_reflect_prep():
    _, hero = _hero(
        PIT,
        vault_briefed_bandits=True,
        warden_bell_weakness=True,
        mc_freed_prisoner=True,
    )
    pkg = build_scene_package(hero)
    assert pkg
    risk = next(r for r in pkg["risks"] if r["risk_id"] == "pit_bell_warden_fight")
    summary = risk["summary"].casefold()
    assert "dc 11" in summary or "chorus" in summary
    assert "advantage" in summary
    assert "reaction" in summary
    attack = next(i for i in pkg["interactions"] if i["interaction_id"] == "pit.attack_warden")
    assert "advantage" in (attack.get("outcomes_summary") or "").casefold()


def test_caldus_briefing_mentions_optional_vault_prep():
    game, hero = _hero(
        SHRINE,
        bandit_shrine_evidence=True,
        bell_quest_complete=True,
        vault_hint_given=True,
    )
    hero.inventory.append("Shrine goods ledger")
    result, _ = game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    joined = " ".join(result.events).casefold()
    assert "optional" in joined
    assert "echo" in joined or "shard" in joined
    assert "captive" in joined or "prisoner" in joined or "reaction" in joined


def test_vault_exhausted_guidance_mentions_optional_prep():
    _, hero = _hero(vault_first_descent_story_awarded=True)
    hero.inventory.append("Echo shard")
    slug = location_slug(VAULT)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    text = exhausted_revisit_guidance(hero).casefold()
    assert "optional" in text or "shard" in text or "captive" in text


def test_vault_exhausted_guidance_omits_resolved_captive():
    from app.engine.combat_effects import VAULT_HAZARD_FLAG

    _, hero = _hero(
        vault_first_descent_story_awarded=True,
        mc_freed_prisoner=True,
        **{VAULT_HAZARD_FLAG: True},
    )
    hero.inventory.append("Echo shard")
    slug = location_slug(VAULT)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    text = exhausted_revisit_guidance(hero).casefold()
    assert "echo shard" in text
    assert "captive" not in text
    assert "prisoner" not in text


def test_skipping_prep_still_allows_pit_fight_summary():
    _, hero = _hero(PIT)
    summary = vault_pit_risk_summary(hero).casefold()
    assert "boss" in summary or "level 3" in summary
    assert "no special preparation" in summary or "still fight" in summary
    # Mechanics flags untouched
    assert not hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def test_completed_vault_no_longer_spends_preparation_resources():
    from app.engine.chapter_one_prep import (
        try_detect_magic_vault_bells,
        try_echo_shard_vault,
        try_study_scribe_chalk,
    )

    game, hero = _hero(chapter_one_complete=True, mc_freed_prisoner=True)
    hero.inventory.append("Echo shard")
    hero.known_spells = ["Detect Magic"]
    hero.spell_slots = {1: 1}
    flags_before = dict(hero.quest_flags)
    for result in (
        try_study_scribe_chalk(game, hero, "study the chalk"),
        try_detect_magic_vault_bells(hero, "detect magic"),
        try_echo_shard_vault(hero, "use echo shard"),
    ):
        assert result is not None
        assert not result.state_changed
        assert not result.costs_adventure_mana
        assert "has fallen" in " ".join(result.events)
    assert hero.spell_slots == {1: 1}
    assert "Echo shard" in hero.inventory
    assert hero.quest_flags == flags_before
    assert "has fallen" in " ".join(vault_approach_prep_facts(hero))
    assert "has fallen" in vault_pit_risk_summary(hero)


def test_active_new_chorus_source_overrides_spent_sources():
    _, hero = _hero(vault_briefed_bandits=True, vault_briefed_bandits_spent=True,
                    vault_scribe_chorus_tip=True, vault_scribe_chorus_tip_spent=True,
                    bandit_captain_chorus_tip=True)
    assert "DC 11 instead of 13" in " ".join(vault_approach_prep_facts(hero))
    assert "DC 11 once" in vault_pit_risk_summary(hero)


def test_detect_magic_not_suggested_without_slot():
    _, hero = _hero()
    hero.known_spells = ["Detect Magic"]
    hero.spell_slots = {}
    assert "Detect Magic on vault bells" not in vault_pit_risk_summary(hero)
    assert not any(i['interaction_id'] == 'vault.detect_magic_bells' for i in build_scene_package(hero)['interactions'])
    hero.spell_slots = {1: 1}
    assert "Detect Magic on vault bells" in vault_pit_risk_summary(hero)
    assert any(i['interaction_id'] == 'vault.detect_magic_bells' for i in build_scene_package(hero)['interactions'])


def test_caldus_does_not_promise_spent_coaching_again():
    game, hero = _hero(SHRINE, pit_toll_carving_studied=True, sage_vault_toll_lore=True,
                       vault_briefed_bandits=True, vault_briefed_bandits_spent=True,
                       bell_quest_complete=True)
    result, _ = game.resolve_action(hero, "ask Caldus about the Warden's tolls", None)
    assert "already used that coaching" in " ".join(result.events)
    assert hero.quest_flags['vault_briefed_bandits_spent']


def test_spent_scribe_repeat_does_not_promise_future_advantage():
    from app.engine.chapter_one_prep import try_study_scribe_chalk
    game, hero = _hero(mc_freed_prisoner=True, vault_scribe_chorus_tip=True, vault_scribe_chorus_tip_spent=True)
    before = dict(hero.quest_flags)
    result = try_study_scribe_chalk(game, hero, "study the chalk")
    assert "already been spent" in " ".join(result.events)
    assert not result.state_changed and not result.costs_adventure_mana
    assert hero.quest_flags == before


def test_pit_summary_distinguishes_resolved_preparation_and_hazard():
    from app.engine.combat_effects import VAULT_GUILT_HAZARD_FLAG
    _, hero = _hero(PIT, mc_abandoned_prisoner=True, warden_bell_weakness=True,
                    warden_bell_weakness_spent=True, vault_detect_magic_chorus_tip=True,
                    vault_detect_magic_chorus_tip_spent=True, **{VAULT_GUILT_HAZARD_FLAG: True})
    summary = vault_pit_risk_summary(hero)
    assert "Already resolved" in summary
    assert "abandonment guilt tremor" in summary
    assert "vault hazards DC +2" not in summary
    assert "No active preparation remains" in summary
    assert "No special preparation recorded" not in summary
