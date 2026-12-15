"""Location-scoped Open Intent — Underground River free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.river_open_intent import classify_river_approach, river_open_intent_proposal
from app.director.scene_package import build_scene_package
from app.engine.discoveries import FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED
from app.engine.models import CharacterState
from app.engine.service import GameEngine

RIVER = "The Underground River"
CLUE = "disc_clue_underground_river"


def _hero_at_river(**flags: bool) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "River Intent", "human", "wizard")
    hero.location = RIVER
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Prohlédnu si zlomený řetěz přívozu.", "inspect"),
        ("I'll inspect the broken ferry chain.", "inspect"),
        ("Examine the ferry chain.", "inspect"),
        ("Zajistím řetěz k kameni.", "secure"),
        ("Secure the ferry chain.", "secure"),
        ("Lash the chain tight.", "secure"),
        ("Opatrně přejdu po řetězu.", "balance"),
        ("Carefully balance along the ferry chain.", "balance"),
        ("balance across the wet stones", "balance"),
        ("I balance across the slick stones", "balance"),
        ("Přejdu po kluzkých kamenech", "balance"),
        ("Přejdu po kluzkém řetězu", "balance"),
        ("Přiložím útržek echa k vodě.", "echo_shard"),
        ("Přiložím střep ozvěny k vodě.", "echo_shard"),
        ("Použiji střep ozvěny na vodu.", "echo_shard"),
        ("Use the echo shard to part the water.", "echo_shard"),
        ("Půjdu do Zapomenuté krypty.", "travel_crypt"),
        ("Travel to The Forgotten Crypt", "travel_crypt"),
        ("Zkusím tu něco udělat.", "ambiguous"),
        ("What should I do about the ferry?", "ambiguous"),
        ("travel to The Goblin Market", None),
        ("sneak past the bandits", None),
    ],
)
def test_classify_river_approaches_cs_en(phrase, approach):
    assert classify_river_approach(phrase) == approach


def test_lite_maps_inspect_when_chain_available():
    _, hero = _hero_at_river()
    pkg = build_scene_package(hero)
    inspect = lite_interpret("Prohlédnu si zlomený řetěz přívozu.", pkg, language="cs")
    assert inspect is not None
    assert inspect.interaction_id == "river.inspect_chain"
    assert inspect.needs_clarification is False


def test_lite_maps_secure_and_balance_after_clue():
    _, hero = _hero_at_river(**{CLUE: True})
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "river.secure_chain" in ids
    assert "river.balance_chain" in ids

    secure = lite_interpret("Secure the ferry chain.", pkg, language="en")
    assert secure is not None
    assert secure.interaction_id == "river.secure_chain"

    balance = lite_interpret("Opatrně přejdu po řetězu.", pkg, language="cs")
    assert balance is not None
    assert balance.interaction_id == "river.balance_chain"


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Carefully balance along the ferry chain.", "en"),
        ("balance across the wet stones", "en"),
        ("I balance across the slick stones", "en"),
        ("Walk carefully across the wet stones", "en"),
        ("Opatrně přejdu po řetězu.", "cs"),
        ("Přejdu po kluzkých kamenech", "cs"),
        ("Přejdu po kluzkém řetězu", "cs"),
    ],
)
def test_natural_balance_wet_stones_binds(phrase, language):
    _, hero = _hero_at_river(**{CLUE: True})
    pkg = build_scene_package(hero)
    assert "river.balance_chain" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "river.balance_chain"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_lite_maps_echo_shard_when_held():
    _, hero = _hero_at_river(**{CLUE: True})
    hero.inventory.append("Echo shard")
    pkg = build_scene_package(hero)
    assert "river.use_echo_shard" in {row["interaction_id"] for row in pkg["interactions"]}

    use = lite_interpret("Use the echo shard to part the water.", pkg, language="en")
    assert use is not None
    assert use.interaction_id == "river.use_echo_shard"

    cs = lite_interpret("Přiložím střep ozvěny k vodě.", pkg, language="cs")
    assert cs is not None
    assert cs.interaction_id == "river.use_echo_shard"
    assert cs.needs_clarification is False


def test_secure_before_inspect_clarifies_without_mutation():
    game, hero = _hero_at_river()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = river_open_intent_proposal("Secure the ferry chain.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Secure the ferry chain again.", "en"),
        ("Zajistím řetěz znovu.", "cs"),
    ],
)
def test_failed_athletics_approach_cannot_be_rerolled_as_free_text(phrase, language):
    _, hero = _hero_at_river(**{CLUE: True, "river_chain_slipped": True})
    hero.inventory.append("Echo shard")
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "river.secure_chain" not in ids
    assert "river.balance_chain" in ids
    assert "river.use_echo_shard" in ids

    proposal = river_open_intent_proposal(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.needs_clarification
    assert proposal.interaction_id is None
    assert "balance" in (proposal.clarification_question or "").casefold() or "přejdi" in (proposal.clarification_question or "").casefold()
    assert "echo" in (proposal.clarification_question or "").casefold() or "echa" in (proposal.clarification_question or "").casefold()


def test_ambiguous_river_intent_asks_without_mutation():
    game, hero = _hero_at_river(**{CLUE: True})
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = river_open_intent_proposal("Zkusím tu něco udělat.", pkg, language="cs")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


@pytest.mark.parametrize("phrase,expected", [
    ("Zajistím řetěz s Guidance.", "river.secure_chain_guidance"),
    ("Carefully cross the chain using Guidance.", "river.balance_chain_guidance"),
])
def test_river_guidance_preserves_explicit_spell(phrase, expected):
    game = GameEngine()
    hero = game.create_character(1, "Guide", "human", "cleric")
    hero.location = RIVER
    hero.quest_flags[CLUE] = True
    proposal = lite_interpret(phrase, build_scene_package(hero))
    assert proposal and proposal.interaction_id == expected
    assert "Guidance" in proposal.normalized_action
    fighter = game.create_character(2, "Fighter", "human", "fighter")
    fighter.location = RIVER
    fighter.quest_flags[CLUE] = True
    denied = lite_interpret(phrase, build_scene_package(fighter))
    assert denied and denied.needs_clarification


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Secure the ferry chain with Guidance.", "en"),
        ("Zajistím řetěz s Guidance.", "cs"),
    ],
)
def test_post_slip_guidance_retry_accepts_free_text_once(phrase, language):
    game = GameEngine()
    hero = game.create_character(1, "Guide", "human", "cleric")
    hero.location = RIVER
    hero.quest_flags[CLUE] = True
    hero.quest_flags["river_chain_slipped"] = True

    retry = river_open_intent_proposal(
        phrase,
        build_scene_package(hero),
        language=language,
    )
    assert retry and not retry.needs_clarification
    assert retry.interaction_id == "river.secure_chain_guidance"
    assert "Guidance" in retry.normalized_action

    hero.quest_flags[FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED] = True
    spent = river_open_intent_proposal(
        phrase,
        build_scene_package(hero),
        language=language,
    )
    assert spent and spent.needs_clarification
    assert spent.interaction_id is None
    question = (spent.clarification_question or "").casefold()
    assert ("vyčerpaná" in question or "spent" in question)
    assert ("zranění" in question or "1d6" in question)
