"""Crypt relic claim → Vault-bell OPTIONS (diversion cost is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.crypt_relic import FLAG_CLAIMED, _grant_crypt_relic
from app.engine.service import GameEngine


def _crypt_ready(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Crypt", "human", "wizard")
    hero.location = "The Forgotten Crypt"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_claim_crypt_relic_writes_fact_and_opens_vault_bell_travel():
    game, hero = _crypt_ready(crypt_sarcophagus_inspected=True)
    result = _grant_crypt_relic(hero, "claim the echo relic", game._level_up)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_CLAIMED)
    assert "Echo shard" in hero.inventory
    assert any(
        f.get("fact_id") == "loot:crypt:echo_shard_claimed" for f in (hero.campaign_facts or [])
    )
    assert any("Vault bells" in line or "vault" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "crypt.take_shard_to_vault_bells" in ix_ids
    assert any("vault" in fact.casefold() and "bell" in fact.casefold() for fact in pkg["description_facts"])


def test_caldus_notices_unused_crypt_shard():
    game, hero = _crypt_ready(crypt_relic_claimed=True)
    hero.inventory.append("Echo shard")
    record_fact_for_quest_flag(hero, "crypt_relic_claimed")
    hero.location = "The Shrine of the Forgotten"
    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("crypt" in line.casefold() or "shard" in line.casefold() for line in caldus.events)
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any(
        "crypt" in fact.casefold() or "shard" in fact.casefold()
        for fact in shrine_pkg["description_facts"]
    )


def test_spent_shard_reinspection_is_truthful_and_cannot_grant_it_again():
    from app.engine.crypt_relic import try_crypt_relic_action

    game, hero = _crypt_ready(crypt_sarcophagus_inspected=True)
    _grant_crypt_relic(hero, "claim the echo relic", game._level_up)
    hero.inventory.remove("Echo shard")
    hero.quest_flags["warden_bell_weakness"] = True
    before = (hero.gold, hero.xp, list(hero.inventory), dict(hero.quest_flags))
    result, monster = try_crypt_relic_action(game, hero, "inspect the sarcophagus", game._level_up)
    assert monster is None
    assert not result.state_changed
    assert any("no longer in your pack" in line for line in result.events)
    assert before == (hero.gold, hero.xp, hero.inventory, hero.quest_flags)


def test_post_chapter_relic_claim_does_not_offer_obsolete_boss_preparation():
    game, hero = _crypt_ready(crypt_sarcophagus_inspected=True, chapter_one_complete=True)
    result = _grant_crypt_relic(hero, "claim the echo relic", game._level_up)
    assert "Echo shard" in hero.inventory
    assert any("already fallen" in line for line in result.events)
    assert not any("Vault bells before the Pit" in line for line in result.events)
    assert "crypt.take_shard_to_vault_bells" not in {
        row["interaction_id"] for row in build_scene_package(hero)["interactions"]
    }
