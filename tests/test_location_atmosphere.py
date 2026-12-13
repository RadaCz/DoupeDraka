"""State-aware Chapter One location atmosphere — travel + ScenePackage continuity."""

import random

from app.director.scene_package import build_scene_package
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.service import GameEngine


def _hero(location: str = "The Whispering Cellar", **flags):
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Wanderer", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_bandit_camp_atmosphere_changes_after_evidence():
    _, hero = _hero("The Bandit Camp")
    before = location_arrival_atmosphere(hero)
    assert "bandit captain drills" in before.casefold()

    hero.quest_flags["bandit_shrine_evidence"] = True
    after = location_arrival_atmosphere(hero)
    assert "drill-yard is empty" in after.casefold()
    assert "drills recruits" not in after.casefold()


def test_return_travel_narrates_post_evidence_camp():
    game, hero = _hero("The Goblin Market", bandit_shrine_evidence=True)
    hero.visited_locations = ["The Goblin Market", "The Bandit Camp"]
    result, _ = game._travel(hero, "travel to The Bandit Camp")
    assert result.state_changed
    assert hero.location == "The Bandit Camp"
    assert any("drill-yard is empty" in line.casefold() for line in result.events)
    assert not any("drills recruits" in line.casefold() for line in result.events)


def test_scene_package_bandit_camp_does_not_claim_living_captain_after_ledger():
    _, hero = _hero(
        "The Bandit Camp",
        bandit_shrine_evidence=True,
    )
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "drill-yard is empty" in facts
    assert "drills recruits" not in facts


def test_shrine_atmosphere_after_bell_return():
    _, hero = _hero("The Shrine of the Forgotten", bell_quest_complete=True)
    line = location_arrival_atmosphere(hero)
    assert "brass returned" in line.casefold()
    assert "asks you to return" not in line.casefold()


def test_pit_atmosphere_after_chapter_complete():
    _, hero = _hero(
        "The Bell Warden's Pit",
        vault_unlocked=True,
        chapter_one_complete=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "quiet" in line.casefold()
    assert "stirs" not in line.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "silence marks the end" in facts
    assert "bell warden stirs" not in facts


def test_fail_forward_ready_camp_points_to_steel():
    _, hero = _hero(
        "The Bandit Camp",
        bandit_stealth_challenge_done=True,
        bandit_social_challenge_done=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "steel" in line.casefold()
    assert "drills recruits" not in line.casefold()


def test_corridor_atmosphere_after_panel_and_after_chapter():
    _, hero = _hero("The Sunken Corridor", cellar_panel_opened=True, bell_quest_accepted=True)
    mid = location_arrival_atmosphere(hero)
    assert "wet footprints" in mid.casefold()
    assert "mara" not in mid.casefold()

    hero.quest_flags["chapter_one_complete"] = True
    after = location_arrival_atmosphere(hero)
    assert "already walked" in after.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "already walked" in facts


def test_vault_atmosphere_remembers_freed_captive():
    _, hero = _hero(
        "The Vault of Echoes",
        vault_unlocked=True,
        mc_freed_prisoner=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "empty shackles" in line.casefold()
    assert "captive" in line.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "empty shackles" in facts


def test_crypt_atmosphere_after_sarcophagus_inspect():
    _, hero = _hero("The Forgotten Crypt")
    before = location_arrival_atmosphere(hero)
    assert "burial rite gone wrong" in before.casefold()

    hero.quest_flags["crypt_sarcophagus_inspected"] = True
    after = location_arrival_atmosphere(hero)
    assert "echo shard" in after.casefold()
    assert "wards" in after.casefold()
    assert "burial rite gone wrong" not in after.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "echo shard" in facts
    assert "wards" in facts
    objects = package.get("objects") or []
    sarcophagus = next(obj for obj in objects if obj.get("object_id") == "crypt_sarcophagus")
    assert sarcophagus.get("state") == "warded"


def test_crypt_return_after_relic_claimed_empty_niche():
    _, hero = _hero(
        "The Forgotten Crypt",
        crypt_sarcophagus_inspected=True,
        crypt_relic_claimed=True,
    )
    hero.inventory.append("Echo shard")
    line = location_arrival_atmosphere(hero)
    assert "empty niche" in line.casefold() or "already" in line.casefold()
    assert "burial rite gone wrong" not in line.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "already in your pack" in facts
    objects = package.get("objects") or []
    sarcophagus = next(obj for obj in objects if obj.get("object_id") == "crypt_sarcophagus")
    assert sarcophagus.get("state") == "claimed"


def test_return_travel_narrates_inspected_crypt():
    game, hero = _hero(
        "The Vault of Echoes",
        crypt_sarcophagus_inspected=True,
        vault_unlocked=True,
    )
    hero.visited_locations = ["The Vault of Echoes", "The Forgotten Crypt"]
    result, _ = game._travel(hero, "travel to The Forgotten Crypt")
    assert result.state_changed
    assert hero.location == "The Forgotten Crypt"
    assert any("echo shard" in line.casefold() for line in result.events)
    assert not any("burial rite gone wrong" in line.casefold() for line in result.events)


def test_crypt_survey_after_inspect_does_not_claim_untouched():
    from app.engine.discoveries import clue_flag, exhausted_revisit_guidance, location_slug, track_flag

    _, hero = _hero(
        "The Forgotten Crypt",
        crypt_sarcophagus_inspected=True,
    )
    slug = location_slug("The Forgotten Crypt")
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    text = exhausted_revisit_guidance(hero).casefold()
    assert "wards" in text or "study" in text
    assert "still waits for a careful investigation" not in text


def test_return_travel_narrates_post_chapter_corridor():
    game, hero = _hero(
        "The Whispering Cellar",
        cellar_panel_opened=True,
        chapter_one_complete=True,
    )
    hero.visited_locations = ["The Whispering Cellar", "The Sunken Corridor"]
    result, _ = game._travel(hero, "travel to The Sunken Corridor")
    assert result.state_changed
    assert hero.location == "The Sunken Corridor"
    assert any("already walked" in line.casefold() for line in result.events)


def test_river_atmosphere_distinguishes_crossing_methods_and_failure():
    cases = (
        ("river_chain_secured", "chain you secured"),
        ("river_acrobatics_crossed", "found your footing"),
        ("river_shard_parted", "echo shard"),
        ("river_acrobatics_slipped", "where you slipped"),
    )
    for flag, expected in cases:
        _, hero = _hero("The Underground River", **{flag: True})
        before = dict(hero.quest_flags)
        assert expected in location_arrival_atmosphere(hero).casefold()
        assert expected in " ".join(build_scene_package(hero)["description_facts"]).casefold()
        assert hero.quest_flags == before


def test_successful_river_crossing_takes_priority_over_old_failure():
    _, hero = _hero("The Underground River", river_acrobatics_slipped=True, river_chain_secured=True)
    line = location_arrival_atmosphere(hero).casefold()
    assert "chain you secured" in line
    assert "out of reach" not in line


def test_crypt_claimed_but_spent_relic_does_not_reappear_in_description():
    _, hero = _hero(
        "The Forgotten Crypt",
        crypt_sarcophagus_inspected=True,
        crypt_relic_claimed=True,
        warden_bell_weakness=True,
    )
    before = (list(hero.inventory), dict(hero.quest_flags))
    assert "no longer in your pack" in location_arrival_atmosphere(hero)
    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "no longer in your pack" in facts
    assert "already in your pack" not in facts
    assert "take the echo shard to the vault bells" not in facts
    assert before == (hero.inventory, hero.quest_flags)


def test_completed_chapter_does_not_complete_unclaimed_crypt_relic():
    _, hero = _hero("The Forgotten Crypt", chapter_one_complete=True)
    assert "burial rite gone wrong" in location_arrival_atmosphere(hero)
    hero.quest_flags["crypt_sarcophagus_inspected"] = True
    assert "study them before you take it" in location_arrival_atmosphere(hero)
    package = build_scene_package(hero)
    assert any(row["interaction_id"] == "crypt.investigate_relic" for row in package["interactions"])
