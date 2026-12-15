"""Open Intent Phase 3 — natural NPC talk → existing talk handlers."""

from __future__ import annotations

import pytest

from app.director.chapter_one_catalog import CORRIDOR, MARKET, SHRINE
from app.director.lite_interpreter import lite_interpret
from app.director.npc_open_intent import classify_npc_open_intent, npc_open_intent_proposal
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str, **flags):
    game = GameEngine()
    hero = game.create_character(1, "Npc Intent", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


@pytest.mark.parametrize(
    "phrase,kind",
    [
        ("Zeptám se Mary na nebezpečí ve vodě", "talk"),
        ("Varuji Maru před tím, co sleduje vodu", "talk"),
        ("Promluvím s Marou o řece", "talk"),
        ("Ask Mara about the waterway danger", "talk"),
        ("Warn Mara what I saw on the water", "talk"),
        ("I want to hear Mara's advice about the flooded path", "talk"),
        ("talk to Caldus", "talk"),
        ("Ask Caldus about the shrine bell", "talk"),
        ("Something with Mara", "ambiguous"),
        ("Co mám říct Maře?", "ambiguous"),
        ("inspect the wet footprints", None),
        ("travel to The Goblin Market", None),
    ],
)
def test_classify_npc_open_intent(phrase, kind):
    assert classify_npc_open_intent(phrase) == kind


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Zeptám se Mary na nebezpečí ve vodě", "cs"),
        ("Varuji Maru před tím, co sleduje vodu", "cs"),
        ("Promluvím s Marou o řece", "cs"),
        ("Ask Mara about the waterway danger", "en"),
        ("Warn Mara what I saw on the water", "en"),
        ("I want to hear Mara's advice about the flooded path", "en"),
    ],
)
def test_corridor_mara_topical_maps_to_talk(phrase, language):
    _, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "corridor.talk_mara"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False
    assert "talk to Mara" in proposal.normalized_action


def test_ambiguous_mara_intent_clarifies_without_mutation():
    game, hero = _hero(CORRIDOR)
    before_flags = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = npc_open_intent_proposal("Something with Mara", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before_flags
    assert game is not None


@pytest.mark.parametrize(
    "location,phrase,language,fragment",
    [
        (SHRINE, "talk to Mara", "en", "Sunken Corridor"),
        (SHRINE, "Ask Mara about the river", "en", "Sunken Corridor"),
        (SHRINE, "Zeptám se Mary na nebezpečí", "cs", "Sunken Corridor"),
        (CORRIDOR, "talk to Caldus", "en", "Shrine"),
        (CORRIDOR, "Ask Caldus about the bell", "en", "Shrine"),
        (MARKET, "Warn Mara about the water", "en", "Sunken Corridor"),
    ],
)
def test_absent_npc_clarifies_instead_of_inventing(location, phrase, language, fragment):
    _, hero = _hero(location)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id is None
    assert proposal.needs_clarification is True
    assert fragment.casefold() in (proposal.clarification_question or "").casefold()
    assert hero.quest_flags == before


def test_engine_resolves_open_intent_mara_warning():
    game, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Ask Mara about the waterway danger", pkg, language="en")
    assert proposal is not None
    assert proposal.interaction_id == "corridor.talk_mara"
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result is not None
    assert hero.quest_flags.get("mara_warned")
    assert hero.quest_flags.get("heard_waterway_danger")
    events = " ".join(result.events).casefold()
    assert "mara" in events
    assert "water" in events or "danger" in events or "river" in events


def test_clarification_path_does_not_warn_mara():
    game, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Something with Mara", pkg, language="en")
    assert proposal and proposal.needs_clarification
    # Clarification proposals must not be executed as talk; flags stay clean.
    assert not hero.quest_flags.get("mara_warned")
    assert game is not None


def _post_chapter_shrine_hero(**extra_flags):
    flags = {
        "bell_quest_accepted": True,
        "bell_quest_complete": True,
        "bell_found": True,
        "bell_acquired": True,
        "vault_hint_given": True,
        "vault_unlocked": True,
        "chapter_one_complete": True,
    }
    flags.update(extra_flags)
    return _hero(SHRINE, **flags)


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Tell Caldus the Warden fell", "en"),
        ("talk to Caldus about the Bell Warden", "en"),
        ("report the Warden victory to Caldus", "en"),
        ("tell Caldus about the pit", "en"),
        ("Ohlásím Caldusovi, že Strážce padl", "cs"),
        ("Řekni Caldusovi o Bell Wardenovi", "cs"),
        ("Promluvím s Caldusem o jámě", "cs"),
    ],
)
def test_post_chapter_warden_report_maps_from_natural_wording(phrase, language):
    _, hero = _post_chapter_shrine_hero()
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "shrine.report_warden_victory" in ids
    assert "shrine.speak_caldus" not in ids
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "shrine.report_warden_victory"
    assert proposal.needs_clarification is False
    assert "bell warden" in proposal.normalized_action.casefold()


def test_natural_warden_report_sets_flag_and_clarification_does_not():
    from app.campaign_facts import fact_recall_line

    game, hero = _post_chapter_shrine_hero()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Tell Caldus the Warden fell", pkg, language="en")
    assert proposal and proposal.interaction_id == "shrine.report_warden_victory"
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("caldus_warden_victory_reported") is True
    events = " ".join(result.events).casefold()
    assert "warden" in events
    report_fact = next(
        row for row in hero.campaign_facts if row["fact_id"] == "story:caldus:warden_victory_reported"
    )
    assert fact_recall_line(report_fact) == "Caldus remembers you brought word that the Bell Warden fell."

    game2, hero2 = _post_chapter_shrine_hero()
    before = dict(hero2.quest_flags)
    pkg2 = build_scene_package(hero2)
    clarify = lite_interpret("Something with Caldus", pkg2, language="en")
    assert clarify and clarify.needs_clarification
    assert clarify.interaction_id is None
    assert hero2.quest_flags == before
    assert not hero2.quest_flags.get("caldus_warden_victory_reported")
    assert not any(
        row.get("fact_id") == "story:caldus:warden_victory_reported"
        for row in hero2.campaign_facts
    )


@pytest.mark.parametrize(
    "phrase,language,expected",
    [
        ("Zeptám se Mary na mokré stopy.", "cs", "corridor.talk_mara"),
        ("Ask Mara about the wet footprints.", "en", "corridor.talk_mara"),
        ("Prohlédnu mokré stopy.", "cs", "corridor.inspect_tracks"),
        ("Inspect the wet footprints.", "en", "corridor.inspect_tracks"),
        ("Promluvím s Marou a Caldusem.", "cs", None),
        ("Talk to Mara and Caldus.", "en", None),
        ("Nechci mluvit s Marou.", "cs", None),
        ("Don't ask Mara about the footprints.", "en", None),
    ],
)
def test_corridor_talk_and_exploration_do_not_steal_each_others_intents(phrase, language, expected):
    _, hero = _hero(CORRIDOR)
    before = dict(hero.quest_flags)
    proposal = lite_interpret(phrase, build_scene_package(hero), language=language)
    assert proposal is not None
    assert proposal.interaction_id == expected
    assert proposal.needs_clarification is (expected is None)
    assert hero.quest_flags == before


def test_roster_names_do_not_match_inside_other_words():
    assert classify_npc_open_intent("Ask about the nightmare") is None


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Ask Mara about Caldus.", "en"),
        ("Talk to Mara about Nib.", "en"),
        ("Zeptám se Mary na Calduse.", "cs"),
        ("Promluvím s Marou o Nibovi.", "cs"),
    ],
)
def test_dialogue_topic_npc_is_not_a_second_addressee(phrase, language):
    _, hero = _hero(CORRIDOR)
    proposal = lite_interpret(phrase, build_scene_package(hero), language=language)
    assert proposal and not proposal.needs_clarification
    assert proposal.interaction_id == "corridor.talk_mara"
    assert proposal.target_refs == ("mara",)


@pytest.mark.parametrize("phrase", [
    "Ask Mara and Caldus about the footprints.",
    "Zeptám se Mary a Calduse na stopy.",
    "Ask Caldus about Mara.",
])
def test_dialogue_does_not_choose_present_npc_over_actual_addressee(phrase):
    _, hero = _hero(CORRIDOR)
    proposal = lite_interpret(phrase, build_scene_package(hero))
    assert proposal and proposal.needs_clarification
    assert proposal.interaction_id is None


@pytest.mark.parametrize("phrase", [
    "Inspect the footprints near Mara.",
    "Inspect the note about Mara.",
    "Prohlédnu stopy u Mary.",
    "Prozkoumám zápis o Caldusovi.",
])
def test_npc_reference_alone_does_not_turn_exploration_into_dialogue(phrase):
    assert classify_npc_open_intent(phrase) is None


@pytest.mark.parametrize("phrase", ["Mara about the waterway", "Mara o řece"])
def test_npc_topic_shorthand_remains_available(phrase):
    assert classify_npc_open_intent(phrase) == "talk"


def test_corridor_inspection_near_mara_is_not_dialogue():
    _, hero = _hero(CORRIDOR)
    proposal = lite_interpret("Inspect the footprints near Mara.", build_scene_package(hero))
    assert proposal and not proposal.needs_clarification
    assert proposal.interaction_id == "corridor.inspect_tracks"
