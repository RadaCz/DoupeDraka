import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)

from .settings import get_settings
from .telegram_stars import fulfill_successful_stars_payment, validate_pre_checkout_payload

logger = logging.getLogger(__name__)

dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    settings = get_settings()
    url = settings.mini_app_url.strip()
    if not url:
        await message.answer(
            "Vitej, dobrodruhu. Nastav MINI_APP_URL v prostredi bota a pridej tlacitko "
            "Mini App v BotFather, pak zde uvidis odkaz do hry."
        )
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Otevrit DoupeDraka", web_app=WebAppInfo(url=url)),
    ]])
    await message.answer(
        "Vitej v DoupeDraka. Hra bezi v Telegram Mini App — tam vytvoris postavu, "
        "odesles akce a pokracujes v kampani.",
        reply_markup=keyboard,
    )


@dp.message(Command("create"))
async def create_character(message: Message) -> None:
    await message.answer(
        "Tvorbu postav spust v Mini App z /start. Bot uz neobchazi Telegram prihlaseni "
        "ani herni pravidla."
    )


@dp.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer(
        "DoupeDraka bezi v Telegram Mini App.\n\n"
        "/start — otevrit hru\n"
        "/help — tento navod\n"
        "/paysupport — pomoc s platbami Stars\n\n"
        "Postavu, tahy a kampan resis v aplikaci. Bot zatim neposila notifikace ani "
        "pozvanky do druziny (prijdou v dalsi fazi)."
    )


@dp.message(Command("paysupport"))
async def pay_support(message: Message) -> None:
    settings = get_settings()
    support = settings.mini_app_url.strip() or "https://t.me/"
    await message.answer(
        "Platby za narrator credits probihaji pres Telegram Stars (XTR) v Mini App.\n\n"
        "Pokud je platba strzena ale kredity nedorazily, napis operatorovi s casem platby "
        f"a screenshotem z Telegramu. Operator: {support}\n\n"
        "Refund: v Telegramu otevri historii plateb u dane transakce, nebo operatorovi posli "
        "`telegram_payment_charge_id` z potvrzeni (bot ho vidi po uspesnem pripsani). "
        "Operator spusti serverovy refund (XTR pres Telegram + odečtení narrator credits); "
        "opakovane volani je bezpecne."
    )


@dp.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    user_id = query.from_user.id if query.from_user else 0
    ok = await validate_pre_checkout_payload(
        query.invoice_payload,
        user_id,
        currency=query.currency,
        total_amount=query.total_amount,
    )
    if not ok:
        logger.warning("Rejected pre_checkout payload=%s user=%s", query.invoice_payload[:48], user_id)
    await query.answer(ok=ok)


@dp.message(F.successful_payment)
async def on_successful_payment(message: Message) -> None:
    payment = message.successful_payment
    if payment is None or message.from_user is None:
        return
    result = await fulfill_successful_stars_payment(
        payload=payment.invoice_payload,
        telegram_user_id=message.from_user.id,
        telegram_payment_charge_id=payment.telegram_payment_charge_id,
        total_amount=payment.total_amount,
        currency=payment.currency,
    )
    if result is None:
        await message.answer(
            "Platba dorazila, ale server ji nedokazal priradit. Kontaktuj /paysupport s casem platby."
        )
        return
    balance = result.get("balance", "?")
    if result.get("duplicate"):
        await message.answer(f"Kredity uz byly pripsany drive. Aktualni zustatek: {balance} ⚡.")
        return
    await message.answer(
        f"Narrator credits pripsany (+{result.get('package', 'pack')}). Aktualni zustatek: {balance} ⚡. "
        "Otevri Mini App a prepni na Normal, pokud mas nakonfigurovaneho external narratora."
    )


async def main() -> None:
    token = get_settings().bot_token
    if not token:
        raise RuntimeError("BOT_TOKEN is required")
    await dp.start_polling(Bot(token))


if __name__ == "__main__":
    asyncio.run(main())
