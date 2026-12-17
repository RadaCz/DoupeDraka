"""Location-scoped Open Intent — Forgotten Crypt free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.crypt_open_intent import classify_crypt_approach, crypt_open_intent_proposal
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState
from app.engine.service import GameEngine

CRYPT = "The Forgotten Crypt"


def _hero_at_crypt(**flags: bool) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Crypt Intent", "human", "wizard")
    hero.location = CRYPT
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Prohlédnu si prasklý sarkofág.", "inspect"),
        ("Prozkoumám tu hrobku.", "inspect"),
        ("Prohlédnu rakev ozvěny", "inspect"),
        ("Prozkoumám rakev", "inspect"),
        ("Otevřu rakev", "inspect"),
        ("I'll inspect the cracked sarcophagus.", "inspect"),
        ("Examine the niche in the crypt.", "inspect"),
        ("Examine the echo-touched coffin.", "inspect"),
        ("Look inside the coffin.", "inspect"),
        ("Studuju echo relikvii za ochranami.", "investigate"),
        ("Zkusím získat útržek echa.", "investigate"),
        ("Získám střep ozvěny ze sarkofágu", "investigate"),
        ("Seberu střep ozvěny", "investigate"),
        ("I'll investigate the relic wards.", "investigate"),
        ("Study the echo shard with History.", "investigate"),
        ("take the echo shard from the relic", "investigate"),
        ("Grab the Echo shard", "investigate"),
        ("Decipher the warding on the relic.", "investigate"),
        ("Zkusím tu něco udělat.", "ambiguous"),
        ("What should I do about the relic?", "ambiguous"),
        ("Nechci sahat na sarkofág.", "ambiguous"),
        ("travel to The Underground River", None),
        ("talk to Caldus", None),
        ("search the collapsed biers", None),
        ("prohledej máry", None),
    ],
)
def test_classify_crypt_approaches_cs_en(phrase, approach):
    assert classify_crypt_approach(phrase) == approach


def test_lite_maps_inspect_when_sarcophagus_available():
    _, hero = _hero_at_crypt()
    pkg = build_scene_package(hero)
    inspect = lite_interpret("Prohlédnu si prasklý sarkofág.", pkg, language="cs")
    assert inspect is not None
    assert inspect.interaction_id == "crypt.inspect_sarcophagus"
    assert inspect.needs_clarification is False


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Examine the echo-touched coffin.", "en"),
        ("Look inside the coffin.", "en"),
        ("Prohlédnu rakev ozvěny", "cs"),
        ("Prozkoumám rakev", "cs"),
        ("Otevřu rakev", "cs"),
    ],
)
def test_natural_coffin_rakev_binds_inspect(phrase, language):
    """Coffin/rakev wording must bind the sarcophagus chip, not narrate away."""
    _, hero = _hero_at_crypt()
    pkg = build_scene_package(hero)
    assert "crypt.inspect_sarcophagus" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "crypt.inspect_sarcophagus"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_lite_maps_investigate_after_inspect_flag():
    _, hero = _hero_at_crypt(crypt_sarcophagus_inspected=True)
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "crypt.investigate_relic" in ids

    study = lite_interpret("I'll investigate the relic wards.", pkg, language="en")
    assert study is not None
    assert study.interaction_id == "crypt.investigate_relic"


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("take the echo shard from the relic", "en"),
        ("Grab the Echo shard", "en"),
        ("claim the echo relic", "en"),
        ("Získám střep ozvěny ze sarkofágu", "cs"),
        ("Seberu střep ozvěny", "cs"),
        ("Vezmu relikvii", "cs"),
    ],
)
def test_natural_claim_echo_shard_binds_after_inspect(phrase, language):
    _, hero = _hero_at_crypt(crypt_sarcophagus_inspected=True)
    pkg = build_scene_package(hero)
    assert "crypt.investigate_relic" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "crypt.investigate_relic"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_investigate_before_inspect_clarifies_without_mutation():
    game, hero = _hero_at_crypt()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = crypt_open_intent_proposal("Study the echo relic.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


def test_ambiguous_crypt_intent_asks_without_mutation():
    game, hero = _hero_at_crypt()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = crypt_open_intent_proposal("Zkusím tu něco udělat.", pkg, language="cs")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


def test_claimed_relic_clarifies_without_mutation():
    game, hero = _hero_at_crypt(crypt_relic_claimed=True, crypt_sarcophagus_inspected=True)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = crypt_open_intent_proposal("I'll inspect the cracked sarcophagus.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


@pytest.mark.parametrize("phrase,skill", [
    ("Study the echo shard with History.", "History"),
    ("Study the relic with Arcana.", "Arcana"),
    ("Study the relic with Religion.", "Religion"),
])
def test_explicit_relic_skill_survives_validation(phrase, skill):
    from app.director.validator import validate_proposal

    _, hero = _hero_at_crypt(crypt_sarcophagus_inspected=True)
    package = build_scene_package(hero)
    proposal = lite_interpret(phrase, package)
    assert proposal and proposal.ability == skill
    validated = validate_proposal(proposal, package, hero)
    assert validated.ability == skill
    from app.engine.crypt_relic import _skill_for_action
    assert _skill_for_action(validated.normalized_action.casefold()) == skill


def test_detect_magic_on_crypt_wards_does_not_fall_back_to_skill_check():
    game = GameEngine()
    hero = game.create_character(1, "Caster", "human", "wizard")
    hero.location = CRYPT
    hero.quest_flags["crypt_sarcophagus_inspected"] = True
    from tests.test_spells import grant_wizard_spell

    grant_wizard_spell(hero, "Detect Magic")
    hero.spell_slots = {1: 1}
    proposal = lite_interpret("Study the wards using Detect Magic.", build_scene_package(hero))
    assert proposal and proposal.interaction_id == "crypt.detect_magic_wards"
    result, monster = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed and monster is None
    assert hero.spell_slots.get(1, 0) == 0
    assert hero.quest_flags.get("crypt_relic_claimed")
