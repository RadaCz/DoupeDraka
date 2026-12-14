"""ARCH-1.2 — resolution beats must not duplicate on API-style double-finalize."""

from __future__ import annotations

import asyncio
import random
from dataclasses import asdict
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.api import app
from app.db import Session, decode_character_state, encode_character_state, init_db
from app.director.models import InterpretResult
from app.engine.bell_warden_boss import BELL_CHORUS_DC
from app.engine.encounters import build_monster
from app.engine.equipment import load_character_state
from app.engine.models import MonsterState, RollResult
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import resolve_pending_ability_choice_for_test

client = TestClient(app)

pytestmark = pytest.mark.regress

TABLES = ("action_receipts", "energy_transactions", "api_keys", "events", "characters", "users")


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield
    import sqlalchemy

    async def cleanup():
        async with Session() as session:
            for table in TABLES:
                await session.execute(sqlalchemy.text(f"DELETE FROM {table}"))
            await session.commit()

    asyncio.run(cleanup())


@pytest.fixture
def auth(setup_db):
    client.post("/auth/register", json={"username": "journal_parity", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "journal_parity", "password": "password123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_finalize_clears_capture_buffer_so_second_pass_does_not_duplicate_beats():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Hero", "human", "fighter", None)
    hero.in_combat = True
    hero.combat_turn = "player"
    monster = MonsterState(
        name="Goblin",
        hp=12,
        max_hp=12,
        armor_class=13,
        attack_bonus=4,
        damage="1d6+2",
        reward_xp=50,
        template_key="goblin",
    )
    result, active = game.resolve_action(hero, "attack", monster)
    first_beats = list((result.resolution or {}).get("beats") or [])
    assert first_beats
    second = game._finalize_turn_result(result, character=hero, monster=active)
    second_beats = list((second.resolution or {}).get("beats") or [])
    assert len(second_beats) == len(first_beats)


def test_second_finalize_after_resolve_action_keeps_bell_chorus_and_attack_beats():
    """API must not re-finalize resolve_action turns; engine path stays idempotent."""
    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "T", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True}
    hero.location = "The Bell Warden's Pit"
    for _ in range(3):
        game._grant_xp(hero, 100)
    resolve_pending_ability_choice_for_test(game, hero)
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = asdict(monster)
    hero.combat_turn = "player"
    monster.hp = 26
    monster.armor_class = 5

    def mock_save(_c, _r):
        return SavingThrowResult(
            ability="wisdom",
            dc=BELL_CHORUS_DC,
            d20_roll=14,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=14,
            modifier=0,
            success=True,
            advantage=False,
            disadvantage=False,
            source="monster ability",
            source_id="bell_warden_bell_chorus",
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    game.resolve_saving_throw = mock_save  # type: ignore[method-assign]
    game._d20_check = lambda _c, mod: (RollResult("1d20", (18,), mod, 18 + mod), "")  # type: ignore[method-assign]
    game.roll = lambda expr, mod, critical=False: RollResult(expr, (12,), mod, 12 + mod)  # type: ignore[method-assign]

    result, active = game.resolve_action(hero, "attack", monster)
    beats_after_resolve = list((result.resolution or {}).get("beats") or [])
    second = game._finalize_turn_result(result, character=hero, monster=active)
    beats_after_second = list((second.resolution or {}).get("beats") or [])

    chorus_resolve = [b for b in beats_after_resolve if b.get("source_id") == "bell_warden_bell_chorus"]
    chorus_second = [b for b in beats_after_second if b.get("source_id") == "bell_warden_bell_chorus"]
    attacks_second = [b for b in beats_after_second if b.get("kind") == "attack"]

    assert len(chorus_resolve) == 1
    assert len(chorus_second) == 1
    assert len(attacks_second) >= 1
    assert len(beats_after_second) == len(beats_after_resolve)


async def _seed_warden_combat(character_id: str) -> None:
    from app.db import CharacterRecord

    async with Session() as session:
        record = await session.get(CharacterRecord, character_id)
        assert record is not None
        hero = load_character_state(decode_character_state(record.payload))
        hero.quest_flags = {"vault_unlocked": True}
        hero.location = "The Bell Warden's Pit"
        game = GameEngine()
        for _ in range(3):
            game._grant_xp(hero, 100)
        resolve_pending_ability_choice_for_test(game, hero)
        monster = build_monster("normal", "bell_warden")
        monster.hp = 26
        monster.armor_class = 5
        hero.in_combat = True
        hero.combat_turn = "player"
        hero.combatant = asdict(monster)
        record.payload = encode_character_state(asdict(hero))
        await session.commit()


def test_get_events_returns_authoritative_resolution_beats_after_attack(auth, monkeypatch):
    """Persisted journal rows must carry resolution.beats through GET /events (reload path)."""
    created = client.post("/characters/presets/tank", headers=auth)
    assert created.status_code == 201, created.text
    character_id = created.json()["id"]
    asyncio.run(_seed_warden_combat(character_id))

    from app.engine.bell_warden_boss import BELL_CHORUS_SOURCE_ID
    from app import api as api_module

    def mock_save(_c, _r):
        return SavingThrowResult(
            ability="wisdom",
            dc=BELL_CHORUS_DC,
            d20_roll=14,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=14,
            modifier=0,
            success=True,
            advantage=False,
            disadvantage=False,
            source="monster ability",
            source_id=BELL_CHORUS_SOURCE_ID,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(api_module.game, "resolve_saving_throw", mock_save)
    monkeypatch.setattr(
        api_module.game,
        "_d20_check",
        lambda _c, mod: (RollResult("1d20", (18,), mod, 18 + mod), ""),
    )
    monkeypatch.setattr(
        api_module.game,
        "roll",
        lambda expr, mod, critical=False: RollResult(expr, (12,), mod, 12 + mod),
    )

    async def passthrough_attack(*_args, **_kwargs):
        return InterpretResult(kind="passthrough", action_text="attack")

    with patch(
        "app.director.interpret.interpret_player_text",
        new=AsyncMock(side_effect=passthrough_attack),
    ):
        turn = client.post(
            f"/characters/{character_id}/actions",
            json={"action": "attack"},
            headers=auth,
        )
    assert turn.status_code == 200, turn.text
    body = turn.json()
    turn_beats = (body.get("resolution") or {}).get("beats") or []
    chorus_turn = [b for b in turn_beats if b.get("source_id") == BELL_CHORUS_SOURCE_ID]
    assert chorus_turn, body.get("resolution")

    events = client.get(f"/characters/{character_id}/events?limit=5", headers=auth)
    assert events.status_code == 200
    rows = events.json()
    assert rows
    latest = rows[-1]
    assert latest["action"] == "attack"
    reloaded_beats = (latest.get("resolution") or {}).get("beats") or []
    chorus_reload = [b for b in reloaded_beats if b.get("source_id") == BELL_CHORUS_SOURCE_ID]
    assert chorus_reload
    assert chorus_reload[0]["dc"] == chorus_turn[0]["dc"]
    attack_reload = [b for b in reloaded_beats if b.get("kind") == "attack"]
    assert attack_reload
