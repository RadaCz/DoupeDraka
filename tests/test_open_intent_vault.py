"""Location-scoped Open Intent — Vault of Echoes free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.director.vault_open_intent import classify_vault_approach, vault_open_intent_proposal
from app.engine.models import CharacterState
from app.engine.moral_choices import try_moral_choice
from app.engine.service import GameEngine
from app.settings import get_settings

VAULT = "The Vault of Echoes"


def _hero_at_vault(**flags: bool) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Vault Intent", "human", "wizard")
    hero.location = VAULT
    hero.quest_flags["vault_unlocked"] = True
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Osvobodím vězně z řetězů.", "free"),
        ("Rozbiju řetězy a osvobodím zajatce.", "free_force"),
        ("Osvobodím zajatce", "free"),
        ("Přeříznu řetězy zajatci", "free_force"),
        ("Pustím zajatého písaře", "free"),
        ("I'll free the prisoner.", "free"),
        ("Break the chains and release the captive.", "free_force"),
        ("Cut the prisoner's chains.", "free_force"),
        ("Release the chained scribe.", "free"),
        ("Force the prisoner's chains.", "free_force"),
        ("Nechám vězně a jdu dál.", "abandon"),
        ("Opustím zajatce", "abandon"),
        ("Ignoruji zajatce", "abandon"),
        ("Nechám písaře v řetězech", "abandon"),
        ("Leave them and move on.", "abandon"),
        ("Abandon the chained scribe.", "abandon"),
        ("Ignore the captive.", "abandon"),
        ("leave", "confirm_depart"),
        ("walk", "confirm_depart"),
        ("walk away", "confirm_depart"),
        ("I'll just leave.", "confirm_depart"),
        ("odejdi", "confirm_depart"),
        ("jdi dál", "confirm_depart"),
        ("nech", "confirm_depart"),
        ("Přiložím útržek echa ke zvonům.", "echo_shard"),
        ("Přiložím střep ozvěny ke zvonům.", "echo_shard"),
        ("Použít střep ozvěny na zvony", "echo_shard"),
        ("Použiji střep na zvony", "echo_shard"),
        ("Vložím střep do zvonů", "echo_shard"),
        ("Oslabím zvony střípkem ozvěny", "echo_shard"),
        ("Oslabím strážce střípkem", "echo_shard"),
        ("Use the echo shard on the bells.", "echo_shard"),
        ("Hold the shard against the hanging bells.", "echo_shard"),
        ("Weaken the warden with the echo shard.", "echo_shard"),
        ("Weaken the bells with the echo shard.", "echo_shard"),
        ("Spend the echo shard on the bells.", "echo_shard"),
        ("Zkusím tu něco udělat.", "ambiguous"),
        ("What should I do about the prisoner?", "ambiguous"),
        ("travel to The Forgotten Crypt", None),
        ("sneak past the bandits", None),
    ],
)
def test_classify_vault_approaches_cs_en(phrase, approach):
    assert classify_vault_approach(phrase) == approach


def test_lite_maps_free_and_abandon_after_hazard():
    _, hero = _hero_at_vault(vault_falling_stones_triggered=True)
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.free_prisoner" in ids
    assert "vault.abandon_prisoner" in ids

    free = lite_interpret("Osvobodím vězně z řetězů.", pkg, language="cs")
    assert free is not None
    assert free.interaction_id == "vault.free_prisoner"

    leave = lite_interpret("Leave them and move on.", pkg, language="en")
    assert leave is not None
    assert leave.interaction_id == "vault.abandon_prisoner"


@pytest.mark.parametrize(
    "phrase,language,interaction_id",
    [
        ("Cut the prisoner's chains.", "en", "vault.free_prisoner_force"),
        ("Release the chained scribe.", "en", "vault.free_prisoner"),
        ("Abandon the chained scribe.", "en", "vault.abandon_prisoner"),
        ("Osvobodím zajatce", "cs", "vault.free_prisoner"),
        ("Přeříznu řetězy zajatci", "cs", "vault.free_prisoner_force"),
        ("Pustím zajatého písaře", "cs", "vault.free_prisoner"),
        ("Opustím zajatce", "cs", "vault.abandon_prisoner"),
        ("Ignoruji zajatce", "cs", "vault.abandon_prisoner"),
        ("Nechám písaře v řetězech", "cs", "vault.abandon_prisoner"),
    ],
)
def test_natural_zajatec_scribe_binds_after_hazard(phrase, language, interaction_id):
    """CS zajatec/písař and EN cut-chains/scribe must bind captive chips, not narrate."""
    _, hero = _hero_at_vault(vault_falling_stones_triggered=True)
    pkg = build_scene_package(hero)
    assert interaction_id in {row["interaction_id"] for row in pkg["interactions"]}

    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == interaction_id
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_lite_maps_echo_shard_when_held():
    _, hero = _hero_at_vault()
    hero.inventory.append("Echo shard")
    pkg = build_scene_package(hero)
    assert "vault.echo_shard_weakness" in {row["interaction_id"] for row in pkg["interactions"]}

    use = lite_interpret("Use the echo shard on the bells.", pkg, language="en")
    assert use is not None
    assert use.interaction_id == "vault.echo_shard_weakness"

    # CS UI label for the item/chip — free text must bind the same handler.
    cs = lite_interpret("Použít střep ozvěny na zvony", pkg, language="cs")
    assert cs is not None
    assert cs.interaction_id == "vault.echo_shard_weakness"
    assert cs.needs_clarification is False


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Weaken the warden with the echo shard.", "en"),
        ("Weaken the bells with the echo shard.", "en"),
        ("Vložím střep do zvonů", "cs"),
        ("Oslabím strážce střípkem ozvěny", "cs"),
        ("Oslabím zvony střípkem", "cs"),
    ],
)
def test_natural_weaken_echo_shard_binds_when_held(phrase, language):
    """Weaken/vložit/oslabím wording must bind the chip, not narrate away."""
    _, hero = _hero_at_vault()
    hero.inventory.append("Echo shard")
    pkg = build_scene_package(hero)
    assert "vault.echo_shard_weakness" in {row["interaction_id"] for row in pkg["interactions"]}

    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "vault.echo_shard_weakness"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_free_before_hazard_clarifies_without_mutation():
    game, hero = _hero_at_vault()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = vault_open_intent_proposal("I'll free the prisoner.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


def test_bare_leave_after_hazard_clarifies_without_abandon():
    game, hero = _hero_at_vault(vault_falling_stones_triggered=True)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    assert "vault.abandon_prisoner" in {row["interaction_id"] for row in pkg["interactions"]}

    en = vault_open_intent_proposal("leave", pkg, language="en")
    assert en is not None
    assert en.needs_clarification is True
    assert en.interaction_id is None
    assert "leave them" in (en.clarification_question or "").casefold()

    cs = vault_open_intent_proposal("odejdi", pkg, language="cs")
    assert cs is not None
    assert cs.needs_clarification is True
    assert "vězn" in (cs.clarification_question or "").casefold()

    walk = lite_interpret("walk away", pkg, language="en")
    assert walk is not None
    assert walk.needs_clarification is True
    assert walk.interaction_id is None
    assert hero.quest_flags == before
    assert try_moral_choice(hero, "walk away") is None
    assert game is not None


def test_bare_leave_before_captive_surfaces_does_not_abandon():
    _, hero = _hero_at_vault()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    assert "vault.abandon_prisoner" not in {row["interaction_id"] for row in pkg["interactions"]}
    assert vault_open_intent_proposal("leave", pkg, language="en") is None
    assert vault_open_intent_proposal("walk", pkg, language="cs") is None
    assert try_moral_choice(hero, "leave") is None
    assert try_moral_choice(hero, "jdi dál") is None
    assert hero.quest_flags == before


def test_explicit_abandon_before_hazard_clarifies_without_mutation():
    _, hero = _hero_at_vault()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = vault_open_intent_proposal("Leave them and move on.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert not hero.quest_flags.get("mc_abandoned_prisoner")


@pytest.mark.asyncio
async def test_interpret_bare_leave_is_clarification_without_flag():
    _, hero = _hero_at_vault(vault_falling_stones_triggered=True)
    before = dict(hero.quest_flags)
    result = await interpret_player_text(
        "leave",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "clarification"
    assert "captive" in result.player_message.casefold()
    assert hero.quest_flags == before
    assert not hero.quest_flags.get("mc_abandoned_prisoner")


def test_ambiguous_vault_intent_asks_without_mutation():
    game, hero = _hero_at_vault(vault_falling_stones_triggered=True)
    hero.inventory.append("Echo shard")
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = vault_open_intent_proposal("Zkusím tu něco udělat.", pkg, language="cs")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game is not None


@pytest.mark.parametrize("phrase,expected", [
    ("Release the captive using Mage Hand.", "vault.free_prisoner_mage_hand"),
    ("Osvobodím vězně magickou rukou.", "vault.free_prisoner_mage_hand"),
    ("Release the captive with thieves' tools.", "vault.free_prisoner_tools"),
    ("Osvobodím zajatce zlodějskými nástroji.", "vault.free_prisoner_tools"),
    ("Force the chains using Guidance.", "vault.free_prisoner_force_guidance"),
])
def test_explicit_captive_method_is_not_replaced_by_generic_mercy(phrase, expected):
    package = {
        "location_id": VAULT,
        "interactions": [
            {"interaction_id": "vault.free_prisoner", "suggested_action_text": "free the prisoner"},
            {"interaction_id": "vault.free_prisoner_force", "suggested_action_text": "force the prisoner's chains"},
            {"interaction_id": expected, "suggested_action_text": "specific method"},
        ],
    }
    proposal = vault_open_intent_proposal(phrase, package)
    assert proposal and proposal.interaction_id == expected
    assert not proposal.needs_clarification
    package["interactions"].pop()
    unavailable = vault_open_intent_proposal(phrase, package)
    assert unavailable and unavailable.needs_clarification
    assert unavailable.interaction_id is None


def test_unavailable_force_has_clarification_not_key_error():
    _, hero = _hero_at_vault()
    proposal = vault_open_intent_proposal("Break the chains.", build_scene_package(hero))
    assert proposal and proposal.needs_clarification
