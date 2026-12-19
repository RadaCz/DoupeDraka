"""Telegram Stars narrator credit fulfillment — idempotent, server-side only."""
from __future__ import annotations

import asyncio

import pytest
from sqlalchemy import select, text

from app.db import EnergyTransaction, Session, TelegramStarsInvoice, User, init_db
from app.engine import economy
from app.telegram_stars import (
    PAYLOAD_PREFIX,
    STATUS_PAID,
    STATUS_PENDING,
    STATUS_REFUNDED,
    build_invoice_payload,
    fulfill_successful_stars_payment,
    reverse_stars_fulfillment,
    validate_pre_checkout_payload,
)


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield


@pytest.fixture
def stars_user(setup_db):
    async def create():
        async with Session() as session:
            user = User(username="stars_player", hashed_password="x", telegram_id=424242, energy_tenths=100)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user.id

    user_id = asyncio.run(create())
    yield user_id

    async def cleanup():
        async with Session() as session:
            await session.execute(
                text("DELETE FROM telegram_stars_invoices WHERE user_id = :uid"),
                {"uid": user_id},
            )
            await session.execute(
                text("DELETE FROM energy_transactions WHERE user_id = :uid"),
                {"uid": user_id},
            )
            await session.execute(text("DELETE FROM users WHERE id = :uid"), {"uid": user_id})
            await session.commit()

    asyncio.run(cleanup())


def _seed_pending_invoice(user_id: int, package_key: str = "starter") -> str:
    package = economy.package_for_stars(package_key)
    payload = build_invoice_payload(user_id, package_key)
    async def seed():
        async with Session() as session:
            session.add(
                TelegramStarsInvoice(
                    payload=payload,
                    user_id=user_id,
                    package_key=package_key,
                    stars_amount=package.price_stars,
                    status=STATUS_PENDING,
                )
            )
            await session.commit()
    asyncio.run(seed())
    return payload


def test_validate_pre_checkout_requires_pending_invoice(stars_user):
    payload = _seed_pending_invoice(stars_user)
    package = economy.package_for("starter")
    assert asyncio.run(
        validate_pre_checkout_payload(
            payload, 424242, currency="XTR", total_amount=package.price_stars
        )
    ) is True
    assert asyncio.run(
        validate_pre_checkout_payload(
            payload, 1, currency="XTR", total_amount=package.price_stars
        )
    ) is False
    assert asyncio.run(
        validate_pre_checkout_payload(
            "forged", 424242, currency="XTR", total_amount=package.price_stars
        )
    ) is False


def test_validate_pre_checkout_rejects_wrong_currency_and_amount(stars_user):
    payload = _seed_pending_invoice(stars_user)
    package = economy.package_for("starter")
    assert asyncio.run(
        validate_pre_checkout_payload(
            payload, 424242, currency="USD", total_amount=package.price_stars
        )
    ) is False
    assert asyncio.run(
        validate_pre_checkout_payload(
            payload, 424242, currency="XTR", total_amount=package.price_stars + 1
        )
    ) is False


def test_fulfill_stars_payment_is_idempotent(stars_user):
    payload = _seed_pending_invoice(stars_user)
    package = economy.package_for("starter")
    charge = "tg_charge_test_1"
    first = asyncio.run(
        fulfill_successful_stars_payment(
            payload=payload,
            telegram_user_id=424242,
            telegram_payment_charge_id=charge,
            total_amount=package.price_stars,
            currency="XTR",
        )
    )
    assert first is not None and first["duplicate"] is False
    assert first["balance_tenths"] == 100 + package.mana_tenths

    second = asyncio.run(
        fulfill_successful_stars_payment(
            payload=payload,
            telegram_user_id=424242,
            telegram_payment_charge_id=charge,
            total_amount=package.price_stars,
            currency="XTR",
        )
    )
    assert second is not None and second["duplicate"] is True
    assert second["balance_tenths"] == first["balance_tenths"]

    async def check_rows():
        async with Session() as session:
            rows = await session.scalars(
                select(EnergyTransaction).where(EnergyTransaction.reason == "stars_topup")
            )
            assert len(rows.all()) == 1
            invoice = await session.get(TelegramStarsInvoice, payload)
            assert invoice is not None
            assert invoice.status == STATUS_PAID
            assert invoice.telegram_payment_charge_id == charge

    asyncio.run(check_rows())


def test_stars_refund_reverses_credits_idempotently(stars_user, monkeypatch):
    payload = _seed_pending_invoice(stars_user)
    package = economy.package_for("starter")
    charge = "tg_charge_refund_1"
    asyncio.run(
        fulfill_successful_stars_payment(
            payload=payload,
            telegram_user_id=424242,
            telegram_payment_charge_id=charge,
            total_amount=package.price_stars,
            currency="XTR",
        )
    )

    async def fake_refund(method, body, *, settings=None):
        assert method == "refundStarPayment"
        assert body["telegram_payment_charge_id"] == charge
        return True

    monkeypatch.setattr("app.telegram_stars.telegram_api_call", fake_refund)

    first = asyncio.run(reverse_stars_fulfillment(charge))
    assert first is not None and first["duplicate"] is False
    assert first["telegram_refund_submitted"] is True
    expected_balance = 100  # fully reversed starter top-up

    second = asyncio.run(reverse_stars_fulfillment(charge, call_telegram=False))
    assert second is not None and second["duplicate"] is True
    assert second["balance_tenths"] == expected_balance

    async def check_refund_rows():
        async with Session() as session:
            invoice = await session.get(TelegramStarsInvoice, payload)
            assert invoice is not None
            assert invoice.status == STATUS_REFUNDED
            refunds = (
                await session.scalars(
                    select(EnergyTransaction).where(EnergyTransaction.reason == "stars_refund")
                )
            ).all()
            assert len(refunds) == 1
            assert refunds[0].amount_tenths == -package.mana_tenths

    asyncio.run(check_refund_rows())