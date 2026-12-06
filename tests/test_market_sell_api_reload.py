"""API TestClient: sell healing potion at market and reload character from DB."""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api import app
from app.db import CharacterRecord, Session, decode_character_state, encode_character_state, init_db
from app.engine.economy_balance import HEALING_POTION_SELLBACK_GP
from app.engine.equipment import default_item_instances

client = TestClient(app)
MARKET = "The Goblin Market"


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield
    async def cleanup():
        async with Session() as session:
            for table in (
                "action_receipts",
                "analytics_events",
                "energy_transactions",
                "api_keys",
                "events",
                "characters",
                "users",
            ):
                await session.execute(text(f"DELETE FROM {table}"))
            await session.commit()

    asyncio.run(cleanup())


@pytest.fixture
def auth(setup_db):
    client.post("/auth/register", json={"username": "market_seller", "password": "password123"})
    token = client.post(
        "/auth/login",
        json={"username": "market_seller", "password": "password123"},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_sell_potion_persists_gold_and_inventory(auth):
    created = client.post(
        "/characters",
        headers={**auth, "Content-Type": "application/json"},
        json={"name": "Nib Trader", "race": "human", "character_class": "fighter"},
    )
    assert created.status_code == 201
    character_id = created.json()["id"]

    async def seed_market_potion():
        async with Session() as session:
            record = await session.get(CharacterRecord, character_id)
            state = decode_character_state(record.payload)
            state["location"] = MARKET
            state["gold"] = 10
            state["inventory"] = ["healing potion"]
            state["item_instances"] = default_item_instances(state["inventory"])
            record.payload = encode_character_state(state)
            await session.commit()

    asyncio.run(seed_market_potion())

    sell = client.post(
        f"/characters/{character_id}/actions",
        headers={**auth, "Content-Type": "application/json", "Idempotency-Key": "sell-potion-1"},
        json={"action": "sell healing potion"},
    )
    assert sell.status_code == 200
    body = sell.json()
    assert body["character"]["gold"] == 10 + HEALING_POTION_SELLBACK_GP
    assert not any("healing potion" in item.casefold() for item in body["character"]["inventory"])

    reload = client.get(f"/characters/{character_id}", headers=auth)
    assert reload.status_code == 200
    reloaded = reload.json()
    assert reloaded["gold"] == 10 + HEALING_POTION_SELLBACK_GP
    assert not any("healing potion" in item.casefold() for item in reloaded["inventory"])