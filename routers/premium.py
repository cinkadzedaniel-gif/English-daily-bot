"""Telegram Stars payments and Premium learning features."""
from __future__ import annotations

import os
import html
import re
from datetime import datetime
from uuid import uuid4

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Message, PreCheckoutQuery

import database

router = Router()
PRICE_STARS = int(os.getenv("PREMIUM_PRICE_STARS", "0"))
DURATION_DAYS = 30
TERMS_VERSION = "2026-12-v1"
ADMIN_ID = 6891700467
FREE_PREMIUM_CODE = os.getenv("FREE_PREMIUM_CODE", "").strip().casefold()
FREE_PREMIUM_MAX_USES = int(os.getenv("FREE_PREMIUM_MAX_USES", "10"))
PROMO_COMMAND = re.compile(rf"^/{re.escape(FREE_PREMIUM_CODE)}(?:@[a-z0-9_]+)?$", re.IGNORECASE) if FREE_PREMIUM_CODE else re.compile(r"(?!)")


class SupportStates(StatesGroup):
    waiting_user_message = State()
    waiting_admin_reply = State()


def premium_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Купити на 30 днів", callback_data="premium:buy")],
        [InlineKeyboardButton(text="🗓 Мій план навчання", callback_data="premium:plan")],
        [InlineKeyboardButton(text="🏠 У меню", callback_data="menu:home")],
    ])


def _premium_text(user_id: int) -> str:
    expiry = database.premium_expiry(user_id)
    if expiry:
        until = datetime.fromisoformat(expiry).astimezone().strftime("%d.%m.%Y")
        return f"⭐ <b>Easy English Premium</b>\nДоступ активний до {until}."
    if PRICE_STARS <= 0:
        return "⭐ <b>Easy English Premium</b>\nОплата готується й буде доступна після налаштування ціни в Stars."
    return f"⭐ <b>Easy English Premium</b>\n30 днів доступу за {PRICE_STARS} Stars.\nОплата проходить у Telegram."


@router.callback_query(F.data == "premium:open")
async def open_premium(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(_premium_text(callback.from_user.id), parse_mode="HTML", reply_markup=premium_keyboard())


@router.message(F.text.regexp(PROMO_COMMAND))
async def redeem_free_premium_command(message: Message) -> None:
    if message.chat.type != "private":
        await message.answer("Використай промокод в особистому чаті з ботом.")
        return
    status, expiry = database.redeem_free_premium(FREE_PREMIUM_CODE, message.from_user.id, FREE_PREMIUM_MAX_USES, DURATION_DAYS)
    if status == "granted" and expiry:
        until = datetime.fromisoformat(expiry).astimezone().strftime("%d.%m.%Y")
        await message.answer(f"🎁 Промокод активовано! Premium безкоштовно діє до {until}.", reply_markup=premium_keyboard())
    elif status == "already_used" and expiry:
        until = datetime.fromisoformat(expiry).astimezone().strftime("%d.%m.%Y")
        await message.answer(f"Цей промокод ти вже використав. Твій доступ діє до {until}.", reply_markup=premium_keyboard())
    else:
        await message.answer("Усі активації цього промокоду використано.")


@router.callback_query(F.data == "premium:buy")
async def buy_premium(callback: CallbackQuery) -> None:
    if PRICE_STARS < 1 or PRICE_STARS > 10_000:
        await callback.answer("Покупка тимчасово недоступна", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Погоджуюсь з умовами", callback_data="premium:accept_terms")],
        [InlineKeyboardButton(text="📄 Умови", callback_data="premium:terms")],
        [InlineKeyboardButton(text="🏠 У меню", callback_data="menu:home")],
    ])
    await callback.answer()
    await callback.message.answer(
        f"Easy English Premium: доступ на {DURATION_DAYS} днів за {PRICE_STARS} Stars, разова покупка без автопоновлення.\n"
        "Доступ активується після підтвердженої оплати. З питань оплати та повернення — /paysupport.\n\n"
        "Натискаючи «Погоджуюсь з умовами», ти підтверджуєш згоду з умовами /terms.", reply_markup=kb)


async def _send_invoice(callback: CallbackQuery) -> None:
    payload = f"premium30:{callback.from_user.id}:{uuid4().hex}"
    database.prepare_star_invoice(payload, callback.from_user.id, PRICE_STARS)
    await callback.bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Easy English Premium",
        description="Персональний план навчання та преміум-доступ на 30 днів.",
        payload=payload,
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="Premium · 30 днів", amount=PRICE_STARS)],
    )


@router.callback_query(F.data == "premium:accept_terms")
async def accept_terms_and_buy(callback: CallbackQuery) -> None:
    if PRICE_STARS < 1 or PRICE_STARS > 10_000:
        await callback.answer("Покупка тимчасово недоступна", show_alert=True)
        return
    database.accept_premium_terms(callback.from_user.id, TERMS_VERSION)
    await callback.answer()
    await _send_invoice(callback)


@router.callback_query(F.data == "premium:terms")
async def show_terms(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "📄 <b>Умови Easy English Premium</b>\n"
        "• Разова покупка на 30 днів; автоматичного поновлення немає.\n"
        "• Доступ вмикається після підтвердження успішної оплати Telegram Stars.\n"
        "• З питань оплати та повернення напиши через /paysupport.\n"
        "• Покупку здійснює користувач, який підтверджує ці умови перед оплатою.",
        parse_mode="HTML")


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery) -> None:
    valid = (query.currency == "XTR" and query.total_amount == PRICE_STARS
             and database.has_accepted_premium_terms(query.from_user.id, TERMS_VERSION)
             and database.star_invoice_is_valid(query.invoice_payload, query.from_user.id, query.total_amount))
    await query.answer(ok=valid, error_message=None if valid else "Рахунок неактивний. Повернись у Premium і створи новий.")


@router.message(F.successful_payment)
async def successful_payment(message: Message) -> None:
    payment = message.successful_payment
    if not payment or payment.currency != "XTR" or payment.total_amount != PRICE_STARS:
        await message.answer("Не вдалося підтвердити платіж. Напиши у підтримку з деталями квитанції.")
        return
    granted = database.record_star_payment(
        payload=payment.invoice_payload,
        user_id=message.from_user.id,
        amount_stars=payment.total_amount,
        charge_id=payment.telegram_payment_charge_id,
        duration_days=DURATION_DAYS,
    )
    if not granted:
        await message.answer("Цей платіж уже оброблено або рахунок не знайдено. Якщо кошти списалися, напиши у підтримку.")
        return
    expiry = database.premium_expiry(message.from_user.id)
    until = datetime.fromisoformat(expiry).astimezone().strftime("%d.%m.%Y") if expiry else "через 30 днів"
    await message.answer(f"🎉 Оплату підтверджено Telegram! Premium активний до {until}.")


@router.message(Command("terms"))
async def terms_command(message: Message) -> None:
    await message.answer(
        "📄 Easy English Premium: разова покупка доступу на 30 днів за вказану в боті суму Stars; автоматичного поновлення немає. "
        "Доступ активується після підтвердженого платежу. Питання щодо оплати й повернення: /paysupport.")


@router.message(Command("paysupport"))
async def paysupport_command(message: Message, state: FSMContext) -> None:
    await state.set_state(SupportStates.waiting_user_message)
    await message.answer("Опиши проблему одним повідомленням. Я передам її підтримці.")


@router.message(SupportStates.waiting_user_message, F.text)
async def submit_support_request(message: Message, state: FSMContext) -> None:
    user = message.from_user
    text = html.escape(message.text or "")
    try:
        await message.bot.send_message(
            ADMIN_ID,
            f"Запит /paysupport від <code>{user.id}</code> (@{html.escape(user.username or '—')})\n\n{text}",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="↩️ Відповісти", callback_data=f"premium:support_reply:{user.id}")]]))
        await state.clear()
        await message.answer("Запит передано підтримці. Відповідь надійде сюди.")
    except Exception:
        await state.clear()
        await message.answer("Не вдалося передати запит зараз. Спробуй пізніше.")


@router.callback_query(F.data.startswith("premium:support_reply:"))
async def begin_support_reply(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Дія доступна лише адміністратору", show_alert=True)
        return
    try:
        user_id = int(callback.data.rsplit(":", 1)[1])
    except (ValueError, IndexError):
        await callback.answer("Некоректний користувач", show_alert=True)
        return
    await state.update_data(support_user_id=user_id)
    await state.set_state(SupportStates.waiting_admin_reply)
    await callback.answer()
    await callback.message.answer(f"Напиши відповідь користувачу {user_id} одним повідомленням.")


@router.message(SupportStates.waiting_admin_reply, F.text)
async def send_support_reply(message: Message, state: FSMContext) -> None:
    if message.from_user.id != ADMIN_ID:
        await state.clear()
        return
    data = await state.get_data()
    try:
        await message.bot.send_message(data["support_user_id"], message.text)
        await message.answer("Відповідь надіслана користувачу.")
    except Exception:
        await message.answer("Не вдалося надіслати відповідь. Користувач міг заблокувати бота.")
    await state.clear()


@router.callback_query(F.data == "premium:plan")
async def premium_plan(callback: CallbackQuery) -> None:
    await callback.answer()
    if not database.premium_expiry(callback.from_user.id):
        await callback.message.answer("Персональний план доступний з активним Premium.", reply_markup=premium_keyboard())
        return
    from services.learning import CONTENT
    topics = {item["id"]: item.get("topic", "інше") for item in CONTENT}
    with database.connect() as db:
        rows = db.execute("SELECT exercise_id, SUM(CASE WHEN correct=0 THEN 1 ELSE 0 END) wrong, COUNT(*) total "
                           "FROM attempts WHERE user_id=? GROUP BY exercise_id", (callback.from_user.id,)).fetchall()
    weak: dict[str, list[int]] = {}
    for row in rows:
        topic = topics.get(row["exercise_id"], "інше")
        pair = weak.setdefault(topic, [0, 0])
        pair[0] += row["wrong"]
        pair[1] += row["total"]
    selected = sorted(weak, key=lambda topic: weak[topic][0] / weak[topic][1], reverse=True)[:3]
    if selected:
        lines = ["🗓 <b>Твій план на сьогодні</b>"]
        lines.extend(f"{index}. Попрактикуй тему «{topic.replace('_', ' ')}»." for index, topic in enumerate(selected, 1))
        lines.append("Почни з розділу «Повторення» у меню.")
        text = "\n".join(lines)
    else:
        text = "🗓 <b>Твій план на сьогодні</b>\nПройди навчальну сесію — після неї підберу теми за твоїми відповідями."
    await callback.message.answer(text, parse_mode="HTML", reply_markup=premium_keyboard())
