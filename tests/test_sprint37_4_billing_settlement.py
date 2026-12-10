"""Audit B-01/B-02 — exactly-once energy ledger + held receipt recovery."""

from __future__ import annotations

import asyncio
import uuid

import pytest
from sqlalchemy import select

from app import api
from app.api import app, recover_held_receipt_billing, reconcile_narrator_billing
from app.billing_settlement import BILLING_HELD, BILLING_REFUNDED, BILLING_SETTLED, debit_ledger_ref, refund_ledger_ref
from app.db import ActionReceipt, EnergyTransaction, Session, User, decode_state
from app.engine import economy
from tests.test_api_systems import _mock_online_gateway
from tests.test_concurrency import auth, client, setup_db  # noqa: F401

pytestmark = pytest.mark.integration


def _character(auth_headers) -> dict:
    from tests.test_concurrency import _character

    return _character(auth_headers)


async def _set_energy(tenths: int) -> None:
    async with Session() as session:
        user = await session.scalar(select(User).where(User.username == "atomic"))
        user.energy_tenths = tenths
        await session.commit()


async def _user_energy() -> int:
    async with Session() as session:
        user = await session.scalar(select(User).where(User.username == "atomic"))
        return user.energy_tenths


def test_normal_short_rest_debits_once_with_ledger_ref(auth, monkeypatch):
    """B-01: committed Normal turn with costs_adventure_mana=False still holds once."""
    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.ai.registry.has_external_paid_narration_provider", lambda _s: True)
    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    cost = economy.turn_cost("normal")
    asyncio.run(_set_energy(cost * 3))
    character = _character(auth)
    # Damage so short rest changes state
    async def hurt():
        from app.db import CharacterRecord, decode_character_state, encode_character_state
        from app.engine.equipment import load_character_state
        from dataclasses import asdict

        async with Session() as session:
            row = await session.get(CharacterRecord, character["id"])
            hero = load_character_state(decode_character_state(row.payload))
            hero.hp = max(1, hero.max_hp - 4)
            from app.engine.economy_balance import clear_short_rest_gate

            clear_short_rest_gate(hero)
            row.payload = encode_character_state(asdict(hero))
            await session.commit()

    asyncio.run(hurt())
    key = uuid.uuid4().hex
    before = asyncio.run(_user_energy())
    response = client.post(
        f"/characters/{character['id']}/actions",
        json={"action": "take a breather"},
        headers={**auth, "Idempotency-Key": key},
    )
    assert response.status_code == 200, response.text
    assert response.json().get("events")
    after = asyncio.run(_user_energy())
    # Fallback narration refunds; net may be 0 — assert single debit ledger row exists
    async def ledger():
        async with Session() as session:
            debit = await session.scalar(
                select(EnergyTransaction).where(EnergyTransaction.ledger_ref == debit_ledger_ref(key))
            )
            receipt = await session.get(ActionReceipt, key)
            return debit, receipt.billing_status if receipt else None

    debit, billing_status = asyncio.run(ledger())
    assert debit is not None
    assert debit.amount_tenths == -cost
    assert billing_status in (BILLING_SETTLED, BILLING_REFUNDED)
    assert before - after in (0, cost)


def test_held_receipt_recovery_refunds_once(auth, monkeypatch):
    """B-02: crash after hold → recovery refunds once; second recovery is no-op."""
    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.ai.registry.has_external_paid_narration_provider", lambda _s: True)
    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    cost = economy.turn_cost("normal")
    asyncio.run(_set_energy(cost * 2))
    character = _character(auth)
    key = uuid.uuid4().hex

    # Interrupt reconcile so receipt stays held
    async def skip_reconcile(**_kwargs):
        return None

    monkeypatch.setattr(api, "reconcile_narrator_billing", skip_reconcile)
    response = client.post(
        f"/characters/{character['id']}/actions",
        json={"action": "look around"},
        headers={**auth, "Idempotency-Key": key},
    )
    assert response.status_code == 200

    async def held_state():
        async with Session() as session:
            receipt = await session.get(ActionReceipt, key)
            return receipt.billing_status, await _user_energy()

    # After skipped reconcile, force billing_status held (narrate may have completed response)
    async def force_held():
        async with Session() as session:
            receipt = await session.get(ActionReceipt, key)
            assert receipt is not None
            receipt.billing_status = BILLING_HELD
            stored = decode_state(receipt.response)
            stored["narration_status"] = "fallback"
            receipt.response = __import__("app.db", fromlist=["encode_state"]).encode_state(stored)
            receipt.status = "committed"
            await session.commit()

    asyncio.run(force_held())
    energy_after_hold = asyncio.run(_user_energy())
    assert energy_after_hold == cost  # one debit from 2*cost

    first = asyncio.run(recover_held_receipt_billing(key))
    assert first is not None
    energy_after_recovery = asyncio.run(_user_energy())
    assert energy_after_recovery == cost * 2

    async def status():
        async with Session() as session:
            receipt = await session.get(ActionReceipt, key)
            refunds = (
                await session.scalars(
                    select(EnergyTransaction).where(
                        EnergyTransaction.ledger_ref == refund_ledger_ref(key)
                    )
                )
            ).all()
            return receipt.billing_status, receipt.status, len(refunds)

    billing_status, receipt_status, refund_count = asyncio.run(status())
    assert billing_status == BILLING_REFUNDED
    assert receipt_status == "complete"
    assert refund_count == 1

    asyncio.run(recover_held_receipt_billing(key))
    assert asyncio.run(_user_energy()) == cost * 2
    _, _, refund_count2 = asyncio.run(status())
    assert refund_count2 == 1


def test_replay_recovers_held_before_returning(auth, monkeypatch):
    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.ai.registry.has_external_paid_narration_provider", lambda _s: True)
    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    cost = economy.turn_cost("normal")
    asyncio.run(_set_energy(cost))
    character = _character(auth)
    key = uuid.uuid4().hex

    async def skip_reconcile(**_kwargs):
        return None

    monkeypatch.setattr(api, "reconcile_narrator_billing", skip_reconcile)
    first = client.post(
        f"/characters/{character['id']}/actions",
        json={"action": "look around"},
        headers={**auth, "Idempotency-Key": key},
    )
    assert first.status_code == 200, first.text

    async def force_held():
        from app.db import encode_state

        async with Session() as session:
            receipt = await session.get(ActionReceipt, key)
            receipt.billing_status = BILLING_HELD
            stored = decode_state(receipt.response)
            stored["narration_status"] = "fallback"
            receipt.response = encode_state(stored)
            receipt.status = "committed"
            await session.commit()

    asyncio.run(force_held())
    # Replay path recovers held billing without needing the real reconcile again.
    replay = client.post(
        f"/characters/{character['id']}/actions",
        json={"action": "look around"},
        headers={**auth, "Idempotency-Key": key},
    )
    assert replay.status_code == 200, replay.text
    # Started with `cost`, debited to 0, recovery refunds once → back to `cost`.
    assert asyncio.run(_user_energy()) == cost

    async def final():
        async with Session() as session:
            receipt = await session.get(ActionReceipt, key)
            return receipt.billing_status, receipt.status

    billing_status, status = asyncio.run(final())
    assert billing_status == BILLING_REFUNDED
    assert status == "complete"
