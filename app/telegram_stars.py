"""Telegram Stars (XTR) narrator credit purchases — server-authoritative fulfillment only.

Mini App requests an invoice link; Telegram delivers payment to the bot; credits
grant once per `telegram_payment_charge_id` via `energy_transactions.ledger_ref`.
"""
from __future__ import annotations

import logging
import secrets
from dataclasses import dataclass

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import EnergyTransaction, TelegramStarsInvoice, User
from .engine import economy
from .settings import Settings, get_settings

logger = logging.getLogger(__name__)

PAYLOAD_PREFIX = "rdstars:v1:"
STATUS_PENDING = "pending"
STATUS_PAID = "paid"
STATUS_REFUNDED = "refunded"


class StarsPaymentError(ValueError):
    pass


def stars_payments_enabled(settings: Settings | None = None) -> bool:
    settings = settings or get_settings()
    if not settings.telegram_stars_enabled:
        return False
    return bool(settings.bot_token.strip())


def _ledger_ref(charge_id: str) -> str:
    return f"tg_stars:{charge_id}"


def _refund_ledger_ref(charge_id: str) -> str:
    return f"tg_stars_refund:{charge_id}"


def build_invoice_payload(user_id: int, package_key: str) -> str:
    nonce = secrets.token_hex(8)
    return f"{PAYLOAD_PREFIX}{user_id}:{package_key}:{nonce}"


@dataclass(frozen=True)
class InvoiceLinkResult:
    invoice_url: str
    payload: str
    stars_amount: int


async def telegram_api_call(method: str, payload: dict, *, settings: Settings | None = None) -> dict:
    settings = settings or get_settings()
    token = settings.bot_token.strip()
    if not token:
        raise StarsPaymentError("BOT_TOKEN is not configured")
    url = f"https://api.telegram.org/bot{token}/{method}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        body = response.json()
    if not body.get("ok"):
        raise StarsPaymentError(str(body.get("description") or "Telegram API error"))
    return body["result"]


async def create_stars_invoice_for_user(
    session: AsyncSession,
    user: User,
    package_key: str,
    *,
    settings: Settings | None = None,
) -> InvoiceLinkResult:
    settings = settings or get_settings()
    if not stars_payments_enabled(settings):
        raise StarsPaymentError("Telegram Stars payments are not enabled")
    if user.telegram_id is None:
        raise StarsPaymentError("Link Telegram before purchasing narrator credits")
    package = economy.package_for_stars(package_key)
    payload = build_invoice_payload(user.id, package.key)
    session.add(
        TelegramStarsInvoice(
            payload=payload,
            user_id=user.id,
            package_key=package.key,
            stars_amount=package.price_stars,
            status=STATUS_PENDING,
        )
    )
    await session.flush()
    title = "Roll&Die narrator credits"
    description = (
        f"{economy.to_units(package.mana_tenths):g} narrator credits for Normal story turns. "
        "Credits are separate from gold, HP, and spell slots."
    )
    result = await telegram_api_call(
        "createInvoiceLink",
        {
            "title": title,
            "description": description,
            "payload": payload,
            "currency": "XTR",
            "prices": [{"label": package.label, "amount": package.price_stars}],
            "provider_token": "",
        },
        settings=settings,
    )
    invoice_url = str(result)
    await session.commit()
    return InvoiceLinkResult(invoice_url=invoice_url, payload=payload, stars_amount=package.price_stars)


async def validate_pre_checkout_payload(
    payload: str,
    telegram_user_id: int,
    *,
    currency: str,
    total_amount: int,
) -> bool:
    """Reject forged or tampered checkout before Telegram charges the player."""
    if currency != "XTR":
        logger.warning("Rejected pre_checkout: currency=%s payload=%s", currency, payload[:48])
        return False
    if not payload.startswith(PAYLOAD_PREFIX):
        return False
    async with _session_for_stars() as session:
        invoice = await session.get(TelegramStarsInvoice, payload)
        if invoice is None or invoice.status != STATUS_PENDING:
            return False
        if invoice.stars_amount != total_amount:
            logger.warning(
                "Rejected pre_checkout amount mismatch payload=%s expected=%s got=%s",
                payload[:48],
                invoice.stars_amount,
                total_amount,
            )
            return False
        user = await session.get(User, invoice.user_id)
        if user is None or user.telegram_id != telegram_user_id:
            return False
    return True


def _session_for_stars():
    from .db import Session

    return Session()


async def fulfill_successful_stars_payment(
    *,
    payload: str,
    telegram_user_id: int,
    telegram_payment_charge_id: str,
    total_amount: int,
    currency: str,
) -> dict | None:
    if currency != "XTR" or not telegram_payment_charge_id:
        logger.warning("Rejected stars fulfillment: currency=%s charge=%s", currency, telegram_payment_charge_id)
        return None
    catalog_ref = _ledger_ref(telegram_payment_charge_id)
    async with _session_for_stars() as session:
        existing = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == catalog_ref)
        )
        if existing is not None:
            user = await session.get(User, existing.user_id)
            if user is None:
                return None
            return {
                "duplicate": True,
                "balance_tenths": user.energy_tenths,
                "balance": economy.to_units(user.energy_tenths),
            }
        invoice = await session.get(TelegramStarsInvoice, payload)
        if invoice is None or invoice.status != STATUS_PENDING:
            logger.warning("Stars payment for unknown or settled payload %s", payload[:48])
            return None
        if invoice.stars_amount != total_amount:
            logger.warning(
                "Stars amount mismatch payload=%s expected=%s got=%s",
                payload[:48],
                invoice.stars_amount,
                total_amount,
            )
            return None
        user = await session.get(User, invoice.user_id)
        if user is None or user.telegram_id != telegram_user_id:
            logger.warning("Stars payment user mismatch payload=%s", payload[:48])
            return None
        package = economy.package_for(invoice.package_key)
        user.energy_tenths += package.mana_tenths
        invoice.status = STATUS_PAID
        invoice.telegram_payment_charge_id = telegram_payment_charge_id
        session.add(
            EnergyTransaction(
                user_id=user.id,
                amount_tenths=package.mana_tenths,
                reason="stars_topup",
                detail=invoice.package_key,
                balance_after=user.energy_tenths,
                ledger_ref=catalog_ref,
            )
        )
        await session.commit()
        logger.info(
            "Telegram Stars top-up user_id=%s package=%s stars=%s charge=%s",
            user.id,
            invoice.package_key,
            total_amount,
            telegram_payment_charge_id,
        )
        return {
            "duplicate": False,
            "balance_tenths": user.energy_tenths,
            "balance": economy.to_units(user.energy_tenths),
            "package": invoice.package_key,
        }


async def reverse_stars_fulfillment(
    telegram_payment_charge_id: str,
    *,
    call_telegram: bool = True,
    settings: Settings | None = None,
) -> dict | None:
    """Operator refund: reverse narrator credits once, then call Telegram refundStarPayment."""
    settings = settings or get_settings()
    charge_id = (telegram_payment_charge_id or "").strip()
    if not charge_id:
        return None
    refund_ref = _refund_ledger_ref(charge_id)
    catalog_ref = _ledger_ref(charge_id)
    async with _session_for_stars() as session:
        existing_refund = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == refund_ref)
        )
        if existing_refund is not None:
            user = await session.get(User, existing_refund.user_id)
            if user is None:
                return None
            return {
                "duplicate": True,
                "balance_tenths": user.energy_tenths,
                "balance": economy.to_units(user.energy_tenths),
            }
        invoice = await session.scalar(
            select(TelegramStarsInvoice).where(
                TelegramStarsInvoice.telegram_payment_charge_id == charge_id
            )
        )
        if invoice is None or invoice.status != STATUS_PAID:
            logger.warning("Stars refund: no paid invoice for charge %s", charge_id)
            return None
        topup = await session.scalar(
            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == catalog_ref)
        )
        if topup is None:
            logger.warning("Stars refund: missing top-up ledger for charge %s", charge_id)
            return None
        user = await session.get(User, invoice.user_id)
        if user is None:
            return None
        debit_tenths = topup.amount_tenths
        user.energy_tenths = max(0, user.energy_tenths - debit_tenths)
        invoice.status = STATUS_REFUNDED
        session.add(
            EnergyTransaction(
                user_id=user.id,
                amount_tenths=-debit_tenths,
                reason="stars_refund",
                detail=invoice.package_key,
                balance_after=user.energy_tenths,
                ledger_ref=refund_ref,
            )
        )
        await session.commit()
        telegram_user_id = user.telegram_id
        package_key = invoice.package_key
        balance_tenths = user.energy_tenths

    if call_telegram and telegram_user_id and settings.bot_token.strip():
        try:
            await telegram_api_call(
                "refundStarPayment",
                {
                    "user_id": telegram_user_id,
                    "telegram_payment_charge_id": charge_id,
                },
                settings=settings,
            )
        except Exception:
            logger.exception(
                "Telegram refundStarPayment failed charge=%s user_id=%s",
                charge_id,
                telegram_user_id,
            )
            return {
                "duplicate": False,
                "telegram_refund_submitted": False,
                "balance_tenths": balance_tenths,
                "balance": economy.to_units(balance_tenths),
                "package": package_key,
            }

    return {
        "duplicate": False,
        "telegram_refund_submitted": bool(call_telegram and telegram_user_id),
        "balance_tenths": balance_tenths,
        "balance": economy.to_units(balance_tenths),
        "package": package_key,
    }


def record_stars_telemetry(event: str, **fields: object) -> None:
    logger.info("stars_telemetry event=%s %s", event, " ".join(f"{k}={v!r}" for k, v in fields.items()))