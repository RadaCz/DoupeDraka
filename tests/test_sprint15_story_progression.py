"""Sprint 15 — story-paced XP, vault first descent, idempotency."""

import json
import random
import uuid

import pytest
from fastapi.testclient import TestClient

from app.api import _decode_action_receipt_response, app
from app.engine.chapter_one_progression import (
    FLAG_VAULT_DESCENT_SPAWNED,
    FLAG_VAULT_DESCENT_STORY_XP,
    FLAG_VAULT_ROUTE_XP,
    VAULT_FIRST_DESCENT_STORY_XP,
    VAULT_ROUTE_REVEAL_XP,
)
from app.engine.models import MonsterState
from app.engine.quests import resolve_main_quest_step
from app.engine.service import GameEngine
from app.db import init_db
from tools.simulate_story_main_path import CLASSES, SEEDS, simulate_main_path

client = TestClient(app)


@pytest.fixture
def setup_db():
    import asyncio

    asyncio.run(init_db())
    yield


def _level_up(game, hero):
    return game._level_up(hero)


def test_legacy_action_receipt_without_event_identity_remains_readable():
    response = _decode_action_receipt_response({
        "events": ["Exploration roll: 4."],
        "narration": "Dust stirs in the old passage.",
        "character": {"name": "Archive"},
        "_idempotency_action": "look around",
    })

    assert response.journal_event_id is None
    assert response.events == ["Exploration roll: 4."]
    assert response.character["name"] == "Archive"


def test_vault_route_xp_idempotent():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {"bell_quest_complete": True}
    first = resolve_main_quest_step(hero, "talk", "accept_caldus", game._level_up)
    assert first and first.state_changed
    assert hero.quest_flags[FLAG_VAULT_ROUTE_XP]
    xp_after_first = hero.xp
    second = resolve_main_quest_step(hero, "talk", "accept_caldus", game._level_up)
    assert second and not second.state_changed
    assert hero.xp == xp_after_first


def test_vault_first_descent_only_on_vault_entry():
    game = GameEngine(random.Random(99))
    hero = game.create_character(1, "Route", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {"vault_unlocked": True, "vault_hint_given": True}
    _, monster = game._travel(hero, "travel to The Sunken Corridor")
    assert monster is None
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_VAULT_DESCENT_SPAWNED)
    _, monster = game._travel(hero, "travel to The Vault of Echoes")
    assert monster is not None
    assert hero.in_combat
    assert hero.quest_flags.get(FLAG_VAULT_DESCENT_SPAWNED)


def test_vault_first_descent_story_xp_once():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "B", "human", "fighter")
    hero.quest_flags = {
        "vault_unlocked": True,
        "vault_first_descent_spawned": True,
        "_vault_descent_cleared_kill": True,
    }
    hero.location = "The Vault of Echoes"
    from app.engine.chapter_one_progression import award_vault_first_descent_story_xp

    events1, _, ok1 = award_vault_first_descent_story_xp(hero, game._level_up)
    assert ok1 and events1
    assert hero.quest_flags[FLAG_VAULT_DESCENT_STORY_XP]
    xp = hero.xp
    events2, _, ok2 = award_vault_first_descent_story_xp(hero, game._level_up)
    assert not ok2 and not events2
    assert hero.xp == xp


@pytest.mark.slow
@pytest.mark.timeout(600)
@pytest.mark.parametrize("character_class", CLASSES)
@pytest.mark.parametrize("seed", SEEDS)
def test_main_story_reaches_level_3_without_search(character_class, seed):
    row = simulate_main_path(character_class, seed, include_crypt=False)
    assert row["vault_story_awarded"]
    assert row["vault_route_xp"]
    assert row["level"] >= 3, row


@pytest.mark.slow
@pytest.mark.timeout(600)
def test_main_story_optional_crypt_still_level_3():
    row = simulate_main_path("fighter", 42, include_crypt=True)
    assert row["level"] >= 3


def test_xp_budget_main_path_fighter():
    """30 bell + 50 vault + ~35 kobold + 85 descent = ~200 XP → level 3.

    Bandit evidence adds a separate +50 story XP when the ledger is secured
    (stealth/social/captain) so skill paths do not need vault survey grind.
    """
    game = GameEngine(random.Random(42))
    hero = game.create_character(1, "Budget", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {"bell_found": True, "bell_acquired": True}
    hero.inventory.append("Shrine bell")
    resolve_main_quest_step(hero, "return", "return_bell", game._level_up)
    assert hero.xp == 30
    hero.quest_flags["bell_quest_complete"] = True
    resolve_main_quest_step(hero, "talk", "accept_caldus", game._level_up)
    assert hero.xp == 80
    hero.location = "The Sunken Corridor"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_hint_given"] = True
    _, monster = game._travel(hero, "travel to The Vault of Echoes")
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    while monster and monster.hp > 0:
        _, monster = resolve_combat_action_for_simulation(game, hero, f"attack {monster.name}", monster)
    assert hero.quest_flags[FLAG_VAULT_DESCENT_STORY_XP]
    assert hero.level >= 3


def test_xp_budget_without_bandit_evidence_still_reaches_l3():
    """Refuse / skip-evidence paths must still hit L3 after descent — no survey grind."""
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "NoEvidence", "human", "rogue")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {"bell_found": True, "bell_acquired": True, "mc_refused_bandit": True}
    hero.inventory.append("Shrine bell")
    resolve_main_quest_step(hero, "return", "return_bell", game._level_up)
    resolve_main_quest_step(hero, "talk", "accept_caldus", game._level_up)
    assert not hero.quest_flags.get("story_xp_bandit_evidence_awarded")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_hint_given"] = True
    _, monster = game._travel(hero, "travel to The Vault of Echoes")
    while monster and monster.hp > 0:
        _, monster = resolve_combat_action_for_simulation(
            game, hero, f"attack {monster.name}", monster
        )
    assert hero.quest_flags[FLAG_VAULT_DESCENT_STORY_XP]
    assert hero.level >= 3, f"expected L3 without evidence/survey, got L{hero.level} xp={hero.xp}"


def test_crypt_triggers_level_up_when_enough_xp():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "C", "human", "wizard")
    hero.location = "The Forgotten Crypt"
    from app.engine.crypt_relic import try_crypt_relic_action

    try_crypt_relic_action(game, hero, "inspect the sarcophagus", game._level_up)

    def pass_check(char, skill, dc, **kw):
        from app.engine.models import RollResult

        return RollResult("1d20", (18,), 0, 18), True, ""

    game.skill_check = pass_check  # type: ignore[method-assign]
    try_crypt_relic_action(game, hero, "investigate the relic", game._level_up)
    assert hero.quest_flags["crypt_relic_claimed"]
    assert hero.xp == 10
    assert "Echo shard" in hero.inventory


def test_bell_warden_gate_unchanged():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Low", "human", "fighter")
    hero.level = 2
    hero.quest_flags = {"vault_unlocked": True}
    hero.location = "The Bell Warden's Pit"
    result, _ = game.resolve_action(hero, "attack the Bell Warden", None)
    assert not result.state_changed
    assert any("level 3" in e.casefold() or "reach at least level" in e.casefold() for e in result.events)


def test_stream_idempotency_no_double_state(setup_db):
    client.post("/auth/register", json={"username": "s15prog", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "s15prog", "password": "password123"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(
        "/characters",
        headers=headers,
        json={"name": "Idem", "race": "human", "character_class": "fighter"},
    ).json()
    cid = created["id"]
    idem = uuid.uuid4().hex
    action = "travel to The Whispering Cellar"
    first = client.post(
        f"/characters/{cid}/actions/stream",
        headers={**headers, "Idempotency-Key": idem},
        json={"action": action},
    )
    turn_lines = [
        line.removeprefix("data: ")
        for line in first.text.splitlines()
        if line.startswith("data: ")
    ]
    streamed_turn = json.loads(turn_lines[0])
    event_id = streamed_turn["journal_event_id"]
    assert isinstance(event_id, int)
    saved_events = client.get(f"/characters/{cid}/events", headers=headers).json()
    assert [event["id"] for event in saved_events] == [event_id]
    before = client.get(f"/characters/{cid}", headers=headers).json()
    replay = client.post(
        f"/characters/{cid}/actions/stream",
        headers={**headers, "Idempotency-Key": idem},
        json={"action": action},
    )
    replayed_turn = json.loads(next(
        line.removeprefix("data: ")
        for line in replay.text.splitlines()
        if line.startswith("data: ")
    ))
    assert replayed_turn["journal_event_id"] == event_id
    after = client.get(f"/characters/{cid}", headers=headers).json()
    assert after["xp"] == before["xp"]
    assert after["level"] == before["level"]
    assert after["quest_flags"] == before["quest_flags"]


def test_identical_independent_turns_keep_distinct_chronological_event_ids(setup_db, monkeypatch):
    """Matching story and rolls are separate events unless the request is a replay."""
    from app.engine.models import TurnResult
    from app.director.models import InterpretResult
    from app import api as api_module

    client.post("/auth/register", json={"username": "event_identity", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "event_identity", "password": "password123"}
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    character = client.post(
        "/characters",
        headers=headers,
        json={"name": "Echo", "race": "human", "character_class": "fighter"},
    ).json()
    character_id = character["id"]
    action = "inspect the chain"
    shared_events = ["The chain shivers. Perception check: 9 vs DC 12 — failure."]
    shared_resolution = {
        "schema_version": 1,
        "status": "resolved",
        "beats": [{
            "kind": "skill_check",
            "skill": "perception",
            "dc": 12,
            "success": False,
            "roll": {"dice": "1d20", "values": [7], "modifier": 2, "total": 9},
        }],
    }

    async def interpret(_text, _character, **_kwargs):
        return InterpretResult(kind="passthrough", action_text=action)

    def resolve(_character, _action, monster):
        return TurnResult(
            action,
            list(shared_events),
            False,
            resolution=shared_resolution,
        ), monster

    monkeypatch.setattr("app.director.interpret.interpret_player_text", interpret)
    monkeypatch.setattr(api_module.game, "resolve_action", resolve)
    monkeypatch.setattr(api_module.Narrator, "narrate_offline", lambda _context: "The chain shivers.")

    responses = [
        client.post(
            f"/characters/{character_id}/actions",
            headers={**headers, "Idempotency-Key": uuid.uuid4().hex},
            json={"action": action},
        )
        for _ in range(2)
    ]
    assert all(response.status_code == 200 for response in responses)
    first, second = (response.json() for response in responses)
    first_id = first["journal_event_id"]
    second_id = second["journal_event_id"]
    assert isinstance(first_id, int) and isinstance(second_id, int)
    assert first_id != second_id
    assert first["events"] == second["events"] == shared_events
    assert first["resolution"] == second["resolution"] == shared_resolution

    history = client.get(f"/characters/{character_id}/events", headers=headers)
    assert history.status_code == 200
    rows = history.json()
    assert [row["id"] for row in rows] == [first_id, second_id]
    assert rows[0]["action"] == rows[1]["action"] == action
    assert rows[0]["result"] == rows[1]["result"]
    assert rows[0]["resolution"] == rows[1]["resolution"] == shared_resolution


def test_descent_reward_requires_actual_descent_victory():
    from app.engine.chapter_one_progression import (
        award_vault_first_descent_story_xp,
        on_vault_descent_victory,
    )

    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Retry", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True, FLAG_VAULT_DESCENT_SPAWNED: True}
    hero.location = "The Sunken Corridor"
    xp = hero.xp
    on_vault_descent_victory(hero, "kobold")
    assert award_vault_first_descent_story_xp(hero, game._level_up) == ([], {}, False)
    hero.location = "The Vault of Echoes"
    on_vault_descent_victory(hero, "goblin")
    assert award_vault_first_descent_story_xp(hero, game._level_up) == ([], {}, False)
    assert hero.xp == xp
    assert not hero.quest_flags.get("_vault_descent_cleared_kill")
    on_vault_descent_victory(hero, "kobold")
    assert award_vault_first_descent_story_xp(hero, game._level_up)[2]
    assert hero.quest_flags[FLAG_VAULT_DESCENT_STORY_XP]
    assert award_vault_first_descent_story_xp(hero, game._level_up) == ([], {}, False)
