from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart
from keyboards.inline import lest_regsrt
from aiogram.fsm.context import FSMContext
import database

start_router = Router()

@start_router.message(CommandStart())
async def cmd_start(message:Message,state:FSMContext):
    await state.clear()
    if database.profile(message.from_user.id):
        from routers.menu import menu_kb
        await message.answer("З поверненням! Продовжуй навчання в меню.",reply_markup=menu_kb())
        return
    WELCOME_TEXT = (
    "🇬🇧 <b>Вітаємо в Easy English!</b>\n\n"
    "Твій шлях до впевненої англійської починається тут! 🚀\n\n"
    "📚 Вивчай нові англійські слова.\n"
    "📖 Розбирайся з граматикою.\n"
    "💬 Запам'ятовуй корисні фрази.\n"
    "📝 Перевіряй свої знання за допомогою тестів.\n"
    "🏆 Заробляй XP, виконуй щоденні завдання та відстежуй свій прогрес.\n\n"
    "<b>Як усе почати?</b>\n\n"
    "Усього кілька кроків:\n"
    "1. Зареєструйся в боті.\n"
    "2. Пройди короткий тест для визначення свого рівня.\n"
    "3. Починай вивчати англійську у зручному темпі!\n\n"
    "<b>Готовий почати?</b> 🇬🇧"
)
    await message.answer(WELCOME_TEXT,parse_mode="HTML", reply_markup=lest_regsrt())
