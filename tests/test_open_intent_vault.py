"""Location-scoped Open Intent — Vault of Echoes free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.director.vault_open_intent import classify_vault_approach, vault_open_intent_proposal
from app.engine.models import CharacterState
from app.engine.service import GameEngine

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
        ("Rozbiju řetězy a osvobodím zajatce.", "free"),
        ("I'll free the prisoner.", "free"),
        ("Break the chains and release the captive.", "free"),
        ("Nechám vězně a jdu dál.", "abandon"),
        ("Leave them and move on.", "abandon"),
        ("Ignore the captive.", "abandon"),
        ("Přiložím útržek echa ke zvonům.", "echo_shard"),
        ("Use the echo shard on the bells.", "echo_shard"),
        ("Hold the shard against the hanging bells.", "echo_shard"),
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


def test_lite_maps_echo_shard_when_held():
    _, hero = _hero_at_vault()
    hero.inventory.append("Echo shard")
    pkg = build_scene_package(hero)
    assert "vault.echo_shard_weakness" in {row["interaction_id"] for row in pkg["interactions"]}

    use = lite_interpret("Use the echo shard on the bells.", pkg, language="en")
    assert use is not None
    assert use.interaction_id == "vault.echo_shard_weakness"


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
