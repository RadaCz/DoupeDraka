"""PR D — ranged disadvantage (docs/COMBAT_RULES_APPROVED.md §4)."""

from __future__ import annotations

import asyncio
import json
import random
import uuid
from dataclasses import asdict

import pytest
from fastapi.testclient import TestClient

from app.api import app
from app.db import Session, decode_character_state, encode_character_state, init_db
from app.engine.class_features import attack_advantage_roll, mark_player_turn_start
from app.engine.combat_positioning import MELEE_REACH_FT
from app.engine.combat_range import (
    RANGED_SPELL_ATTACK_DISADVANTAGE,
    evaluate_player_attack_range,
    melee_ranged_disadvantage_active,
    spell_ranged_disadvantage,
    weapon_melee_ranged_disadvantage,
)
from app.engine.encounters import build_monster
from app.engine.equipment import WEAPONS, equipped_weapon, set_equipped_weapon
from app.engine.models import CharacterState, MonsterState, TurnResult
from app.engine.service import GameEngine
from app.engine.conditions import apply_monster_condition
from tests.test_combat_turn_resolution import _finalize, _melee
from tests.test_spells import create_hero, force_high_rolls
from tests.test_sprint27_ranged_combat import _archer


def _game(seed: int = 13) -> GameEngine:
    return GameEngine(random.Random(seed))


def _monster() -> MonsterState:
    return MonsterState(
        name="Goblin",
        hp=30,
        max_hp=30,
        armor_class=10,
        attack_bonus=3,
        damage="1d6",
        template_key="goblin",
    )


def _bow_at_distance(distance: int) -> tuple[GameEngine, CharacterState, MonsterState]:
    game = _game()
    hero = _archer(game)
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_distance_ft = distance
    hero.combat_flags = {}
    monster = _monster()
    hero.combatant = {"name": monster.name, "hp": monster.hp, "max_hp": monster.max_hp, "armor_class": monster.armor_class}
    return game, hero, monster


def _wizard_at_distance(distance: int, *, spell: str = "Fire Bolt") -> tuple[GameEngine, CharacterState, MonsterState]:
    game = _game(22)
    hero = create_hero("wizard", intelligence=16)
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_distance_ft = distance
    hero.combat_flags = {}
    for s in (spell, "Fire Bolt", "Magic Missile"):
        if s not in hero.known_spells:
            hero.known_spells.append(s)
        if s not in hero.prepared_spells:
            hero.prepared_spells.append(s)
    monster = _monster()
    hero.combatant = {"name": monster.name, "hp": monster.hp, "max_hp": monster.max_hp, "armor_class": monster.armor_class}
    return game, hero, monster


@pytest.mark.parametrize("spell", sorted(RANGED_SPELL_ATTACK_DISADVANTAGE))
def test_spell_ranged_disadvantage_only_listed_cantrips(spell: str):
    game, hero, monster = _wizard_at_distance(MELEE_REACH_FT, spell=spell)
    assert spell_ranged_disadvantage(hero, monster, spell)
    hero.combat_distance_ft = 30
    assert not spell_ranged_disadvantage(hero, monster, spell)


@pytest.mark.parametrize(
    "spell",
    ["Sacred Flame", "Burning Hands", "Magic Missile", "Vicious Mockery"],
)
def test_non_spell_attack_casts_skip_melee_ranged_disadvantage(spell: str):
    game, hero, monster = _wizard_at_distance(MELEE_REACH_FT)
    if spell == "Sacred Flame":
        hero = create_hero("cleric", wisdom=16)
        hero.in_combat = True
        hero.combat_turn = "player"
        hero.combat_distance_ft = MELEE_REACH_FT
        hero.known_spells = ["Sacred Flame"]
        hero.prepared_spells = ["Sacred Flame"]
    if spell == "Burning Hands":
        for s in ("Burning Hands",):
            if s not in hero.known_spells:
                hero.known_spells.append(s)
            if s not in hero.prepared_spells:
                hero.prepared_spells.append(s)
    assert not spell_ranged_disadvantage(hero, monster, spell)


def test_evaluate_ranged_and_thrown_in_melee_geometric():
    archer = _archer(_game())
    bow = WEAPONS["shortbow"]
    archer.combat_distance_ft = MELEE_REACH_FT
    ctx = evaluate_player_attack_range(archer, bow)
    assert ctx.disadvantage and ctx.reason == "ranged in melee"

    dagger = WEAPONS["dagger"]
    thrown = evaluate_player_attack_range(archer, dagger, thrown=True)
    assert thrown.disadvantage and thrown.reason == "ranged in melee"
    melee = evaluate_player_attack_range(archer, dagger, thrown=False)
    assert melee.attack_mode == "melee" and not melee.disadvantage


def test_weapon_melee_ranged_hidden_attacker_skips_disadvantage():
    _, hero, monster = _bow_at_distance(MELEE_REACH_FT)
    bow = WEAPONS["shortbow"]
    ctx = evaluate_player_attack_range(hero, bow)
    hero.combat_flags["hidden"] = True
    assert not weapon_melee_ranged_disadvantage(hero, monster, ctx)
    assert not melee_ranged_disadvantage_active(hero, monster)


def test_weapon_melee_ranged_paralyzed_monster_skips_disadvantage():
    _, hero, monster = _bow_at_distance(MELEE_REACH_FT)
    bow = WEAPONS["shortbow"]
    ctx = evaluate_player_attack_range(hero, bow)
    apply_monster_condition(monster, "paralyzed", "test", applied_at_round=1)
    assert not weapon_melee_ranged_disadvantage(hero, monster, ctx)


def _rogue_dagger_at_distance(distance: int) -> tuple[GameEngine, CharacterState, MonsterState]:
    game = _game(51)
    hero = game.create_character(1, "Stabber", "human", "rogue")
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_distance_ft = distance
    hero.combat_flags = {}
    set_equipped_weapon(hero, "dagger")
    monster = _monster()
    hero.combatant = {"name": monster.name, "hp": monster.hp, "max_hp": monster.max_hp, "armor_class": monster.armor_class}
    return game, hero, monster


def test_thrown_dagger_melee_within_5ft_no_disadvantage_on_attack():
    game, hero, monster = _rogue_dagger_at_distance(MELEE_REACH_FT)
    ctx = evaluate_player_attack_range(hero, equipped_weapon(hero), thrown=False)
    assert ctx.attack_mode == "melee" and not ctx.disadvantage
    force_high_rolls(game)
    result, _ = game.resolve_action(hero, "attack goblin", monster)
    joined = " ".join(result.events).casefold()
    assert "(disadvantage)" not in joined


def test_thrown_dagger_at_5ft_uses_disadvantage_on_throw_action():
    game, hero, monster = _rogue_dagger_at_distance(MELEE_REACH_FT)
    ctx = evaluate_player_attack_range(hero, equipped_weapon(hero), thrown=True)
    assert ctx.disadvantage
    game.rng.randint = lambda a, b: 7
    events, _ = game.attack(hero, monster, thrown=True)
    assert "(disadvantage)" in " ".join(events).casefold()


def test_fire_bolt_at_5ft_roll_fact_shows_two_d20(monkeypatch):
    game, hero, monster = _wizard_at_distance(MELEE_REACH_FT)
    seq = iter([18, 3, 4, 4])

    def pull(a, b):
        return next(seq, b)

    monkeypatch.setattr(game.rng, "randint", pull)
    result, _ = game.resolve_action(hero, "cast Fire Bolt at Goblin", monster)
    result = _finalize(game, hero, monster, result)
    attack = result.spell_facts["effect"]["attacks"][0]
    roll = attack["roll"]
    assert roll["dice"] == "2d20"
    assert len(roll["rolls"]) == 2
    assert min(roll["rolls"]) + roll["modifier"] == roll["total"]
    assert attack.get("disadvantage") is True


def test_fire_bolt_beyond_5ft_single_d20():
    game, hero, monster = _wizard_at_distance(30)
    assert not spell_ranged_disadvantage(hero, monster, "Fire Bolt")
    game.rng.randint = lambda a, b: 15
    result, _ = game.resolve_action(hero, "cast Fire Bolt at Goblin", monster)
    attack = result.spell_facts["effect"]["attacks"][0]
    assert attack["roll"]["dice"] == "1d20"
    assert attack.get("disadvantage") is not True


def test_ranged_weapon_attack_events_show_disadvantage():
    game, hero, monster = _bow_at_distance(MELEE_REACH_FT)
    game.rng.randint = lambda a, b: 10
    result, _ = game.resolve_action(hero, "attack goblin", monster)
    assert "(disadvantage)" in " ".join(result.events).casefold()


def test_advantage_and_melee_ranged_disadvantage_cancel():
    game, hero, _ = _bow_at_distance(MELEE_REACH_FT)
    hero.combat_flags["attack_advantage"] = True
    bow = WEAPONS["shortbow"]
    ctx = evaluate_player_attack_range(hero, bow)
    disadv = weapon_melee_ranged_disadvantage(hero, _monster(), ctx)
    _, _, note = attack_advantage_roll(game, hero, 5, range_disadvantage=disadv)
    assert "advantage" not in note.casefold() and "disadvantage" not in note.casefold()


def test_melee_weapon_attack_no_ranged_disadvantage():
    game = _game()
    hero, monster = _melee(game)
    game.rng.randint = lambda a, b: 14
    result, _ = game.resolve_action(hero, "attack goblin", monster)
    assert "(disadvantage)" not in " ".join(result.events).casefold()


@pytest.fixture
def api_client():
    asyncio.run(init_db())
    client = TestClient(app)
    username = f"rndis_{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": username, "password": "password123"})
    token = client.post("/auth/login", json={"username": username, "password": "password123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    char_id = client.post(
        "/characters",
        json={"name": "ArcherApi", "race": "human", "character_class": "fighter"},
        headers=headers,
    ).json()["id"]
    return client, headers, char_id


@pytest.mark.integration
def test_api_ranged_attack_in_melee_disadvantage_in_events(api_client):
    client, headers, char_id = api_client

    async def seed():
        async with Session() as session:
            from app.db import CharacterRecord
            from app.engine.equipment import load_character_state

            record = await session.get(CharacterRecord, char_id)
            hero = load_character_state(decode_character_state(record.payload))
            hero.in_combat = True
            hero.combat_turn = "player"
            hero.combat_distance_ft = MELEE_REACH_FT
            hero.combat_flags = {}
            mark_player_turn_start(hero)
            for entry in hero.item_instances:
                if entry.get("equipped_slot") == "weapon":
                    entry["definition_id"] = "shortbow"
                    entry["name"] = "shortbow"
            if not any("arrow" in item.casefold() for item in hero.inventory):
                hero.inventory.append("20 arrows")
            monster = build_monster("normal", "goblin")
            hero.combatant = asdict(monster)
            record.payload = encode_character_state(asdict(hero))
            await session.commit()

    asyncio.run(seed())
    response = client.post(
        f"/characters/{char_id}/actions",
        json={"action": "attack goblin"},
        headers={**headers, "X-Request-Id": str(uuid.uuid4())},
    )
    assert response.status_code == 200
    payload = response.json()
    events = payload.get("events") or []
    joined = " ".join(events).casefold()
    resolution_joined = json.dumps(payload.get("resolution") or {}).casefold()
    assert "(disadvantage)" in joined or '"dice": "2d20"' in resolution_joined